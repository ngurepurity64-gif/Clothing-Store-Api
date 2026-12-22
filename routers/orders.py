
from datetime import datetime, date, timezone, timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
import hashlib
import secrets
import hmac
import logging

from database import get_db
from models import (
    Clothes,
    ClothingVariants,
    Customers,
    Orders,
    OrderItems,
    Users,
    Promotions,
    MpesaPayments,
)
from schemas import (
    OrderCreate,
    OrderItemCreate,
    OrderItemResponse,
    OrderResponse,
    CheckoutCreate,
    GuestOrderTrackingRequest,
)
from routers.auth import (
    get_current_user,
    get_optional_current_user,
)

from inventory import (
    record_stock_movement,
    record_variant_stock_movement,
)
from mpesa import initiate_stk_push, query_stk_push

router = APIRouter()
logger = logging.getLogger(__name__)

def generate_guest_tracking_token():
    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()

    return token, token_hash


def hash_guest_tracking_token(token: str):
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()
    

@router.post(
    "/orders/track-guest",
    response_model=OrderResponse,
)
def track_guest_order(
    tracking_data: GuestOrderTrackingRequest,
    db: Session = Depends(get_db),
):
    supplied_hash = hashlib.sha256(
        tracking_data.tracking_token.encode("utf-8")
    ).hexdigest()

    order = (
        db.query(Orders)
        .filter(
            Orders.order_id == tracking_data.order_id,
            Orders.guest_tracking_token_hash.isnot(None),
        )
        .first()
    )

    # Use the same response for missing orders and invalid tokens.
    if (
        order is None
        or not hmac.compare_digest(
            order.guest_tracking_token_hash,
            supplied_hash,
        )
    ):
        raise HTTPException(
            status_code=404,
            detail="Order not found or tracking details are invalid.",
        )

    return order

def calculate_promotion(db, promotion_code, subtotal):
    if not promotion_code:
        return None, Decimal("0.00")

    code = promotion_code.strip().upper()

    promotion = (
        db.query(Promotions)
        .filter(func.upper(Promotions.code) == code)
        .first()
    )

    if promotion is None or not promotion.is_active:
        raise HTTPException(
            status_code=400,
            detail="Invalid or inactive promotion code."
        )

    now = datetime.now(timezone.utc)

    def to_utc(value):
        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)

    starts_at = to_utc(promotion.starts_at)
    ends_at = to_utc(promotion.ends_at)

    if starts_at and starts_at > now:
        raise HTTPException(
            status_code=400,
            detail="This promotion has not started yet."
        )

    if ends_at and ends_at <= now:
        raise HTTPException(
            status_code=400,
            detail="This promotion has expired."
        )

    discount = (
        subtotal * Decimal(promotion.discount_percent)
        / Decimal("100")
    ).quantize(Decimal("0.01"))

    return code, min(discount, subtotal)


def check_order_access(order, current_user):
    if current_user.role == "admin":
        return

    if order.customer.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not allowed to access this order"
        )


def validate_product_selection(
    product,
    variant_id,
    selected_size,
    variants_by_id,
):
    """
    Resolve the selected size without using legacy product stock
    when size variants have been configured.
    """

    if product.variants:
        if variant_id is None:
            raise HTTPException(
                status_code=400,
                detail=f"Please select a size for {product.name}."
            )

        variant = variants_by_id.get(variant_id)

        if variant is None or variant.clothing_id != product.clothing_id:
            raise HTTPException(
                status_code=400,
                detail="The selected size does not belong to this product."
            )

        if not variant.is_active:
            raise HTTPException(
                status_code=400,
                detail="The selected size is currently unavailable."
            )

        if selected_size and selected_size.strip() != variant.size:
            raise HTTPException(
                status_code=400,
                detail="The selected size does not match the chosen variant."
            )

        return variant, variant.size

    # Legacy products continue using their existing product stock.
    if variant_id is not None:
        raise HTTPException(
            status_code=400,
            detail="This product does not have configured size variants."
        )

    if selected_size and selected_size.strip() != (product.size or ""):
        raise HTTPException(
            status_code=400,
            detail="The selected size is not available for this product."
        )

    return None, product.size


