
from sqlalchemy.orm import Session

from models import Clothes, InventoryMovements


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
    Update stock and record the movement in the same database transaction.

    The caller is responsible for committing or rolling back the transaction.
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
