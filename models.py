from sqlalchemy import Column, Integer, String, Numeric, Date, DateTime, ForeignKey, Identity
from sqlalchemy.orm import declarative_base, relationship


# Create base class
Base = declarative_base()


# Clothes table
class Clothes(Base):
    __tablename__ = "clothes"

    clothing_id = Column(Integer, Identity(always=True), primary_key=True)
    name = Column(String(50), nullable=False)
    brand = Column(String(50), nullable=True)
    color = Column(String(30), nullable=True)
    size = Column(String(10), nullable=True)
    quantity = Column(Integer, nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    image_url = Column(String(255), nullable=True)

    # Relationship with order items
    order_items = relationship("OrderItems", back_populates="clothing")

# Customer table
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

    # One customer can have many orders
    orders = relationship("Orders", back_populates="customer")




# Orders table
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

    payment_confirmed_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    # Relationship with customer
    customer = relationship("Customers", back_populates="orders")

    # One order can have many order items
    items = relationship("OrderItems", back_populates="order")

# Order Items table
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

    # Relationship with order
    order = relationship("Orders", back_populates="items")

    # Relationship with clothing
    clothing = relationship("Clothes", back_populates="order_items")


# Users table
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


# Special requests for clothing items not in the inventory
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
