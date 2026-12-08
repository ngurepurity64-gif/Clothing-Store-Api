import os

os.environ["TESTING"] = "1"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from database import get_db
from models import Base, Users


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


def get_admin_auth_headers(client):
    # Register a test user.
    register_response = client.post(
        "/register",
        json={
            "email": "test@example.com",
            "password": "TestPassword123!",
        },
    )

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

    # Log in to receive an access token.
    login_response = client.post(
        "/login",
        data={
            "username": "test@example.com",
            "password": "TestPassword123!",
        },
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def test_health_returns_200(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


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
    assert response.json()["quantity"] == 5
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
    register_response = client.post(
        "/register",
        json={
            "email": "customer@example.com",
            "password": "CustomerPass123!",
        },
    )

    assert register_response.status_code == 201

    login_response = client.post(
        "/login",
        data={
            "username": "customer@example.com",
            "password": "CustomerPass123!",
        },
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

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
    # Register two customers
    client.post(
        "/register",
        json={
            "email": "customer1@example.com",
            "password": "CustomerPass123!",
        },
    )

    client.post(
        "/register",
        json={
            "email": "customer2@example.com",
            "password": "CustomerPass123!",
        },
    )

    # Log in as the first customer
    login1 = client.post(
        "/login",
        data={
            "username": "customer1@example.com",
            "password": "CustomerPass123!",
        },
    )
    headers1 = {
        "Authorization": f"Bearer {login1.json()['access_token']}"
    }

    # Log in as the second customer
    login2 = client.post(
        "/login",
        data={
            "username": "customer2@example.com",
            "password": "CustomerPass123!",
        },
    )
    headers2 = {
        "Authorization": f"Bearer {login2.json()['access_token']}"
    }

    # Create a customer profile for each user
    profile1 = client.post(
        "/customers",
        headers=headers1,
        json={"name": "Customer One", "phone": "0711111111"},
    )
    assert profile1.status_code == 201

    profile2 = client.post(
        "/customers",
        headers=headers2,
        json={"name": "Customer Two", "phone": "0722222222"},
    )
    assert profile2.status_code == 201

    # Second customer creates an order
    order_response = client.post(
        "/orders",
        headers=headers2,
        json={"order_date": "2026-11-30"},
    )
    assert order_response.status_code == 201

    order_id = order_response.json()["order_id"]

    # First customer tries to read the second customer's order
    response = client.get(
        f"/orders/{order_id}",
        headers=headers1,
    )

    assert response.status_code == 403

def test_admin_can_change_item_request_status(client):
    # Create an item request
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

    # Get administrator login details
    headers = get_admin_auth_headers(client)

    # Administrator accepts the request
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
            "email": "fakeadmin@example.com",
            "password": "AdminPass123!",
            "role": "admin",
        },
    )

    assert response.status_code == 201
    assert response.json()["role"] == "customer"


def test_customer_cannot_change_item_request_status(client):
    # Create an item request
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

    # Register a normal customer
    client.post(
        "/register",
        json={
            "email": "statuscustomer@example.com",
            "password": "CustomerPass123!",
        },
    )

    # Log in as the customer
    login = client.post(
        "/login",
        data={
            "username": "statuscustomer@example.com",
            "password": "CustomerPass123!",
        },
    )

    headers = {
        "Authorization": f"Bearer {login.json()['access_token']}"
    }

    # Customer attempts to change the request status
    response = client.patch(
        f"/item-requests/{request_id}",
        headers=headers,
        json={"status": "Rejected"},
    )

    assert response.status_code == 403

def test_admin_can_mark_order_as_paid(client):
    # Register a customer
    register_response = client.post(
        "/register",
        json={
            "email": "paymentcustomer@example.com",
            "password": "CustomerPass123!",
        },
    )
    assert register_response.status_code == 201

    # Log in as the customer
    login_response = client.post(
        "/login",
        data={
            "username": "paymentcustomer@example.com",
            "password": "CustomerPass123!",
        },
    )

    customer_headers = {
        "Authorization": f"Bearer {login_response.json()['access_token']}"
    }

    # Create the customer's profile
    profile_response = client.post(
        "/customers",
        headers=customer_headers,
        json={
            "name": "Payment Customer",
            "phone": "0712345678",
        },
    )
    assert profile_response.status_code == 201

    # Create an order
    order_response = client.post(
        "/orders",
        headers=customer_headers,
        json={"order_date": "2026-12-08"},
    )
    assert order_response.status_code == 201

    order_id = order_response.json()["order_id"]

    # Log in as administrator
    admin_headers = get_admin_auth_headers(client)

    # Mark the order as paid
    response = client.patch(
        f"/orders/{order_id}/payment",
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["payment_status"] == "Paid"
    assert response.json()["payment_method"] == "Cash on Delivery"

def test_customer_cannot_mark_order_as_paid(client):
    # Register a customer
    register_response = client.post(
        "/register",
        json={
            "email": "unauthorizedpayment@example.com",
            "password": "CustomerPass123!",
        },
    )
    assert register_response.status_code == 201

    # Log in as the customer
    login_response = client.post(
        "/login",
        data={
            "username": "unauthorizedpayment@example.com",
            "password": "CustomerPass123!",
        },
    )

    customer_headers = {
        "Authorization": f"Bearer {login_response.json()['access_token']}"
    }

    # Create the customer's profile
    profile_response = client.post(
        "/customers",
        headers=customer_headers,
        json={
            "name": "Unauthorized Customer",
            "phone": "0722222222",
        },
    )
    assert profile_response.status_code == 201

    # Create an order
    order_response = client.post(
        "/orders",
        headers=customer_headers,
        json={"order_date": "2026-12-08"},
    )
    assert order_response.status_code == 201

    order_id = order_response.json()["order_id"]

    # Customer attempts to mark their own order as paid
    response = client.patch(
        f"/orders/{order_id}/payment",
        headers=customer_headers,
    )

    assert response.status_code == 403

    # Confirm that the payment remains unpaid
    order_check = client.get(
        f"/orders/{order_id}",
        headers=customer_headers,
    )

    assert order_check.status_code == 200
    assert order_check.json()["payment_status"] == "Unpaid"