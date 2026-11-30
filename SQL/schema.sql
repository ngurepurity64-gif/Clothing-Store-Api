
-- ==========================================
-- PURE STYLE - DATABASE SCHEMA
-- ==========================================

-- 1. USERS
CREATE TABLE users (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'customer'
);

-- 2. CLOTHES
CREATE TABLE clothes (
    clothing_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    brand VARCHAR(50),
    color VARCHAR(30),
    size VARCHAR(10),
    quantity INT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    image_url VARCHAR(255)
);

-- 3. CUSTOMERS
CREATE TABLE customers (
    customer_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    user_id INT UNIQUE,
    FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE CASCADE
);

-- 4. ORDERS
CREATE TABLE orders (
    order_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id INT NOT NULL,
    order_date DATE NOT NULL,

    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id)
);

-- 5. ORDER ITEMS
CREATE TABLE order_items (
    order_item_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id INT NOT NULL,
    clothing_id INT NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,

    FOREIGN KEY (order_id)
        REFERENCES orders(order_id),

    FOREIGN KEY (clothing_id)
        REFERENCES clothes(clothing_id)
);

-- 6. ITEM REQUESTS
CREATE TABLE item_requests (
    request_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    customer_phone VARCHAR(20) NOT NULL,
    item_name VARCHAR(100) NOT NULL,
    brand VARCHAR(100),
    color VARCHAR(50),
    size VARCHAR(30),
    quantity INT NOT NULL,
    description VARCHAR(500),
    status VARCHAR(20) NOT NULL DEFAULT 'Pending'
);

-- ==========================================
-- TABLE RELATIONSHIPS
-- ==========================================
-- One user can have one customer profile.
-- One customer can have many orders.
-- One order can have many order items.
-- One clothing item can appear in many order items.
-- Item requests store customer requests for clothing.
