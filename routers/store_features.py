from datetime import datetime, timezone
import csv
import io
from fastapi.responses import StreamingResponse
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session
from database import get_db
from models import (Users, Clothes, Orders, OrderItems, Customers, WishlistItems, ProductReviews, Promotions, NewsletterSubscribers)
from routers.auth import get_current_user, require_admin
from schemas import ReviewCreate, PromotionCreate, NewsletterCreate, OrderStatusUpdate
from models import Orders, Users, Clothes, OrderItems
from inventory import record_stock_movement
router = APIRouter(tags=["Store features"])

@router.get("/wishlist")
def get_wishlist(db: Session = Depends(get_db), user: Users = Depends(get_current_user)):
    rows = db.query(WishlistItems).filter(WishlistItems.user_id == user.id).all()
    ids = [row.clothing_id for row in rows]
    return db.query(Clothes).filter(Clothes.clothing_id.in_(ids)).all() if ids else []

@router.post("/wishlist/{clothing_id}", status_code=201)
def add_wishlist(clothing_id: int, db: Session = Depends(get_db), user: Users = Depends(get_current_user)):
    if not db.query(Clothes).filter(Clothes.clothing_id == clothing_id).first():
        raise HTTPException(404, "Product not found")
    exists = db.query(WishlistItems).filter_by(user_id=user.id, clothing_id=clothing_id).first()
    if not exists:
        db.add(WishlistItems(user_id=user.id, clothing_id=clothing_id)); db.commit()
    return {"message": "Added to wishlist"}

@router.delete("/wishlist/{clothing_id}")
def remove_wishlist(clothing_id: int, db: Session = Depends(get_db), user: Users = Depends(get_current_user)):
    db.query(WishlistItems).filter_by(user_id=user.id, clothing_id=clothing_id).delete(); db.commit()
    return {"message": "Removed from wishlist"}

@router.get("/products/{clothing_id}/reviews")
def get_reviews(clothing_id: int, db: Session = Depends(get_db)):
    rows = db.query(ProductReviews).filter_by(clothing_id=clothing_id, is_approved=1).order_by(ProductReviews.created_at.desc()).all()
    return [{"review_id": r.review_id, "rating": r.rating, "title": r.title, "comment": r.comment, "created_at": r.created_at} for r in rows]


@router.post("/reviews", status_code=201)
def create_review(
    data: ReviewCreate,
    db: Session = Depends(get_db),
    user: Users = Depends(get_current_user),
):
    if user.role != "customer":
        raise HTTPException(
            status_code=403,
            detail="Customer account required."
        )

    product = (
        db.query(Clothes)
        .filter_by(clothing_id=data.clothing_id)
        .first()
    )

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found."
        )

    customer = (
        db.query(Customers)
        .filter_by(user_id=user.id)
        .first()
    )

    if not customer:
        raise HTTPException(
            status_code=403,
            detail="Customer profile not found."
        )

    # A review is allowed only after delivery.
    delivered_purchase = (
        db.query(OrderItems)
        .join(Orders, OrderItems.order_id == Orders.order_id)
        .filter(
            Orders.customer_id == customer.customer_id,
            Orders.status == "Delivered",
            OrderItems.clothing_id == data.clothing_id,
        )
        .first()
    )

    if not delivered_purchase:
        raise HTTPException(
            status_code=403,
            detail="You can review this product only after it has been delivered."
        )

    # One review per customer per product.
    existing_review = (
        db.query(ProductReviews)
        .filter_by(
            user_id=user.id,
            clothing_id=data.clothing_id,
        )
        .first()
    )

    if existing_review:
        raise HTTPException(
            status_code=409,
            detail="You have already submitted a review for this product."
        )

    review = ProductReviews(
        user_id=user.id,
        clothing_id=data.clothing_id,
        rating=data.rating,
        title=data.title,
        comment=data.comment,
        is_approved=0,
        created_at=datetime.now(timezone.utc),
    )

    try:
        db.add(review)
        db.commit()
        db.refresh(review)

        return {
            "review_id": review.review_id,
            "message": "Review submitted for moderation.",
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not submit your review."
        )

@router.get("/admin/reviews")
def pending_reviews(db: Session = Depends(get_db), admin: Users = Depends(require_admin)):
    rows = db.query(ProductReviews).filter_by(is_approved=0).order_by(ProductReviews.created_at.desc()).all()
    return [{"review_id": r.review_id, "clothing_id": r.clothing_id, "user_id": r.user_id, "rating": r.rating, "title": r.title, "comment": r.comment, "created_at": r.created_at} for r in rows]

@router.patch("/admin/reviews/{review_id}")
def moderate_review(review_id: int, approved: bool, db: Session = Depends(get_db), admin: Users = Depends(require_admin)):
    review = db.query(ProductReviews).filter_by(review_id=review_id).first()
    if not review: raise HTTPException(404, "Review not found")
    if approved: review.is_approved = 1
    else: db.delete(review)
    db.commit(); return {"message": "Review approved" if approved else "Review rejected"}