# CREATE ORDER HEADER
@router.post(
    "/orders",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED
)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    customer = db.query(Customers).filter(
        Customers.user_id == current_user.id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=400,
            detail="Create your customer profile before placing an order"
        )

    new_order = Orders(
        customer_id=customer.customer_id,
        order_date=order_data.order_date
    )

    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    return new_order


# COMPLETE MULTI-PRODUCT CHECKOUT
@router.post(
    "/orders/checkout",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED
)

def checkout(
    checkout_data: CheckoutCreate,
    db: Session = Depends(get_db),
    current_user: Users | None = Depends(get_optional_current_user)
):
    # Registered users must be customers.
    if current_user is not None and current_user.role != "customer":
        raise HTTPException(
            status_code=403,
            detail="Only customer accounts can place orders."
        )

    # Find the registered customer's profile, or create a guest profile.
    if current_user is not None:
        customer = db.query(Customers).filter(
            Customers.user_id == current_user.id
        ).first()

        if customer is None:
            raise HTTPException(
                status_code=400,
                detail="Customer profile not found. Please contact support."
            )
    else:
        customer = Customers(
            name=checkout_data.recipient_name,
            phone=checkout_data.delivery_phone,
            user_id=None,
        )
        db.add(customer)
        db.flush()

    guest_tracking_token = None
    guest_tracking_token_hash = None

    if current_user is None:
        guest_tracking_token = secrets.token_urlsafe(32)
        guest_tracking_token_hash = hashlib.sha256(
            guest_tracking_token.encode("utf-8")
        ).hexdigest()

    payment_method = checkout_data.payment_method

    if payment_method not in ("Cash on Delivery", "M-Pesa"):
        raise HTTPException(
            status_code=400,
            detail="Unsupported payment method."
        )

    if payment_method == "M-Pesa":
        if not checkout_data.mpesa_phone:
            raise HTTPException(
                status_code=400,
                detail="An M-Pesa phone number is required."
            )

    requested_items = {}

    for item in checkout_data.items:
        key = (item.clothing_id, item.variant_id)

        if key not in requested_items:
            requested_items[key] = {
                "quantity": 0,
                "selected_size": item.selected_size,
            }

        existing_size = requested_items[key]["selected_size"]

        if (
            existing_size
            and item.selected_size
            and existing_size != item.selected_size
        ):
            raise HTTPException(
                status_code=400,
                detail="Conflicting sizes were submitted for one cart item."
            )

        requested_items[key]["quantity"] += item.quantity

    try:
        clothing_ids = sorted({
            clothing_id
            for clothing_id, variant_id in requested_items
        })

        clothing_items = (
            db.query(Clothes)
            .filter(Clothes.clothing_id.in_(clothing_ids))
            .order_by(Clothes.clothing_id)
            .with_for_update()
            .all()
        )

        products_by_id = {
            product.clothing_id: product
            for product in clothing_items
        }

        if set(clothing_ids) - set(products_by_id):
            raise HTTPException(
                status_code=404,
                detail="One or more selected products could not be found."
            )

        variant_ids = sorted({
            variant_id
            for clothing_id, variant_id in requested_items
            if variant_id is not None
        })

        variants = []

        if variant_ids:
            variants = (
                db.query(ClothingVariants)
                .filter(
                    ClothingVariants.variant_id.in_(variant_ids)
                )
                .order_by(ClothingVariants.variant_id)
                .with_for_update()
                .all()
            )

        variants_by_id = {
            variant.variant_id: variant
            for variant in variants
        }

        subtotal = Decimal("0.00")
        resolved_items = []

        for (clothing_id, variant_id), item_data in requested_items.items():
            product = products_by_id[clothing_id]

            variant, actual_size = validate_product_selection(
                product,
                variant_id,
                item_data["selected_size"],
                variants_by_id,
            )

            quantity = item_data["quantity"]

            available_stock = (
                variant.quantity if variant else product.quantity
            )

            if available_stock < quantity:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Insufficient stock for {product.name}"
                        + (
                            f" (size {actual_size})"
                            if actual_size else ""
                        )
                        + f". Only {available_stock} available."
                    )
                )

            subtotal += product.price * quantity

            resolved_items.append({
                "product": product,
                "variant": variant,
                "size": actual_size,
                "quantity": quantity,
            })

        promotion_code, discount_amount = calculate_promotion(
            db,
            checkout_data.promotion_code,
            subtotal,
        )

        order_total = subtotal - discount_amount

        # Daraja STK Push accepts whole-number amounts in KSh.
        if payment_method == "M-Pesa":
            if (
                order_total < Decimal("1.00")
                or order_total != order_total.to_integral_value()
            ):
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "M-Pesa checkout requires a total of at least "
                        "KSh 1 in whole shillings. Please adjust your cart."
                    )
                )

        new_order = Orders(
            customer_id=customer.customer_id,
            order_date=date.today(),
            status="Pending",
            payment_method=payment_method,
            payment_status="Unpaid",
            recipient_name=checkout_data.recipient_name,
            delivery_phone=checkout_data.delivery_phone,
            delivery_county=checkout_data.delivery_county,
            delivery_town=checkout_data.delivery_town,
            delivery_address=checkout_data.delivery_address,
            delivery_instructions=checkout_data.delivery_instructions,
            order_total=order_total,
            promotion_code=promotion_code,
            discount_amount=discount_amount,
            guest_tracking_token_hash=guest_tracking_token_hash,
        )

        db.add(new_order)
        db.flush()

        for item in resolved_items:
            product = item["product"]
            variant = item["variant"]
            quantity = item["quantity"]

            db.add(
                OrderItems(
                    order_id=new_order.order_id,
                    clothing_id=product.clothing_id,
                    quantity=quantity,
                    unit_price=product.price,
                    variant_id=variant.variant_id if variant else None,
                    selected_size=item["size"],
                )
            )

            if variant:
                record_variant_stock_movement(
                    db=db,
                    variant=variant,
                    quantity_change=-quantity,
                    reason="sale",
                    order_id=new_order.order_id,
                    notes=(
                        f"Stock reserved for order #{new_order.order_id}"
                    ),
                )
            else:
                record_stock_movement(
                    db=db,
                    product=product,
                    quantity_change=-quantity,
                    reason="sale",
                    order_id=new_order.order_id,
                    notes=f"Stock reserved for order #{new_order.order_id}",
                )

        payment_record = None

        if payment_method == "M-Pesa":
            payment_record = MpesaPayments(
                order_id=new_order.order_id,
                phone_number=checkout_data.mpesa_phone,
                amount=order_total,
                status="Initiated",
            )
            db.add(payment_record)

        db.commit()
        db.refresh(new_order)

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Checkout failed. No order was completed."
        )

    mpesa_checkout_request_id = None
    checkout_message = (
        "Your order was placed successfully. Payment is due on delivery."
        if payment_method == "Cash on Delivery"
        else "Your order was created. M-Pesa payment initiation is being processed."
    )

    # Initiate STK only after the order and reserved stock are committed.
    if payment_method == "M-Pesa":
        try:
            stk_result = initiate_stk_push(
                phone_number=checkout_data.mpesa_phone,
                amount=order_total,
                order_id=new_order.order_id,
            )

            payment_record.merchant_request_id = (
                stk_result.get("MerchantRequestID")
            )
            payment_record.checkout_request_id = (
                stk_result.get("CheckoutRequestID")
            )
            payment_record.status = "Pending"

            mpesa_checkout_request_id = (
                payment_record.checkout_request_id
            )

            checkout_message = (
                stk_result.get("CustomerMessage")
                or "Check your phone and enter your M-Pesa PIN to complete payment."
            )

            db.commit()

        except Exception:
            db.rollback()

            # Do not release stock automatically: Safaricom may have
            # received the request even if our server timed out.
            try:
                payment_record = db.query(MpesaPayments).filter(
                    MpesaPayments.order_id == new_order.order_id
                ).first()

                if payment_record:
                    payment_record.status = "InitiationUnknown"
                    payment_record.result_description = (
                        "STK initiation response was not confirmed. "
                        "Payment status requires reconciliation."
                    )
                    db.commit()
            except Exception:
                db.rollback()

            checkout_message = (
                "Your order was saved, but we could not confirm the "
                "M-Pesa prompt. Do not submit another payment yet. "
                "Keep your order reference and contact support."
            )

    db.refresh(new_order)

    response_data = OrderResponse.model_validate(
        new_order
    ).model_dump()

    response_data.update({
        "guest_tracking_token": guest_tracking_token,
        "mpesa_checkout_request_id": mpesa_checkout_request_id,
        "checkout_message": checkout_message,
    })

    return response_data


