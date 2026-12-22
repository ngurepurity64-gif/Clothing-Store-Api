
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.exc import IntegrityError
from pydantic import BaseModel, Field, field_validator

from database import get_db
from models import (
    Clothes,
    Users,
    OrderItems,
    ClothingVariants,
    InventoryMovements,
)
from schemas import (
    ClothesCreate,
    ClothesResponse,
    ClothingVariantCreate,
    ClothingVariantUpdate,
)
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


# =====================================================
# GET ALL PRODUCTS - PUBLIC
# =====================================================
@router.get("/clothes", response_model=list[ClothesResponse])
def get_clothes(db: Session = Depends(get_db)):
    return (
        db.query(Clothes)
        .options(selectinload(Clothes.variants))
        .all()
    )

# =====================================================
# GET ONE PRODUCT - PUBLIC
# =====================================================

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


# =====================================================
# CREATE PRODUCT - ADMIN
# =====================================================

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
        department=clothes_data.department,
        description=clothes_data.description,
        quantity=0,
        price=clothes_data.price,
        image_url=clothes_data.image_url
    )

    db.add(new_clothes)
    db.commit()
    db.refresh(new_clothes)

    return new_clothes


# =====================================================
# UPDATE PRODUCT DETAILS - ADMIN
# =====================================================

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
    clothing.department = clothes_data.department
    clothing.description = clothes_data.description
    clothing.price = clothes_data.price
    clothing.image_url = clothes_data.image_url

    db.commit()
    db.refresh(clothing)

    return clothing


# =====================================================
# CREATE PRODUCT SIZE VARIANT - ADMIN
# =====================================================

@router.post(
    "/clothes/{clothing_id}/variants",
    status_code=status.HTTP_201_CREATED
)
def create_clothing_variant(
    clothing_id: int,
    variant_data: ClothingVariantCreate,
    db: Session = Depends(get_db),
    current_user: Users = Depends(require_admin)
):
    clothing = db.query(Clothes).filter(
        Clothes.clothing_id == clothing_id
    ).first()

    if clothing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clothing item not found."
        )

    size = variant_data.size.strip()

    if not size:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Size cannot be empty."
        )

    existing_variant = db.query(ClothingVariants).filter(
        ClothingVariants.clothing_id == clothing_id,
        ClothingVariants.size.ilike(size)
    ).first()

    if existing_variant:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This size already exists for this product."
        )

    new_variant = ClothingVariants(
        clothing_id=clothing_id,
        size=size,
        quantity=0,
        is_active=1 if variant_data.is_active else 0
    )

    try:
        db.add(new_variant)
        db.commit()
        db.refresh(new_variant)

        return {
            "message": "Product size created successfully. Add stock separately.",
            "variant_id": new_variant.variant_id,
            "clothing_id": new_variant.clothing_id,
            "size": new_variant.size,
            "quantity": new_variant.quantity,
            "is_active": bool(new_variant.is_active)
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This size already exists for this product."
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not create product size."
        )


# =====================================================
# UPDATE PRODUCT SIZE STATUS - ADMIN
# =====================================================

@router.put("/clothes/{clothing_id}/variants/{variant_id}")
def update_clothing_variant(
    clothing_id: int,
    variant_id: int,
    variant_data: ClothingVariantUpdate,
    db: Session = Depends(get_db),
    current_user: Users = Depends(require_admin)
):
    variant = db.query(ClothingVariants).filter(
        ClothingVariants.variant_id == variant_id,
        ClothingVariants.clothing_id == clothing_id
    ).first()

    if variant is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product size not found."
        )

    if variant_data.size is not None:
        if variant_data.size.strip() != variant.size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Existing size labels cannot be renamed. Create a new size instead."
            )

    if variant_data.is_active is not None:
        variant.is_active = 1 if variant_data.is_active else 0

    db.commit()
    db.refresh(variant)

    return {
        "message": "Product size updated successfully.",
        "variant_id": variant.variant_id,
        "clothing_id": variant.clothing_id,
        "size": variant.size,
        "quantity": variant.quantity,
        "is_active": bool(variant.is_active)
    }


# =====================================================
# ADJUST SIZE-SPECIFIC INVENTORY - ADMIN
# =====================================================

@router.post(
    "/clothes/{clothing_id}/variants/{variant_id}/inventory"
)
def adjust_variant_inventory(
    clothing_id: int,
    variant_id: int,
    adjustment: StockAdjustment,
    db: Session = Depends(get_db),
    current_user: Users = Depends(require_admin)
):
    try:
        variant = (
            db.query(ClothingVariants)
            .filter(
                ClothingVariants.variant_id == variant_id,
                ClothingVariants.clothing_id == clothing_id
            )
            .with_for_update()
            .first()
        )

        if variant is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product size not found."
            )

        if not variant.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot adjust stock for an inactive size."
            )

        if adjustment.reason == "restock" and adjustment.quantity_change < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Restocking must increase stock."
            )

        quantity_before = variant.quantity
        quantity_after = quantity_before + adjustment.quantity_change

        if quantity_after < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Insufficient stock. Quantity cannot become negative."
            )

        variant.quantity = quantity_after

        movement = InventoryMovements(
            clothing_id=clothing_id,
            variant_id=variant.variant_id,
            size=variant.size,
            order_id=None,
            actor_user_id=current_user.id,
            quantity_before=quantity_before,
            quantity_change=adjustment.quantity_change,
            quantity_after=quantity_after,
            reason=adjustment.reason,
            notes=adjustment.notes
        )

        db.add(movement)
        db.commit()
        db.refresh(movement)

        return {
            "message": "Size inventory updated successfully.",
            "clothing_id": clothing_id,
            "variant_id": variant.variant_id,
            "size": variant.size,
            "quantity_before": movement.quantity_before,
            "quantity_change": movement.quantity_change,
            "quantity_after": movement.quantity_after,
            "reason": movement.reason,
            "movement_id": movement.movement_id
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not update size inventory."
        )


# =====================================================
# ADJUST LEGACY PRODUCT-LEVEL INVENTORY - ADMIN
# =====================================================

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


# =====================================================
# DELETE PRODUCT - PROTECT ORDER HISTORY
# =====================================================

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
