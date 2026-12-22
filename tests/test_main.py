
import os

os.environ["TESTING"] = "1"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from database import get_db
from models import (
    Base,
    Users,
    Clothes,
    InventoryMovements,
    Orders,
    MpesaPayments,
)


# Use a separate in-memory database for tests.
test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine,
)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client():
    Base.metadata.create_all(bind=test_engine)
    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


def register_test_customer(
    client,
    email="test@example.com",
    password="TestPassword123!",
    name="Test Customer",
    phone="0712345678",
):
    return client.post(
        "/register",
        json={
            "name": name,
            "phone": phone,
            "email": email,
            "password": password,
        },
    )


def get_customer_auth_headers(
    client,
    email="test@example.com",
    password="TestPassword123!",
):
    login_response = client.post(
        "/login",
        data={
            "username": email,
            "password": password,
        },
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def get_admin_auth_headers(client):
    # Register a test user. Registration automatically creates a profile.
    register_response = register_test_customer(client)

    assert register_response.status_code == 201

    # Promote the test user to administrator.
    db = TestingSessionLocal()

    try:
        test_user = db.query(Users).filter(
            Users.email == "test@example.com"
        ).first()

        test_user.role = "admin"
        db.commit()

    finally:
        db.close()

    return get_customer_auth_headers(client)


def test_health_returns_200(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_registration_creates_customer_profile(client):
    # Register a new customer.
    register_response = register_test_customer(
        client,
        email="newcustomer@example.com",
        name="New Customer",
        phone="0712345678",
    )

    assert register_response.status_code == 201
    assert register_response.json()["email"] == "newcustomer@example.com"
    assert register_response.json()["role"] == "customer"

    # Log in.
    headers = get_customer_auth_headers(
        client,
        email="newcustomer@example.com",
    )

    # Retrieve the automatically created customer profile.
    profile_response = client.get(
        "/customers/me",
        headers=headers,
    )

    assert profile_response.status_code == 200
    assert profile_response.json()["name"] == "New Customer"
    assert profile_response.json()["phone"] == "0712345678"
    assert profile_response.json()["email"] == "newcustomer@example.com"


def test_post_clothes_creates_item(client):
    headers = get_admin_auth_headers(client)

    response = client.post(
        "/clothes",
        headers=headers,
        json={
            "name": "Test Shirt",
            "brand": "Test Brand",
            "color": "Blue",
            "size": "M",
            "quantity": 5,
            "price": "19.99",
        },
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Test Shirt"
    assert response.json()["quantity"] == 0
    assert "clothing_id" in response.json()


def test_get_clothes_bad_id_returns_404(client):
    response = client.get("/clothes/999999")

    assert response.status_code == 404


def test_negative_quantity_returns_422(client):
    headers = get_admin_auth_headers(client)

    response = client.post(
        "/clothes",
        headers=headers,
        json={
            "name": "Invalid Shirt",
            "brand": "Test Brand",
            "color": "Red",
            "size": "M",
            "quantity": -1,
            "price": "19.99",
        },
    )

    assert response.status_code == 422


def test_unauthenticated_post_returns_401(client):
    response = client.post(
        "/clothes",
        json={
            "name": "Unauthorized Shirt",
            "brand": "Test Brand",
            "color": "Black",
            "size": "L",
            "quantity": 2,
            "price": "19.99",
        },
    )

    assert response.status_code == 401


def test_customer_cannot_add_clothes(client):
    register_response = register_test_customer(
        client,
        email="customer@example.com",
        password="CustomerPass123!",
        name="Regular Customer",
        phone="0711111111",
    )

    assert register_response.status_code == 201

    headers = get_customer_auth_headers(
        client,
        email="customer@example.com",
        password="CustomerPass123!",
    )

    response = client.post(
        "/clothes",
        headers=headers,
        json={
            "name": "Customer Shirt",
            "brand": "Test Brand",
            "color": "Black",
            "size": "M",
            "quantity": 5,
            "price": "19.99",
        },
    )

    assert response.status_code == 403


def test_customer_cannot_read_another_customers_order(client):
    # Register two customers. Both profiles are created automatically.
    register1 = register_test_customer(
        client,
        email="customer1@example.com",
        name="Customer One",
        phone="0711111111",
    )

    register2 = register_test_customer(
        client,
        email="customer2@example.com",
        name="Customer Two",
        phone="0722222222",
    )

    assert register1.status_code == 201
    assert register2.status_code == 201

    # Log in as both customers.
    headers1 = get_customer_auth_headers(
        client,
        email="customer1@example.com",
    )

    headers2 = get_customer_auth_headers(
        client,
        email="customer2@example.com",
    )

    # Second customer creates an order using their automatic profile.
    order_response = client.post(
        "/orders",
        headers=headers2,
        json={"order_date": "2026-11-30"},
    )

    assert order_response.status_code == 201

    order_id = order_response.json()["order_id"]

    # First customer tries to read the second customer's order.
    response = client.get(
        f"/orders/{order_id}",
        headers=headers1,
    )

    assert response.status_code == 403


def test_admin_can_change_item_request_status(client):
    # Create an item request.
    request_response = client.post(
        "/item-requests",
        json={
            "customer_name": "Test Customer",
            "customer_phone": "0712345678",
            "item_name": "Custom Jacket",
            "brand": "PURE STYLE",
            "color": "Black",
            "size": "M",
            "quantity": 1,
            "description": "Test request",
        },
    )

    assert request_response.status_code == 201

    request_id = request_response.json()["request_id"]

    headers = get_admin_auth_headers(client)

    # Administrator accepts the request.
    response = client.patch(
        f"/item-requests/{request_id}",
        headers=headers,
        json={"status": "Accepted"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "Accepted"


def test_user_cannot_register_as_admin(client):
    response = client.post(
        "/register",
        json={
            "name": "Fake Admin",
            "phone": "0712345678",
            "email": "fakeadmin@example.com",
            "password": "AdminPass123!",
            "role": "admin",
        },
    )

    assert response.status_code == 201
    assert response.json()["role"] == "customer"


def test_customer_cannot_change_item_request_status(client):
    # Create an item request.
    request_response = client.post(
        "/item-requests",
        json={
            "customer_name": "Test Customer",
            "customer_phone": "0712345678",
            "item_name": "Custom Denim Jacket",
            "brand": "PURE STYLE",
            "color": "Black",
            "size": "Large",
            "quantity": 1,
        },
    )

    assert request_response.status_code == 201

    request_id = request_response.json()["request_id"]

    # Register a normal customer.
    register_response = register_test_customer(
        client,
        email="statuscustomer@example.com",
        password="CustomerPass123!",
        name="Status Customer",
        phone="0722222222",
    )

    assert register_response.status_code == 201

    headers = get_customer_auth_headers(
        client,
        email="statuscustomer@example.com",
        password="CustomerPass123!",
    )

    # Customer attempts to change the request status.
    response = client.patch(
        f"/item-requests/{request_id}",
        headers=headers,
        json={"status": "Rejected"},
    )

    assert response.status_code == 403


def test_admin_can_mark_order_as_paid(client):
    # Register a customer. Their profile is created automatically.
    register_response = register_test_customer(
        client,
        email="paymentcustomer@example.com",
        password="CustomerPass123!",
        name="Payment Customer",
        phone="0712345678",
    )

    assert register_response.status_code == 201

    # Log in as the customer.
    customer_headers = get_customer_auth_headers(
        client,
        email="paymentcustomer@example.com",
        password="CustomerPass123!",
    )

    # Create an order using the automatic customer profile.
    order_response = client.post(
        "/orders",
        headers=customer_headers,
        json={"order_date": "2026-12-08"},
    )

    assert order_response.status_code == 201

    order_id = order_response.json()["order_id"]

    # Log in as administrator.
    admin_headers = get_admin_auth_headers(client)

    # Mark the order as paid.
    response = client.patch(
        f"/orders/{order_id}/payment",
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["payment_status"] == "Paid"
    assert response.json()["payment_method"] == "Cash on Delivery"
    assert response.json()["payment_confirmed_at"] is not None


def test_customer_cannot_mark_order_as_paid(client):
    # Register a customer. Their profile is created automatically.
    register_response = register_test_customer(
        client,
        email="unauthorizedpayment@example.com",
        password="CustomerPass123!",
        name="Unauthorized Customer",
        phone="0722222222",
    )

    assert register_response.status_code == 201

    customer_headers = get_customer_auth_headers(
        client,
        email="unauthorizedpayment@example.com",
        password="CustomerPass123!",
    )

    # Create an order.
    order_response = client.post(
        "/orders",
        headers=customer_headers,
        json={"order_date": "2026-12-08"},
    )

    assert order_response.status_code == 201

    order_id = order_response.json()["order_id"]

    # Customer attempts to mark their own order as paid.
    response = client.patch(
        f"/orders/{order_id}/payment",
        headers=customer_headers,
    )

    assert response.status_code == 403

    # Confirm that the payment remains unpaid.
    order_check = client.get(
        f"/orders/{order_id}",
        headers=customer_headers,
    )

    assert order_check.status_code == 200
    assert order_check.json()["payment_status"] == "Unpaid"
    assert order_check.json()["payment_confirmed_at"] is None
def test_admin_can_restock_product_and_record_movement(client):
    headers = get_admin_auth_headers(client)

    # Create a product. New products must start with zero stock.
    product_response = client.post(
        "/clothes",
        headers=headers,
        json={
            "name": "Inventory Test Shirt",
            "brand": "PURE STYLE",
            "color": "Black",
            "size": "M",
            "quantity": 20,
            "price": "1500.00",
        },
    )

    assert product_response.status_code == 201

    clothing_id = product_response.json()["clothing_id"]
    assert product_response.json()["quantity"] == 0

    # Restock the product.
   # Restock the product.
    response = client.post(
    f"/clothes/{clothing_id}/inventory",
    headers=headers,
    json={
        "quantity_change": 10,
        "reason": "restock",
        "notes": "Initial stock",
    },
    )

    assert response.status_code == 200

    # Verify the actual product stock and movement record.
    db = TestingSessionLocal()

    try:
        product = db.query(Clothes).filter(
            Clothes.clothing_id == clothing_id
        ).first()

        movement = db.query(InventoryMovements).filter(
            InventoryMovements.clothing_id == clothing_id
        ).first()

        assert product.quantity == 10
        assert movement is not None
        assert movement.quantity_before == 0
        assert movement.quantity_change == 10
        assert movement.quantity_after == 10
        assert movement.reason == "restock"
        assert movement.notes == "Initial stock"

    finally:
        db.close()
        
def test_admin_can_create_size_and_restock_variant(client):
    headers = get_admin_auth_headers(client)

    product_response = client.post(
        "/clothes",
        headers=headers,
        json={
            "name": "Size Variant Test Shirt",
            "brand": "PURE STYLE",
            "color": "Black",
            "size": None,
            "quantity": 0,
            "price": "1500.00",
        },
    )

    assert product_response.status_code == 201
    clothing_id = product_response.json()["clothing_id"]

    variant_response = client.post(
        f"/clothes/{clothing_id}/variants",
        headers=headers,
        json={"size": "S"},
    )

    assert variant_response.status_code == 201
    assert variant_response.json()["size"] == "S"
    assert variant_response.json()["quantity"] == 0

    variant_id = variant_response.json()["variant_id"]

    stock_response = client.post(
        f"/clothes/{clothing_id}/variants/{variant_id}/inventory",
        headers=headers,
        json={
            "quantity_change": 5,
            "reason": "restock",
            "notes": "Test size restock",
        },
    )

    assert stock_response.status_code == 200
    assert stock_response.json()["quantity_after"] == 5
    assert stock_response.json()["size"] == "S"
    
def test_checkout_keeps_different_sizes_as_separate_order_items(client):
    # Create an administrator.
    admin_headers = get_admin_auth_headers(client)

    # Create a product without a fixed size or product-level stock.
    product_response = client.post(
        "/clothes",
        headers=admin_headers,
        json={
            "name": "Checkout Size Test Shirt",
            "brand": "PURE STYLE",
            "color": "Black",
            "size": None,
            "quantity": 0,
            "price": "1500.00",
        },
    )

    assert product_response.status_code == 201
    clothing_id = product_response.json()["clothing_id"]

    # Create S and M variants.
    variants = {}

    for size, stock in [("S", 5), ("M", 3)]:
        variant_response = client.post(
            f"/clothes/{clothing_id}/variants",
            headers=admin_headers,
            json={"size": size},
        )

        assert variant_response.status_code == 201
        variant_id = variant_response.json()["variant_id"]
        variants[size] = variant_id

        # Restock each size separately.
        stock_response = client.post(
            f"/clothes/{clothing_id}/variants/{variant_id}/inventory",
            headers=admin_headers,
            json={
                "quantity_change": stock,
                "reason": "restock",
                "notes": f"Initial stock for size {size}",
            },
        )

        assert stock_response.status_code == 200

    # Register and log in as a customer.
    register_response = register_test_customer(
        client,
        email="sizecheckout@example.com",
        password="CustomerPass123!",
        name="Size Checkout Customer",
        phone="0712345678",
    )

    assert register_response.status_code == 201

    customer_headers = get_customer_auth_headers(
        client,
        email="sizecheckout@example.com",
        password="CustomerPass123!",
    )

    # Order the same product in two different sizes.
    checkout_response = client.post(
        "/orders/checkout",
        headers=customer_headers,
        json={
            "recipient_name": "Size Checkout Customer",
            "delivery_phone": "0712345678",
            "delivery_county": "Kiambu",
            "delivery_town": "Thika",
            "delivery_address": "Test Delivery Address",
            "items": [
                {
                    "clothing_id": clothing_id,
                    "variant_id": variants["S"],
                    "selected_size": "S",
                    "quantity": 2,
                },
                {
                    "clothing_id": clothing_id,
                    "variant_id": variants["M"],
                    "selected_size": "M",
                    "quantity": 1,
                },
            ],
        },
    )

    assert checkout_response.status_code == 201

    order = checkout_response.json()
    assert len(order["items"]) == 2

    ordered_sizes = {
        item["selected_size"]: item
        for item in order["items"]
    }

    assert ordered_sizes["S"]["quantity"] == 2
    assert ordered_sizes["M"]["quantity"] == 1
    assert ordered_sizes["S"]["variant_id"] == variants["S"]
    assert ordered_sizes["M"]["variant_id"] == variants["M"]

    # Verify that each size has its own remaining stock.
    product_check = client.get(f"/clothes/{clothing_id}")

    assert product_check.status_code == 200

    remaining_stock = {
        variant["size"]: variant["quantity"]
        for variant in product_check.json()["variants"]
    }

    assert remaining_stock["S"] == 3
    assert remaining_stock["M"] == 2
    
def create_checkout_test_product(client):
    admin_headers = get_admin_auth_headers(client)

    product_response = client.post(
        "/clothes",
        headers=admin_headers,
        json={
            "name": "Guest Checkout Test Shirt",
            "brand": "PURE STYLE",
            "color": "Black",
            "size": "M",
            "quantity": 0,
            "price": "1500.00",
        },
    )

    assert product_response.status_code == 201

    clothing_id = product_response.json()["clothing_id"]

    stock_response = client.post(
        f"/clothes/{clothing_id}/inventory",
        headers=admin_headers,
        json={
            "quantity_change": 10,
            "reason": "restock",
            "notes": "Checkout test stock",
        },
    )

    assert stock_response.status_code == 200

    return clothing_id


def test_guest_can_checkout_with_cash_on_delivery(client):
    clothing_id = create_checkout_test_product(client)

    response = client.post(
        "/orders/checkout",
        json={
            "recipient_name": "Guest Customer",
            "delivery_phone": "0712345678",
            "delivery_county": "Kiambu",
            "delivery_town": "Thika",
            "delivery_address": "Test Delivery Address",
            "payment_method": "Cash on Delivery",
            "items": [
                {
                    "clothing_id": clothing_id,
                    "quantity": 2,
                }
            ],
        },
    )

    assert response.status_code == 201

    order = response.json()

    assert order["order_id"] is not None
    assert order["payment_method"] == "Cash on Delivery"
    assert order["payment_status"] == "Unpaid"
    assert order["recipient_name"] == "Guest Customer"

    # A guest receives a private tracking token.
    assert order["guest_tracking_token"]
    assert len(order["guest_tracking_token"]) >= 20

    # Verify stock was reserved.
    product_response = client.get(f"/clothes/{clothing_id}")

    assert product_response.status_code == 200
    assert product_response.json()["quantity"] == 8


def test_guest_order_tracking_validates_tracking_token(client):
    clothing_id = create_checkout_test_product(client)

    checkout_response = client.post(
        "/orders/checkout",
        json={
            "recipient_name": "Tracking Customer",
            "delivery_phone": "0712345678",
            "delivery_county": "Kiambu",
            "delivery_town": "Thika",
            "delivery_address": "Tracking Test Address",
            "items": [
                {
                    "clothing_id": clothing_id,
                    "quantity": 1,
                }
            ],
        },
    )

    assert checkout_response.status_code == 201

    order = checkout_response.json()

    tracking_payload = {
        "order_id": order["order_id"],
        "tracking_token": order["guest_tracking_token"],
    }

    # Correct token retrieves the guest order.
    valid_response = client.post(
        "/orders/track-guest",
        json=tracking_payload,
    )

    assert valid_response.status_code == 200
    assert valid_response.json()["order_id"] == order["order_id"]

    # Incorrect token must not retrieve the order.
    invalid_response = client.post(
        "/orders/track-guest",
        json={
            "order_id": order["order_id"],
            "tracking_token": "invalid-tracking-token-123456",
        },
    )

    assert invalid_response.status_code == 404


def test_guest_mpesa_checkout_and_successful_callback(client, monkeypatch):
    clothing_id = create_checkout_test_product(client)

    # Simulate a successful Safaricom STK Push initiation.
    # This does not contact Safaricom or send a real prompt.
    def fake_initiate_stk_push(phone_number, amount, order_id):
        assert phone_number == "254712345678"
        assert amount == 1500

        return {
            "MerchantRequestID": "TEST-MERCHANT-123",
            "CheckoutRequestID": "TEST-CHECKOUT-123",
            "ResponseCode": "0",
            "ResponseDescription": "Success",
            "CustomerMessage": "Success. Request accepted.",
        }

    monkeypatch.setattr(
        "routers.orders.initiate_stk_push",
        fake_initiate_stk_push,
    )

    checkout_response = client.post(
        "/orders/checkout",
        json={
            "recipient_name": "M-Pesa Test Customer",
            "delivery_phone": "0712345678",
            "delivery_county": "Kiambu",
            "delivery_town": "Thika",
            "delivery_address": "M-Pesa Test Address",
            "payment_method": "M-Pesa",
            "mpesa_phone": "0712345678",
            "items": [
                {
                    "clothing_id": clothing_id,
                    "quantity": 1,
                }
            ],
        },
    )

    assert checkout_response.status_code == 201

    order = checkout_response.json()

    assert order["payment_method"] == "M-Pesa"
    assert order["payment_status"] == "Unpaid"

    # STK acceptance does not mean payment has been completed.
    assert order["mpesa_checkout_request_id"] == "TEST-CHECKOUT-123"

    db = TestingSessionLocal()

    try:
        payment = db.query(MpesaPayments).filter(
            MpesaPayments.order_id == order["order_id"]
        ).first()

        assert payment is not None
        assert payment.checkout_request_id == "TEST-CHECKOUT-123"

    finally:
        db.close()

    def fake_query_stk_push(checkout_request_id):
        assert checkout_request_id == "TEST-CHECKOUT-123"

        return {
            "ResponseCode": "0",
            "ResultCode": "0",
            "ResultDesc": "The service request is processed successfully.",
        }

    monkeypatch.setattr(
        "routers.orders.query_stk_push",
        fake_query_stk_push,
    )
    # Simulate the successful Safaricom callback.
    callback_response = client.post(
        "/mpesa/callback",
        json={
            "Body": {
                "stkCallback": {
                    "MerchantRequestID": "TEST-MERCHANT-123",
                    "CheckoutRequestID": "TEST-CHECKOUT-123",
                    "ResultCode": 0,
                    "ResultDesc": "The service request is processed successfully.",
                    "CallbackMetadata": {
                        "Item": [
                            {"Name": "Amount", "Value": 1500},
                            {
                                "Name": "MpesaReceiptNumber",
                                "Value": "TEST123456",
                            },
                            {
                                "Name": "TransactionDate",
                                "Value": 20261222150000,
                            },
                            {
                                "Name": "PhoneNumber",
                                "Value": 254712345678,
                            },
                        ]
                    },
                }
            }
        },
    )

    assert callback_response.status_code == 200

    db = TestingSessionLocal()

    try:
        saved_order = db.query(Orders).filter(
            Orders.order_id == order["order_id"]
        ).first()

        saved_payment = db.query(MpesaPayments).filter(
            MpesaPayments.order_id == order["order_id"]
        ).first()

        assert saved_order.payment_status == "Paid"
        assert saved_order.payment_confirmed_at is not None
        assert saved_payment.status == "Paid"
        assert saved_payment.mpesa_receipt_number == "TEST123456"

    finally:
        db.close()