# GET ALL ORDERS
@router.get(
    "/orders",
    response_model=list[OrderResponse]
)
def get_orders(
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    query = db.query(Orders)

    if current_user.role != "admin":
        query = query.join(Customers).filter(
            Customers.user_id == current_user.id
        )

    return query.all()


# GET ONE ORDER
@router.get(
    "/orders/{order_id}",
    response_model=OrderResponse
)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    order = db.query(Orders).filter(
        Orders.order_id == order_id
    ).first()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    check_order_access(order, current_user)

    return order


# MARK ORDER AS PAID - ADMIN ONLY
@router.patch(
    "/orders/{order_id}/payment",
    response_model=OrderResponse
)
def mark_order_paid(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only administrators can update payment status"
        )

    order = db.query(Orders).filter(
        Orders.order_id == order_id
    ).first()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    order.payment_status = "Paid"

    if order.payment_confirmed_at is None:
        order.payment_confirmed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(order)

    return order


# ADD ITEM TO AN EXISTING ORDER
@router.post(
    "/orders/{order_id}/items",
    response_model=OrderItemResponse
)
def add_order_item(
    order_id: int,
    item_data: OrderItemCreate,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user),
):
    try:
        order = (
            db.query(Orders)
            .filter(Orders.order_id == order_id)
            .with_for_update()
            .first()
        )

        if not order:
            raise HTTPException(
                status_code=404,
                detail="Order not found."
            )

        check_order_access(order, current_user)

        if (
            order.status != "Pending"
            or order.payment_status != "Unpaid"
        ):
            raise HTTPException(
                status_code=400,
                detail=(
                    "Items cannot be added to an order that is "
                    "no longer pending and unpaid."
                )
            )

        if (
            order.promotion_code
            or (order.discount_amount or Decimal("0.00"))
            > Decimal("0.00")
        ):
            raise HTTPException(
                status_code=400,
                detail=(
                    "Items cannot be added to an order that used "
                    "a promotion. Please create a new checkout order."
                )
            )

        clothing = (
            db.query(Clothes)
            .filter(
                Clothes.clothing_id == item_data.clothing_id
            )
            .with_for_update()
            .first()
        )

        if not clothing:
            raise HTTPException(
                status_code=404,
                detail="Product not found."
            )

        variant = None

        if item_data.variant_id is not None:
            variant = (
                db.query(ClothingVariants)
                .filter(
                    ClothingVariants.variant_id == item_data.variant_id
                )
                .with_for_update()
                .first()
            )

        variants_by_id = {}

        if variant:
            variants_by_id[variant.variant_id] = variant

        selected_variant, actual_size = validate_product_selection(
            clothing,
            item_data.variant_id,
            item_data.selected_size,
            variants_by_id,
        )

        available_stock = (
            selected_variant.quantity
            if selected_variant
            else clothing.quantity
        )

        if available_stock < item_data.quantity:
            raise HTTPException(
                status_code=400,
                detail="Not enough stock available for the selected size."
            )

        new_item = OrderItems(
            order_id=order.order_id,
            clothing_id=clothing.clothing_id,
            quantity=item_data.quantity,
            unit_price=clothing.price,
            variant_id=(
                selected_variant.variant_id
                if selected_variant else None
            ),
            selected_size=actual_size,
        )

        if selected_variant:
            record_variant_stock_movement(
                db=db,
                variant=selected_variant,
                quantity_change=-item_data.quantity,
                reason="sale",
                order_id=order.order_id,
                notes=(
                    f"Additional size {selected_variant.size} "
                    f"added to order #{order.order_id}"
                ),
            )
        else:
            record_stock_movement(
                db=db,
                product=clothing,
                quantity_change=-item_data.quantity,
                reason="sale",
                order_id=order.order_id,
                notes=f"Additional item added to order #{order.order_id}",
            )

        item_total = clothing.price * item_data.quantity

        order.order_total = (
            order.order_total or Decimal("0.00")
        ) + item_total

        db.add(new_item)
        db.commit()
        db.refresh(new_item)

        return new_item

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not add the item to this order."
        )

