
from sqlalchemy.orm import Session

from models import (
    Clothes,
    ClothingVariants,
    InventoryMovements,
)


ALLOWED_MOVEMENT_REASONS = {
    "restock",
    "sale",
    "return",
    "cancellation",
    "adjustment",
}


def record_stock_movement(
    db: Session,
    product: Clothes,
    quantity_change: int,
    reason: str,
    actor_user_id: int | None = None,
    order_id: int | None = None,
    notes: str | None = None,
):
    """
    Update product-level stock and record the movement.

    The caller is responsible for committing or rolling back.
    """

    if reason not in ALLOWED_MOVEMENT_REASONS:
        raise ValueError("Invalid inventory movement reason.")

    if isinstance(quantity_change, bool) or not isinstance(quantity_change, int):
        raise ValueError("Stock change must be a whole number.")

    if quantity_change == 0:
        raise ValueError("Stock change cannot be zero.")

    quantity_before = product.quantity
    quantity_after = quantity_before + quantity_change

    if quantity_after < 0:
        raise ValueError("Insufficient stock.")

    movement = InventoryMovements(
        clothing_id=product.clothing_id,
        order_id=order_id,
        actor_user_id=actor_user_id,
        quantity_before=quantity_before,
        quantity_change=quantity_change,
        quantity_after=quantity_after,
        reason=reason,
        notes=notes,
    )

    product.quantity = quantity_after
    db.add(movement)

    return movement


def record_variant_stock_movement(
    db: Session,
    variant: ClothingVariants,
    quantity_change: int,
    reason: str,
    actor_user_id: int | None = None,
    order_id: int | None = None,
    notes: str | None = None,
):
    """
    Update size-specific stock and record the movement.

    Does not modify the parent product's quantity.
    The caller is responsible for committing or rolling back.
    """

    if reason not in ALLOWED_MOVEMENT_REASONS:
        raise ValueError("Invalid inventory movement reason.")

    if isinstance(quantity_change, bool) or not isinstance(quantity_change, int):
        raise ValueError("Stock change must be a whole number.")

    if quantity_change == 0:
        raise ValueError("Stock change cannot be zero.")

    quantity_before = variant.quantity
    quantity_after = quantity_before + quantity_change

    if quantity_after < 0:
        raise ValueError("Insufficient stock for this size.")

    movement = InventoryMovements(
        clothing_id=variant.clothing_id,
        variant_id=variant.variant_id,
        size=variant.size,
        order_id=order_id,
        actor_user_id=actor_user_id,
        quantity_before=quantity_before,
        quantity_change=quantity_change,
        quantity_after=quantity_after,
        reason=reason,
        notes=notes,
    )

    variant.quantity = quantity_after
    db.add(movement)

    return movement
