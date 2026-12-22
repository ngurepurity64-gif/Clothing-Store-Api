
from datetime import date, datetime, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db
from models import (
    Clothes,
    ClothingVariants,
    Customers,
    Orders,
    OrderItems,
    Users,
    Promotions,
)
from schemas import (
    OrderCreate,
    OrderItemCreate,
    OrderItemResponse,
    OrderResponse,
    CheckoutCreate,
)
from routers.auth import get_current_user
from inventory import (
    record_stock_movement,
    record_variant_stock_movement,
)

router = APIRouter()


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
    current_user: Users = Depends(get_current_user)
):
    if current_user.role != "customer":
        raise HTTPException(
            status_code=403,
            detail="A customer account is required to place an order"
        )

    customer = db.query(Customers).filter(
        Customers.user_id == current_user.id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=400,
            detail="Customer profile not found. Please contact support."
        )

    # Group by product AND variant, not product alone.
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

        missing_ids = set(clothing_ids) - set(products_by_id)

        if missing_ids:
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

        # Validate every requested product and size before creating
        # the order or deducting any stock.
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

        new_order = Orders(
            customer_id=customer.customer_id,
            order_date=date.today(),
            status="Pending",
            payment_method="Cash on Delivery",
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
        )

        db.add(new_order)
        db.flush()

        for item in resolved_items:
            product = item["product"]
            variant = item["variant"]
            quantity = item["quantity"]

            order_item = OrderItems(
                order_id=new_order.order_id,
                clothing_id=product.clothing_id,
                quantity=quantity,
                unit_price=product.price,
                variant_id=variant.variant_id if variant else None,
                selected_size=item["size"],
            )

            db.add(order_item)

            if variant:
                record_variant_stock_movement(
                    db=db,
                    variant=variant,
                    quantity_change=-quantity,
                    reason="sale",
                    order_id=new_order.order_id,
                    notes=(
                        f"Size {variant.size} deducted for "
                        f"order #{new_order.order_id}"
                    ),
                )
            else:
                record_stock_movement(
                    db=db,
                    product=product,
                    quantity_change=-quantity,
                    reason="sale",
                    order_id=new_order.order_id,
                    notes=f"Stock deducted for order #{new_order.order_id}",
                )

        db.commit()
        db.refresh(new_order)

        return new_order

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Checkout failed. No order was completed."
        )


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