def normalize_mpesa_phone(phone):
    if not phone:
        return None

    phone = str(phone).strip().replace(" ", "").replace("-", "")

    if phone.startswith("+"):
        phone = phone[1:]

    if phone.startswith("0") and len(phone) == 10:
        phone = "254" + phone[1:]

    return phone


def get_mpesa_callback_metadata(callback):
    metadata = callback.get("CallbackMetadata") or {}
    items = metadata.get("Item") or []

    return {
        item.get("Name"): item.get("Value")
        for item in items
        if item.get("Name")
    }


def restore_failed_mpesa_order_stock(db, order):
    """
    Restore stock once when a payment failure is confirmed.
    The caller must hold the payment and order database locks.
    """

    if order.status == "Cancelled":
        return

    order.status = "Cancelled"
    order.payment_status = "Failed"

    order_items = (
        db.query(OrderItems)
        .filter(OrderItems.order_id == order.order_id)
        .with_for_update()
        .all()
    )

    for item in order_items:
        if item.variant_id:
            variant = (
                db.query(ClothingVariants)
                .filter(
                    ClothingVariants.variant_id == item.variant_id
                )
                .with_for_update()
                .first()
            )

            if variant:
                record_variant_stock_movement(
                    db=db,
                    variant=variant,
                    quantity_change=item.quantity,
                    reason="cancellation",
                    order_id=order.order_id,
                    notes=(
                        "Stock restored after independently verified "
                        f"M-Pesa failure for order #{order.order_id}"
                    ),
                )
        else:
            product = (
                db.query(Clothes)
                .filter(
                    Clothes.clothing_id == item.clothing_id
                )
                .with_for_update()
                .first()
            )

            if product:
                record_stock_movement(
                    db=db,
                    product=product,
                    quantity_change=item.quantity,
                    reason="cancellation",
                    order_id=order.order_id,
                    notes=(
                        "Stock restored after independently verified "
                        f"M-Pesa failure for order #{order.order_id}"
                    ),
                )


