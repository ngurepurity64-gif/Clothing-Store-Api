
from sqlalchemy import (
    Boolean, Column, Integer, String, Numeric, Date, DateTime,
    ForeignKey, Identity, UniqueConstraint,
)
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime, timezone


Base = declarative_base()


# Products
class Clothes(Base):
    __tablename__ = "clothes"

    clothing_id = Column(Integer, Identity(always=True), primary_key=True)
    name = Column(String(100), nullable=False)
    brand = Column(String(100), nullable=True)
    color = Column(String(50), nullable=True)
    size = Column(String(100), nullable=True)
    category = Column(String(100), nullable=True)
    department = Column(String(50), nullable=True)
    description = Column(String(1000), nullable=True)
    quantity = Column(Integer, nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    image_url = Column(String(255), nullable=True)

    order_items = relationship("OrderItems", back_populates="clothing")
    variants = relationship("ClothingVariants", back_populates="clothing")
    inventory_movements = relationship(
        "InventoryMovements",
        back_populates="clothing"
    )


# Product sizes and individual stock
class ClothingVariants(Base):
    __tablename__ = "clothing_variants"

    __table_args__ = (
        UniqueConstraint(
            "clothing_id",
            "size",
            name="uq_clothing_variant_size"
        ),
    )

    variant_id = Column(Integer, Identity(always=True), primary_key=True)

    clothing_id = Column(
        Integer,
        ForeignKey("clothes.clothing_id"),
        nullable=False
    )

    size = Column(String(50), nullable=False)
    quantity = Column(Integer, nullable=False, default=0, server_default="0")
    is_active = Column(
    Boolean,
    nullable=False,
    default=True,
    server_default="true"
)

    clothing = relationship("Clothes", back_populates="variants")
    order_items = relationship("OrderItems", back_populates="variant")
    inventory_movements = relationship(
        "InventoryMovements",
        back_populates="variant"
    )


# Customers
class Customers(Base):
    __tablename__ = "customers"

    customer_id = Column(Integer, Identity(always=True), primary_key=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(20), nullable=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=True
    )

    user = relationship("Users", back_populates="customer")
    orders = relationship("Orders", back_populates="customer")


# Orders
class Orders(Base):
    __tablename__ = "orders"

    order_id = Column(Integer, Identity(always=True), primary_key=True)

    customer_id = Column(
        Integer,
        ForeignKey("customers.customer_id"),
        nullable=False
    )

    order_date = Column(Date, nullable=False)

    status = Column(
        String(20),
        nullable=False,
        default="Pending",
        server_default="Pending"
    )

    payment_method = Column(
        String(30),
        nullable=False,
        default="Cash on Delivery",
        server_default="Cash on Delivery"
    )

    payment_status = Column(
        String(20),
        nullable=False,
        default="Unpaid",
        server_default="Unpaid"
    )
    payment_confirmed_at = Column(DateTime(timezone=True), nullable=True)

    guest_tracking_token_hash = Column(
        String(64),
        nullable=True,
        unique=True
    )

    recipient_name = Column(String(100), nullable=True)
    delivery_phone = Column(String(20), nullable=True)
    delivery_county = Column(String(100), nullable=True)
    delivery_town = Column(String(100), nullable=True)
    delivery_address = Column(String(255), nullable=True)
    delivery_instructions = Column(String(500), nullable=True)

    order_total = Column(
        Numeric(10, 2),
        nullable=False,
        default=0,
        server_default="0"
    )

    promotion_code = Column(String(50), nullable=True)

    discount_amount = Column(
        Numeric(10, 2),
        nullable=False,
        default=0,
        server_default="0.00"
    )

    customer = relationship("Customers", back_populates="orders")
    items = relationship("OrderItems", back_populates="order")
    mpesa_payments = relationship(
    "MpesaPayments",
    back_populates="order"
)

# M-Pesa payment transactions
class MpesaPayments(Base):
    __tablename__ = "mpesa_payments"
    __table_args__ = (
        UniqueConstraint(
            "mpesa_receipt_number",
            name="uq_mpesa_payments_receipt_number",
        ),
    )
    payment_id = Column(
        Integer,
        Identity(always=True),
        primary_key=True
    )

    order_id = Column(
        Integer,
        ForeignKey("orders.order_id"),
        nullable=False
    )

    merchant_request_id = Column(String(100), nullable=True)

    checkout_request_id = Column(
        String(100),
        nullable=True,
        unique=True
    )

    phone_number = Column(String(20), nullable=False)

    amount = Column(Numeric(10, 2), nullable=False)

    status = Column(
        String(20),
        nullable=False,
        default="Initiated",
        server_default="Initiated"
    )

    result_code = Column(String(20), nullable=True)
    result_description = Column(String(500), nullable=True)
    mpesa_receipt_number = Column(String(50), nullable=True)

    transaction_date = Column(DateTime(timezone=True), nullable=True)
    callback_received_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    order = relationship(
        "Orders",
        back_populates="mpesa_payments"
    )
# Order items
class OrderItems(Base):
    __tablename__ = "order_items"

    order_item_id = Column(Integer, Identity(always=True), primary_key=True)

    order_id = Column(
        Integer,
        ForeignKey("orders.order_id"),
        nullable=False
    )

    clothing_id = Column(
        Integer,
        ForeignKey("clothes.clothing_id"),
        nullable=False
    )

    quantity = Column(Integer, nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)

    variant_id = Column(
        Integer,
        ForeignKey("clothing_variants.variant_id"),
        nullable=True
    )

    selected_size = Column(String(50), nullable=True)

    order = relationship("Orders", back_populates="items")
    clothing = relationship("Clothes", back_populates="order_items")
    variant = relationship("ClothingVariants", back_populates="order_items")


# Users
class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, Identity(always=True), primary_key=True)
    email = Column(String(255), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)

    role = Column(
        String(20),
        nullable=False,
        default="customer",
        server_default="customer"
    )

    customer = relationship(
        "Customers",
        back_populates="user",
        uselist=False
    )