@router.get("/promotions")
def active_promotions(db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)

    def to_utc(value):
        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)

    rows = (
        db.query(Promotions)
        .filter(Promotions.is_active == 1)
        .all()
    )

    active = []

    for promotion in rows:
        starts_at = to_utc(promotion.starts_at)
        ends_at = to_utc(promotion.ends_at)

        if starts_at is not None and starts_at > now:
            continue

        if ends_at is not None and ends_at < now:
            continue

        active.append({
            "code": promotion.code,
            "description": promotion.description,
            "discount_percent": promotion.discount_percent,
        })

    return active

@router.post("/admin/promotions", status_code=201)
def create_promotion(data: PromotionCreate, db: Session = Depends(get_db), admin: Users = Depends(require_admin)):
    code = data.code.strip().upper()
    if db.query(Promotions).filter(func.upper(Promotions.code) == code).first(): raise HTTPException(409, "Promotion code already exists")
    promo = Promotions(code=code, description=data.description, discount_percent=data.discount_percent, is_active=int(data.is_active), starts_at=data.starts_at, ends_at=data.ends_at)
    db.add(promo); db.commit(); db.refresh(promo); return {"promotion_id": promo.promotion_id, "code": promo.code}

@router.post("/newsletter", status_code=201)
def subscribe_newsletter(data: NewsletterCreate, db: Session = Depends(get_db)):
    email = str(data.email).lower()
    existing = db.query(NewsletterSubscribers).filter_by(email=email).first()
    if existing: existing.is_active = 1
    else: db.add(NewsletterSubscribers(email=email, subscribed_at=datetime.now(timezone.utc)))
    db.commit(); return {"message": "Thanks for subscribing"}


@router.patch("/admin/orders/{order_id}/status")
def update_order_status(
    order_id: int,
    data: OrderStatusUpdate,
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin)
):
    try:
        order = (
            db.query(Orders)
            .filter(Orders.order_id == order_id)
            .with_for_update()
            .first()
        )

        if not order:
            raise HTTPException(404, "Order not found")

        # Do not process the same status change twice.
        if order.status == data.status:
            return {
                "order_id": order.order_id,
                "status": order.status,
                "message": "Order already has this status."
            }

        # A cancelled order cannot be reopened.
        if order.status == "Cancelled":
            raise HTTPException(
                400,
                "A cancelled order cannot be reopened."
            )

        # Dispatched and delivered orders require a return process.
        if data.status == "Cancelled" and order.status in (
            "Dispatched",
            "Delivered"
        ):
            raise HTTPException(
                400,
                "Dispatched or delivered orders must use the returns process."
            )

        # Restore inventory when an order is cancelled.
        if data.status == "Cancelled":
            order_items = (
                db.query(OrderItems)
                .filter(OrderItems.order_id == order_id)
                .all()
            )

            for item in order_items:
                clothing = (
                    db.query(Clothes)
                    .filter(
                        Clothes.clothing_id == item.clothing_id
                    )
                    .with_for_update()
                    .first()
                )

                if not clothing:
                    raise HTTPException(
                        404,
                        f"Product {item.clothing_id} was not found."
                    )

                record_stock_movement(
                    db=db,
                    product=clothing,
                    quantity_change=item.quantity,
                    reason="cancellation",
                    actor_user_id=admin.id,
                    order_id=order.order_id,
                    notes=f"Stock restored after cancellation of order #{order_id}",
                )

        order.status = data.status

        db.commit()
        db.refresh(order)

        return {
            "order_id": order.order_id,
            "status": order.status,
            "message": "Order status updated successfully."
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            500,
            "Could not update order status."
        )


@router.get("/admin/analytics")
def admin_analytics(db: Session = Depends(get_db), admin: Users = Depends(require_admin)):
    orders = db.query(Orders).all()
    total_sales = sum((o.order_total or Decimal("0.00")) for o in orders if o.payment_status == "Paid")
    return {"orders": len(orders), "customers": db.query(Customers).count(), "products": db.query(Clothes).count(), "low_stock": db.query(Clothes).filter(Clothes.quantity <= 5).count(), "paid_sales": str(total_sales), "pending_orders": sum(1 for o in orders if o.status in ("Pending", "Processing")), "paid_orders": sum(1 for o in orders if o.payment_status == "Paid")}


@router.get("/admin/reports/sales.csv")
def export_sales_csv(db: Session = Depends(get_db), admin: Users = Depends(require_admin)):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Order ID", "Order Date", "Customer ID", "Delivery Status", "Payment Status", "Payment Method", "Order Total (KSh)"])
    rows = db.query(Orders).order_by(Orders.order_date.desc()).all()
    for order in rows:
        writer.writerow([order.order_id, order.order_date, order.customer_id, order.status, order.payment_status, order.payment_method, order.order_total])
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=pure-style-sales-report.csv"})
