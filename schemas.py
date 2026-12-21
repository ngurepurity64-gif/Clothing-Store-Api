
from datetime import date
from decimal import Decimal
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, AliasPath, Field


# =========================
# CLOTHES
# =========================
class ClothesCreate(BaseModel):
    name: str
    brand: str | None = None
    color: str | None = None
    size: str | None = None
    category: str | None = None
    description: str | None = None
    quantity: int = Field(ge=0)
    price: Decimal
    image_url: str | None = None


class ClothesResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    clothing_id: int
    name: str
    brand: str | None = None
    color: str | None = None
    size: str | None = None
    category: str | None = None
    description: str | None = None
    quantity: int
    price: Decimal
    image_url: str | None = None

# =========================
# CUSTOMERS
# =========================

class CustomerCreate(BaseModel):
    name: str
    phone: str


class CustomerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    customer_id: int
    name: str
    phone: str
    email: str | None = Field(
        default=None,
        validation_alias=AliasPath("user", "email")
    )
# =========================
# ORDERS
# =========================

class OrderCreate(BaseModel):
    order_date: date


class OrderItemCreate(BaseModel):
    clothing_id: int
    quantity: int = Field(gt=0)

# =========================
# CART CHECKOUT
# =========================

class CheckoutItemCreate(BaseModel):
    clothing_id: int
    quantity: int = Field(gt=0)


class CheckoutCreate(BaseModel):
    recipient_name: str = Field(min_length=2, max_length=100)
    delivery_phone: str = Field(min_length=7, max_length=20)
    delivery_county: str = Field(min_length=2, max_length=100)
    delivery_town: str = Field(min_length=2, max_length=100)
    delivery_address: str = Field(min_length=3, max_length=255)
    delivery_instructions: str | None = Field(default=None, max_length=500)
    promotion_code: str | None = Field(
    default=None,
    min_length=2,
    max_length=50
)
    items: list[CheckoutItemCreate] = Field(min_length=1)


class OrderItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    order_item_id: int
    clothing_id: int
    quantity: int
    unit_price: Decimal

class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    order_id: int
    customer_id: int
    order_date: date
    status: str
    payment_method: str
    payment_status: str
    payment_confirmed_at: datetime | None = None
    promotion_code: str | None = None
    discount_amount: Decimal = Decimal("0.00")
    # Delivery information
    recipient_name: str | None = None
    delivery_phone: str | None = None
    delivery_county: str | None = None
    delivery_town: str | None = None
    delivery_address: str | None = None
    delivery_instructions: str | None = None

    # Order total
    order_total: Decimal

    items: list[OrderItemResponse]

# =========================
# USERS
# =========================

class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=7, max_length=20)
    email: EmailStr
    password: str = Field(min_length=8)

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    role: str

# Schema for creating a special clothing request
class ItemRequestCreate(BaseModel):
    customer_name: str = Field(min_length=2, max_length=100)
    customer_phone: str = Field(min_length=7, max_length=20)
    item_name: str = Field(min_length=2, max_length=100)
    brand: str | None = None
    color: str | None = None
    size: str | None = None
    quantity: int = Field(gt=0)
    description: str | None = None


# Schema for returning a special clothing request
class ItemRequestResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    request_id: int
    customer_name: str
    customer_phone: str
    item_name: str
    brand: str | None
    color: str | None
    size: str | None
    quantity: int
    description: str | None
    status: str

# =========================
# PRODUCT REVIEWS
# =========================

class ReviewCreate(BaseModel):
    clothing_id: int = Field(gt=0)
    rating: int = Field(ge=1, le=5)
    title: str | None = Field(default=None, max_length=120)
    comment: str | None = Field(default=None, max_length=1000)


# =========================
# PROMOTIONS
# =========================

class PromotionCreate(BaseModel):
    code: str = Field(min_length=2, max_length=40)
    description: str | None = Field(default=None, max_length=255)
    discount_percent: int = Field(ge=1, le=80)
    is_active: int = Field(default=1, ge=0, le=1)
    starts_at: datetime | None = None
    ends_at: datetime | None = None


# =========================
# NEWSLETTER
# =========================

class NewsletterCreate(BaseModel):
    email: EmailStr


# =========================
# ORDER STATUS MANAGEMENT
# =========================

class OrderStatusUpdate(BaseModel):
    status: str = Field(
        pattern=r"^(Pending|Processing|Dispatched|Delivered|Cancelled)$"
    )