def apply_verified_mpesa_result(
    db,
    payment,
    order,
    query_result,
):
    """
    Apply the independent Daraja STK Query result.

    A successful query alone is not enough to mark an order Paid:
    validated callback metadata and a receipt are also required.
    """

    response_code = str(query_result.get("ResponseCode", ""))
    query_result_code = query_result.get("ResultCode")

    if response_code != "0" or query_result_code is None:
        payment.status = "VerificationRequired"
        payment.result_description = (
            "Daraja could not independently confirm the transaction. "
            "Manual reconciliation is required."
        )
        return "VerificationRequired"

    query_result_code = str(query_result_code)
    callback_result_code = str(payment.result_code)

    if query_result_code == "0":
        # The callback and independent Daraja query must agree.
        if (
            callback_result_code != "0"
            or not payment.mpesa_receipt_number
        ):
            payment.status = "VerificationRequired"
            payment.result_description = (
                "Daraja query indicates success, but validated callback "
                "metadata is missing or inconsistent."
            )
            return "VerificationRequired"

        payment.status = "Paid"
        order.payment_status = "Paid"

        if order.payment_confirmed_at is None:
            order.payment_confirmed_at = datetime.now(timezone.utc)

        return "Paid"

    # A failed callback and failed Daraja query agree.
    # A successful callback and failed query are contradictory.
    if callback_result_code == "0":
        payment.status = "VerificationRequired"
        payment.result_description = (
            "Callback and Daraja query returned conflicting outcomes."
        )
        return "VerificationRequired"

    payment.status = "Failed"

    restore_failed_mpesa_order_stock(db, order)

    return "Failed"