# Special item requests
class ItemRequests(Base):
    __tablename__ = "item_requests"

    request_id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    customer_name = Column(String(100), nullable=False)
    customer_phone = Column(String(20), nullable=False)
    item_name = Column(String(100), nullable=False)
    brand = Column(String(100), nullable=True)
    color = Column(String(50), nullable=True)
    size = Column(String(30), nullable=True)
    quantity = Column(Integer, nullable=False)
    description = Column(String(500), nullable=True)

    status = Column(
        String(20),
        nullable=False,
        default="Pending",
        server_default="Pending"
    )


# Customer wishlist
class WishlistItems(Base):
    __tablename__ = "wishlist_items"

    wishlist_item_id = Column(Integer, Identity(always=True), primary_key=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    clothing_id = Column(
        Integer,
        ForeignKey("clothes.clothing_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )


# Product reviews and ratings
class ProductReviews(Base):
    __tablename__ = "product_reviews"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "clothing_id",
            name="uq_product_reviews_user_clothing"
        ),
    )

    review_id = Column(Integer, Identity(always=True), primary_key=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    clothing_id = Column(
        Integer,
        ForeignKey("clothes.clothing_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    rating = Column(Integer, nullable=False)
    title = Column(String(120), nullable=True)
    comment = Column(String(1000), nullable=True)

    is_approved = Column(
        Integer,
        nullable=False,
        default=0,
        server_default="0"
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )


# Promotions
class Promotions(Base):
    __tablename__ = "promotions"

    promotion_id = Column(Integer, Identity(always=True), primary_key=True)
    code = Column(String(40), nullable=False, unique=True, index=True)
    description = Column(String(255), nullable=True)
    discount_percent = Column(Integer, nullable=False)

    is_active = Column(
        Integer,
        nullable=False,
        default=1,
        server_default="1"
    )

    starts_at = Column(DateTime(timezone=True), nullable=True)
    ends_at = Column(DateTime(timezone=True), nullable=True)


# Newsletter subscribers
class NewsletterSubscribers(Base):
    __tablename__ = "newsletter_subscribers"

    subscriber_id = Column(Integer, Identity(always=True), primary_key=True)
    email = Column(String(255), nullable=False, unique=True, index=True)

    is_active = Column(
        Integer,
        nullable=False,
        default=1,
        server_default="1"
    )

    subscribed_at = Column(
        DateTime(timezone=True),
        nullable=False
    )


# Inventory movement history
class InventoryMovements(Base):
    __tablename__ = "inventory_movements"

    movement_id = Column(Integer, Identity(always=True), primary_key=True)

    clothing_id = Column(
        Integer,
        ForeignKey("clothes.clothing_id"),
        nullable=False
    )

    order_id = Column(
        Integer,
        ForeignKey("orders.order_id"),
        nullable=True
    )

    actor_user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True
    )

    variant_id = Column(
        Integer,
        ForeignKey("clothing_variants.variant_id"),
        nullable=True
    )

    size = Column(String(50), nullable=True)

    quantity_before = Column(Integer, nullable=False)
    quantity_change = Column(Integer, nullable=False)
    quantity_after = Column(Integer, nullable=False)

    reason = Column(String(30), nullable=False)
    notes = Column(String(500), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    clothing = relationship("Clothes", back_populates="inventory_movements")
    variant = relationship(
        "ClothingVariants",
        back_populates="inventory_movements"
    )
