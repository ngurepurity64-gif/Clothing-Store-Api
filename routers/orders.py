
from datetime import date, datetime, timezone
from decimal import Decimal
from inventory import record_stock_movement
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db
from models import Clothes, Customers, Orders, OrderItems, Users, Promotions
from schemas import (
    OrderCreate,
    OrderItemCreate,
    OrderItemResponse,
    OrderResponse,
    CheckoutCreate,
)
from routers.auth import get_current_user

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
        subtotal * Decimal(promotion.discount_percent) / Decimal("100")
    ).quantize(Decimal("0.01"))

    return code, min(discount, subtotal)

# Helper - Check whether a user owns an order
def check_order_access(order, current_user):
    if current_user.role == "admin":
        return

    if order.customer.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not allowed to access this order"
        )


# POST - Create an order for the logged-in customer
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
            status_code=status.HTTP_400_BAD_REQUEST,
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


# POST - Complete a multi-product cart checkout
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
            status_code=status.HTTP_403_FORBIDDEN,
            detail="A customer account is required to place an order"
        )

    customer = db.query(Customers).filter(
        Customers.user_id == current_user.id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Customer profile not found. Please contact support."
        )

    # Combine repeated product IDs into one quantity.
    requested_items = {}

    for item in checkout_data.items:
        requested_items[item.clothing_id] = (
            requested_items.get(item.clothing_id, 0) + item.quantity
        )


    try:
        # Lock products in a consistent order to reduce
        # the possibility of concurrent checkout deadlocks.
        clothing_items = (
            db.query(Clothes)
            .filter(Clothes.clothing_id.in_(requested_items.keys()))
            .order_by(Clothes.clothing_id)
            .with_for_update()
            .all()
        )

        products_by_id = {
            product.clothing_id: product
            for product in clothing_items
        }

        # Confirm that every requested product exists.
        missing_ids = set(requested_items) - set(products_by_id)

        if missing_ids:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="One or more selected products could not be found."
            )

        # Validate stock and calculate subtotal using database prices.
        subtotal = Decimal("0.00")

        for clothing_id, quantity in requested_items.items():
            product = products_by_id[clothing_id]

            if product.quantity < quantity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Insufficient stock for {product.name}. "
                           f"Only {product.quantity} available."
                )

            subtotal += product.price * quantity

        # Validate promotion and calculate discount.
        promotion_code, discount_amount = calculate_promotion(
            db,
            checkout_data.promotion_code,
            subtotal
        )

        # Final amount payable.
        order_total = subtotal - discount_amount

        # Create the order with delivery details.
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
            discount_amount=discount_amount
        )

        db.add(new_order)
        db.flush()

        # Create all order items and deduct stock.
        for clothing_id, quantity in requested_items.items():
            product = products_by_id[clothing_id]

            order_item = OrderItems(
                order_id=new_order.order_id,
                clothing_id=clothing_id,
                quantity=quantity,
                unit_price=product.price
            )

            db.add(order_item)

            record_stock_movement(
                db=db,
                product=product,
                quantity_change=-quantity,
                reason="sale",
                order_id=new_order.order_id,
                notes=f"Stock deducted for order #{new_order.order_id}",
            )

        # Save everything as one transaction.
        db.commit()
        db.refresh(new_order)

        return new_order

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Checkout failed. No order was completed."
        )


# GET all orders - Admin sees all; customer sees their own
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


# GET one order - Owner or administrator only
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
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    check_order_access(order, current_user)

    return order


# PATCH - Mark an order as paid (Admin only)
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
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can update payment status"
        )

    order = db.query(Orders).filter(
        Orders.order_id == order_id
    ).first()

    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    order.payment_status = "Paid"

    if order.payment_confirmed_at is None:
        order.payment_confirmed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(order)

    return order


@router.post("/orders/{order_id}/items", response_model=OrderItemResponse)
def add_order_item(
    order_id: int,
    item_data: OrderItemCreate,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user),
):
    try:
        # Lock the order while updating it.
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

        # Only pending, unpaid orders can receive additional items.
        if order.status != "Pending" or order.payment_status != "Unpaid":
            raise HTTPException(
                status_code=400,
                detail="Items cannot be added to an order that is no longer pending and unpaid."
            )

        # Prevent incorrect totals on promotion-based checkout orders.
        if (
            order.promotion_code
            or (order.discount_amount or Decimal("0.00")) > Decimal("0.00")
        ):
            raise HTTPException(
                status_code=400,
                detail="Items cannot be added to an order that used a promotion. Please create a new checkout order."
            )

        # Lock the product before checking and reducing stock.
        clothing = (
            db.query(Clothes)
            .filter(Clothes.clothing_id == item_data.clothing_id)
            .with_for_update()
            .first()
        )

        if not clothing:
            raise HTTPException(
                status_code=404,
                detail="Product not found."
            )

        if clothing.quantity < item_data.quantity:
            raise HTTPException(
                status_code=400,
                detail="Not enough stock available."
            )

        new_item = OrderItems(
            order_id=order.order_id,
            clothing_id=clothing.clothing_id,
            quantity=item_data.quantity,
            unit_price=clothing.price,
        )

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