@router.post("/orders/{order_id}/mpesa/reconcile")
def reconcile_mpesa_payment(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user),
):
    """
    Administrator-only payment reconciliation.

    Rechecks an M-Pesa checkout against Daraja.
    It never trusts a browser request to mark an order as paid.
    """

    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only administrators can reconcile M-Pesa payments."
        )

    payment = (
        db.query(MpesaPayments)
        .filter(MpesaPayments.order_id == order_id)
        .first()
    )

    if payment is None:
        raise HTTPException(
            status_code=404,
            detail="M-Pesa payment not found."
        )

    if payment.status in ("Paid", "Failed"):
        return {
            "order_id": order_id,
            "payment_status": payment.status,
            "message": "This payment has already been finalized."
        }

    if not payment.checkout_request_id:
        raise HTTPException(
            status_code=409,
            detail=(
                "No Daraja checkout request ID is available. "
                "This payment requires manual investigation."
            )
        )

    checkout_request_id = payment.checkout_request_id

    try:
        query_result = query_stk_push(checkout_request_id)
    except Exception as exc:
        logger.warning(
            "M-Pesa reconciliation query failed for order %s: %s",
            order_id,
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=503,
            detail=(
                "Daraja payment verification is temporarily unavailable. "
                "Please retry later."
            )
        )

    # Reacquire database locks after the network request.
    payment = (
        db.query(MpesaPayments)
        .filter(MpesaPayments.order_id == order_id)
        .with_for_update()
        .first()
    )

    order = (
        db.query(Orders)
        .filter(Orders.order_id == order_id)
        .with_for_update()
        .first()
    )

    if payment is None or order is None:
        raise HTTPException(
            status_code=404,
            detail="Payment or order could not be found."
        )

    if payment.status in ("Paid", "Failed"):
        return {
            "order_id": order_id,
            "payment_status": payment.status,
            "message": "This payment was already finalized."
        }

    try:
        outcome = apply_verified_mpesa_result(
            db,
            payment,
            order,
            query_result,
        )

        db.commit()

    except Exception:
        db.rollback()
        logger.exception(
            "Could not finalize M-Pesa reconciliation for order %s",
            order_id,
        )
        raise HTTPException(
            status_code=500,
            detail="Payment reconciliation could not be saved."
        )

    return {
        "order_id": order_id,
        "payment_status": outcome,
        "message": (
            "Payment reconciliation completed."
            if outcome in ("Paid", "Failed")
            else "Payment remains under verification."
        )
    }


