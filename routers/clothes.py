
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field, field_validator

from database import get_db
from models import Clothes, Users, OrderItems
from schemas import ClothesCreate, ClothesResponse
from routers.auth import require_admin
from inventory import record_stock_movement


router = APIRouter()


class StockAdjustment(BaseModel):
    quantity_change: int
    reason: str = Field(pattern=r"^(restock|adjustment)$")
    notes: str | None = Field(default=None, max_length=500)

    @field_validator("quantity_change")
    @classmethod
    def quantity_must_not_be_zero(cls, value):
        if value == 0:
            raise ValueError("Stock change cannot be zero.")
        return value


# GET all clothes - Public access
@router.get("/clothes", response_model=list[ClothesResponse])
def get_clothes(db: Session = Depends(get_db)):
    return db.query(Clothes).all()


# GET one clothing item - Public access
@router.get("/clothes/{clothing_id}", response_model=ClothesResponse)
def get_clothing(
    clothing_id: int,
    db: Session = Depends(get_db)
):
    clothing = db.query(Clothes).filter(
        Clothes.clothing_id == clothing_id
    ).first()

    if clothing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clothing item not found"
        )

    return clothing


# POST - Add new clothes - Admin only
@router.post(
    "/clothes",
    response_model=ClothesResponse,
    status_code=status.HTTP_201_CREATED
)
def create_clothes(
    clothes_data: ClothesCreate,
    db: Session = Depends(get_db),
    current_user: Users = Depends(require_admin)
):
    new_clothes = Clothes(
        name=clothes_data.name,
        brand=clothes_data.brand,
        color=clothes_data.color,
        size=clothes_data.size,
        category=clothes_data.category,
        description=clothes_data.description,
        quantity=0,
        price=clothes_data.price,
        image_url=clothes_data.image_url
    )

    db.add(new_clothes)
    db.commit()
    db.refresh(new_clothes)

    return new_clothes


# PUT - Update clothing details - Admin only
@router.put(
    "/clothes/{clothing_id}",
    response_model=ClothesResponse
)
def update_clothing(
    clothing_id: int,
    clothes_data: ClothesCreate,
    db: Session = Depends(get_db),
    current_user: Users = Depends(require_admin)
):
    clothing = db.query(Clothes).filter(
        Clothes.clothing_id == clothing_id
    ).first()

    if clothing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clothing item not found"
        )

    if clothes_data.quantity != clothing.quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Stock cannot be changed here. Use the inventory adjustment endpoint."
        )

    clothing.name = clothes_data.name
    clothing.brand = clothes_data.brand
    clothing.color = clothes_data.color
    clothing.size = clothes_data.size
    clothing.category = clothes_data.category
    clothing.description = clothes_data.description
    clothing.price = clothes_data.price
    clothing.image_url = clothes_data.image_url

    db.commit()
    db.refresh(clothing)

    return clothing


# POST - Adjust inventory - Admin only
@router.post("/clothes/{clothing_id}/inventory")
def adjust_inventory(
    clothing_id: int,
    adjustment: StockAdjustment,
    db: Session = Depends(get_db),
    current_user: Users = Depends(require_admin)
):
    try:
        clothing = (
            db.query(Clothes)
            .filter(Clothes.clothing_id == clothing_id)
            .with_for_update()
            .first()
        )

        if clothing is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Clothing item not found."
            )

        if adjustment.reason == "restock" and adjustment.quantity_change < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Restocking must increase stock."
            )

        movement = record_stock_movement(
            db=db,
            product=clothing,
            quantity_change=adjustment.quantity_change,
            reason=adjustment.reason,
            actor_user_id=current_user.id,
            notes=adjustment.notes,
        )

        db.commit()
        db.refresh(movement)

        return {
            "message": "Inventory updated successfully.",
            "clothing_id": clothing.clothing_id,
            "quantity_before": movement.quantity_before,
            "quantity_change": movement.quantity_change,
            "quantity_after": movement.quantity_after,
            "reason": movement.reason,
            "movement_id": movement.movement_id,
        }

    except HTTPException:
        db.rollback()
        raise

    except ValueError as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not update inventory."
        )


# DELETE - Protect products with order history - Admin only
@router.delete("/clothes/{clothing_id}")
def delete_clothing(
    clothing_id: int,
    db: Session = Depends(get_db),
    current_user: Users = Depends(require_admin)
):
    clothing = db.query(Clothes).filter(
        Clothes.clothing_id == clothing_id
    ).first()

    if clothing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clothing item not found"
        )

    has_order_history = db.query(OrderItems).filter(
        OrderItems.clothing_id == clothing_id
    ).first()

    if has_order_history:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This product has order history and cannot be deleted."
        )

    db.delete(clothing)
    db.commit()

    return {
        "message": "Clothing item deleted successfully"
    }