@router.post("/mpesa/callback")
def mpesa_callback(
    payload: dict,
    db: Session = Depends(get_db),
):
    """
    Safaricom Daraja STK callback.

    Callback metadata is validated and saved first.
    Daraja STK Query is then called outside the database transaction.
    Only matching results can finalize the order.
    """

    try:
        stk_callback = (
            payload.get("Body", {})
            .get("stkCallback", {})
        )

        checkout_request_id = stk_callback.get("CheckoutRequestID")
        merchant_request_id = stk_callback.get("MerchantRequestID")
        result_code = stk_callback.get("ResultCode")
        result_description = stk_callback.get("ResultDesc", "")

        if not checkout_request_id or result_code is None:
            return {
                "ResultCode": 0,
                "ResultDesc": "Callback received"
            }

        callback_result_code = str(result_code)

        payment = (
            db.query(MpesaPayments)
            .filter(
                MpesaPayments.checkout_request_id
                == checkout_request_id
            )
            .with_for_update()
            .first()
        )

        if payment is None:
            return {
                "ResultCode": 0,
                "ResultDesc": "Callback received"
            }

        if payment.status in ("Paid", "Failed"):
            return {
                "ResultCode": 0,
                "ResultDesc": "Callback already processed"
            }

        if (
            payment.merchant_request_id
            and payment.merchant_request_id != merchant_request_id
        ):
            payment.status = "VerificationRequired"
            payment.result_description = (
                "Merchant request ID did not match."
            )
            payment.callback_received_at = datetime.now(timezone.utc)
            db.commit()

            return {
                "ResultCode": 0,
                "ResultDesc": "Callback requires verification"
            }

        # Do not overwrite previously received callback information.
        if payment.callback_received_at is None:
            payment.callback_received_at = datetime.now(timezone.utc)
            payment.result_code = callback_result_code
            payment.result_description = str(result_description)[:500]

            if callback_result_code == "0":
                metadata = get_mpesa_callback_metadata(stk_callback)

                callback_amount = metadata.get("Amount")
                callback_phone = metadata.get("PhoneNumber")
                receipt_number = metadata.get("MpesaReceiptNumber")
                transaction_date = metadata.get("TransactionDate")

                try:
                    valid_amount = (
                        Decimal(str(callback_amount))
                        == Decimal(str(payment.amount))
                    )
                except Exception:
                    valid_amount = False

                valid_phone = (
                    normalize_mpesa_phone(callback_phone)
                    == normalize_mpesa_phone(payment.phone_number)
                )

                if not (
                    valid_amount
                    and valid_phone
                    and receipt_number
                ):
                    payment.status = "VerificationRequired"
                    payment.result_description = (
                        "Successful callback received, but its amount, "
                        "phone or receipt did not pass validation."
                    )
                    db.commit()

                    return {
                        "ResultCode": 0,
                        "ResultDesc": "Payment requires verification"
                    }

                payment.mpesa_receipt_number = str(receipt_number)[:50]

                if transaction_date:
                    try:
                        parsed_date = datetime.strptime(
                            str(transaction_date),
                            "%Y%m%d%H%M%S"
                        )

                        payment.transaction_date = parsed_date.replace(
                            tzinfo=timezone(timedelta(hours=3))
                        )
                    except ValueError:
                        payment.transaction_date = None

            payment.status = "VerificationRequired"
            db.commit()

        # Network request happens after releasing database locks.
        try:
            query_result = query_stk_push(checkout_request_id)

        except Exception as exc:
            logger.warning(
                "Daraja query unavailable for checkout %s: %s",
                checkout_request_id,
                type(exc).__name__,
            )

            return {
                "ResultCode": 0,
                "ResultDesc": (
                    "Callback received; payment verification is pending."
                )
            }

        # Lock both records again before applying the query result.
        payment = (
            db.query(MpesaPayments)
            .filter(
                MpesaPayments.checkout_request_id
                == checkout_request_id
            )
            .with_for_update()
            .first()
        )

        if payment is None:
            return {
                "ResultCode": 0,
                "ResultDesc": "Callback received"
            }

        order = (
            db.query(Orders)
            .filter(Orders.order_id == payment.order_id)
            .with_for_update()
            .first()
        )

        if order is None:
            return {
                "ResultCode": 0,
                "ResultDesc": "Callback received"
            }

        if payment.status in ("Paid", "Failed"):
            return {
                "ResultCode": 0,
                "ResultDesc": "Callback already processed"
            }

        outcome = apply_verified_mpesa_result(
            db,
            payment,
            order,
            query_result,
        )

        db.commit()

        return {
            "ResultCode": 0,
            "ResultDesc": (
                "Payment confirmed"
                if outcome == "Paid"
                else (
                    "Failed payment recorded"
                    if outcome == "Failed"
                    else "Payment requires verification"
                )
            )
        }

    except Exception:
        db.rollback()

        logger.exception(
            "Unexpected M-Pesa callback processing error"
        )

        # Safaricom receives an acknowledgement, but the order is
        # never marked Paid unless the verification checks pass.
        return {
            "ResultCode": 0,
            "ResultDesc": (
                "Callback received; payment requires review."
            )
        }
