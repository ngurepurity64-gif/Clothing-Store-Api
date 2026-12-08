# PURE STYLE – Clothing Store API

A full-stack clothing store application built with **Python, FastAPI, PostgreSQL, HTML, CSS, JavaScript, and React**. The project demonstrates database design, REST API development, authentication, role-based authorization, inventory management, order processing, automated testing, and deployment.

---

## 1. Live Project Links

| Resource                      | Link                                                    |
| ----------------------------- | ------------------------------------------------------- |
| Live Website                  | https://clothing-store-api-zpf1.netlify.app/            |
| Backend API                   | https://pure-style-api-core.onrender.com                |
| Interactive API Documentation | https://pure-style-api-core.onrender.com/docs           |
| GitHub Repository             | https://github.com/ngurepurity64-gif/Clothing-Store-API |

---

## 2. Project Overview

PURE STYLE is a full-stack clothing store application developed to manage clothing inventory and provide customers with an online shopping experience.

The application allows customers to create accounts, authenticate themselves, browse available clothing, place orders, submit special clothing requests, and view their account information.

Administrators have access to management features that allow them to add clothing items, view customer information, manage orders, update special item requests, and manage order payment statuses.

The project was developed using a client-server architecture consisting of three main layers:

1. **Frontend:** Provides the user interface through which customers and administrators interact with the application.
2. **Backend:** Handles API requests, business logic, authentication, authorization, validation, and database operations.
3. **Database:** Stores application information, including users, clothing inventory, customers, orders, order items, and special item requests.

The application has two frontend implementations:

- An original frontend developed using HTML, CSS, and JavaScript.
- A separate React frontend developed using React and Vite.

Both frontend implementations communicate with the FastAPI backend rather than connecting directly to the database.

### Application Architecture

```text
                 CUSTOMERS / ADMINISTRATORS
                            |
                            |
                 FRONTEND APPLICATIONS
                    /             \
                   /               \
          HTML/CSS/JavaScript     React + Vite
                   \               /
                    \             /
                     HTTP Requests
                            |
                            |
                     FASTAPI BACKEND
                            |
                -------------------------
                |           |           |
           Authentication  Business   Validation
                           Logic
                |           |           |
                -------------------------
                            |
                       SQLAlchemy
                            |
                            |
                    POSTGRESQL DATABASE
                         (NEON)
```

This separation allows each layer to perform its own responsibilities independently.

---

## 3. Project Development Journey

The project developed through several stages, beginning with database design and backend development before progressing to frontend integration, security, testing, and deployment.

### 3.1 Initial Planning and Database Development

The initial stage focused on understanding the requirements of a clothing store management system and identifying the information that needed to be stored.

The database was designed around the main entities required by the application.

The work included:

- Identifying the information required for clothing inventory.
- Designing customer and order records.
- Creating relationships between database tables.
- Writing SQL statements to create and manage database structures.
- Inserting and retrieving records.
- Practising SQL queries, including joins and data retrieval.
- Verifying that the database stored and returned the expected information.

The database design provided the foundation for the backend API.

The SQL schema is maintained in:

`SQL/schema.sql`

### 3.2 Backend Development with FastAPI

After establishing the database structure, the backend was developed using Python and FastAPI.

SQLAlchemy was used to define database models and interact with PostgreSQL.

Pydantic schemas were introduced to validate incoming request data and structure API responses.

The backend was organized into separate routers to make the application easier to maintain.

The main backend development tasks included:

- Creating database connections.
- Defining SQLAlchemy models.
- Creating Pydantic request and response schemas.
- Building REST API endpoints.
- Implementing CRUD operations.
- Handling database queries.
- Validating submitted information.
- Handling missing records and invalid requests.
- Separating API functionality into individual routers.

### 3.3 Frontend Development and API Integration

The original frontend was developed using HTML, CSS, and JavaScript.

JavaScript Fetch API was used to communicate with the backend and retrieve clothing inventory.

The frontend was connected to the deployed API so that clothing information could be retrieved dynamically rather than relying entirely on hardcoded product records.

Frontend development included:

- Creating the website structure using HTML.
- Styling the application using CSS.
- Adding interactivity using JavaScript.
- Retrieving inventory through API requests.
- Displaying clothing records dynamically.
- Creating forms for submitting information.
- Handling API responses and errors.

### 3.4 Authentication and Role-Based Security

Authentication was introduced to protect application features and distinguish between customers and administrators.

The application uses JSON Web Tokens (JWT) to authenticate users.

Passwords are hashed using Bcrypt rather than stored as plain text.

Authorization checks ensure that users can only perform operations permitted by their roles.

Security development included:

- User registration.
- User login.
- Password hashing.
- JWT access token generation and validation.
- Retrieving the currently authenticated user.
- Customer profile access.
- Customer and administrator role checks.
- Restricting sensitive operations to authorized users.
- Preventing customers from accessing other customers' protected information.

### 3.5 Customer, Order, and Special Request Management

The application was expanded beyond basic clothing inventory management.

Customer profiles were connected to registered user accounts.

Order management was introduced to allow authenticated customers to place orders containing clothing items.

Special item requests were also introduced to allow customers to request clothing that may not be available in the current inventory.

The administrator interface was expanded to manage customers, orders, and special requests.

### 3.6 Database Migrations and Schema Management

As the application evolved, its database structure required changes.

Alembic was introduced to manage database schema changes through version-controlled migration files.

This allowed database changes to be tracked and applied without repeatedly recreating the database.

The migration workflow included:

- Creating migration revisions.
- Defining database upgrade and downgrade operations.
- Tracking the current database revision.
- Applying pending migrations.
- Checking the database schema against the SQLAlchemy models.
- Verifying that existing production records were preserved during schema changes.

The project uses PostgreSQL with Neon for its hosted database.

**Important:** Database migrations should always be checked against the intended database before execution. Existing production data should not be deleted or replaced when applying schema changes.

### 3.7 React Frontend Development

A separate React frontend was developed using Vite.

The purpose was to build a component-based implementation of the storefront while continuing to use the same FastAPI backend.

React development introduced:

- JSX syntax.
- Reusable components.
- Component-based page organization.
- State management using `useState`.
- Side effects and data loading using `useEffect`.
- Conditional rendering.
- Form handling.
- API integration.
- Loading, error, and empty states.

The React application was expanded to support customer account functionality and administrator management features.

### 3.8 Automated Testing and Security Improvements

Automated backend tests were developed using Pytest and FastAPI's testing tools.

The tests were expanded to verify authentication, authorization, and access control.

Security testing includes checks that customers cannot access another customer's protected order information and cannot perform administrator-only operations.

The project also includes tests for the payment management feature.

The latest recorded test run completed successfully with **12 passing tests**.

### 3.9 Payment on Delivery

The order management system was extended to support Cash on Delivery.

When an order is created, the payment information is automatically initialized as:

- Payment method: `Cash on Delivery`
- Payment status: `Unpaid`

Customers can view their payment information through their order history.

Administrators can mark an order as paid after receiving payment.

The backend protects the payment update endpoint so that ordinary customers cannot change payment statuses.

This implementation does not currently integrate an online payment gateway or M-Pesa payment processing.

---

## 4. Technologies Used

### Frontend

| Technology | Purpose                                                          |
| ---------- | ---------------------------------------------------------------- |
| HTML5      | Structures the original web pages.                               |
| CSS3       | Controls layout, styling, and responsiveness.                    |
| JavaScript | Adds interactivity and API communication.                        |
| React      | Builds reusable, component-based interfaces.                     |
| Vite       | Provides the React development server and production build tool. |
| Fetch API  | Sends HTTP requests to the backend.                              |

### Backend

| Technology       | Purpose                                                  |
| ---------------- | -------------------------------------------------------- |
| Python           | Main backend programming language.                       |
| FastAPI          | Builds REST API endpoints.                               |
| Uvicorn          | Runs the FastAPI application.                            |
| SQLAlchemy       | Defines database models and handles database operations. |
| Pydantic         | Validates request data and structures responses.         |
| JWT              | Provides token-based authentication.                     |
| Passlib / Bcrypt | Supports secure password hashing.                        |
| Alembic          | Manages database schema migrations.                      |

### Database

| Technology | Purpose                                |
| ---------- | -------------------------------------- |
| PostgreSQL | Relational database management system. |
| Neon       | Hosts the PostgreSQL database online.  |

### Testing and Development Tools

| Tool               | Purpose                                               |
| ------------------ | ----------------------------------------------------- |
| Pytest             | Runs automated backend tests.                         |
| HTTPX              | Supports API testing.                                 |
| Swagger UI         | Provides interactive API documentation and testing.   |
| Visual Studio Code | Code editor.                                          |
| Git                | Version control.                                      |
| GitHub             | Source code hosting and collaboration.                |
| Node.js and npm    | React development environment and package management. |

### Deployment

| Platform | Purpose                         |
| -------- | ------------------------------- |
| Netlify  | Hosts the frontend application. |
| Render   | Hosts the FastAPI backend.      |
| Neon     | Hosts the PostgreSQL database.  |

---

## 5. Key Application Features

### 5.1 Customer Features

Customers can:

- Register an account.
- Log in securely.
- Browse available clothing items.
- View product information.
- Place clothing orders.
- Submit special clothing requests.
- View their account information.
- View their order history.
- View payment methods and payment statuses.

### 5.2 Administrator Features

Administrators can:

- Log in using an administrator account.
- Add clothing items to the inventory.
- View customer profiles.
- View customer orders.
- Manage special item requests.
- Update special request statuses.
- View order payment information.
- Mark orders as paid after receiving payment.

### 5.3 Inventory Management

The application stores clothing information such as:

- Clothing ID.
- Name.
- Brand.
- Color.
- Size.
- Available quantity.
- Price.

The frontend retrieves clothing records through the backend API.

### 5.4 Order Processing

The order workflow follows these general steps:

1. A customer logs into the application.
2. The customer selects a clothing item.
3. The application checks the customer's profile.
4. An order is created through the backend.
5. The selected clothing item is added to the order.
6. The backend handles the order and inventory operations.
7. The order becomes available for authorized management.
8. The customer can view the order in their account.

### 5.5 Payment Processing

PURE STYLE currently supports payment on delivery.

| Field          | Initial value    |
| -------------- | ---------------- |
| Payment method | Cash on Delivery |
| Payment status | Unpaid           |

The customer is expected to pay when the order is delivered.

After receiving payment, an administrator can update the payment status to `Paid`.

The payment update is protected by administrator authorization.

---

## 6. User Roles and Permissions

The application supports two main user roles.

### Customer

- Register and authenticate.
- Browse clothing inventory.
- Place orders.
- Submit special item requests.
- View their own account and order information.
- View payment information for their orders.

### Administrator

- Authenticate using an administrator account.
- Add clothing inventory.
- View customer records.
- View and manage orders.
- Manage special item requests.
- Update order payment statuses.

The backend enforces role-based authorization. Hiding an administrator feature in the frontend does not replace backend authorization checks.

---

## 7. Project Structure

The project is organized into frontend, backend, database, migration, and testing components.

```text
Clothing-Store-API/
│
├── frontend/
│   ├── images/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── frontend-react/
│   ├── public/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Account.jsx
│   │   │   └── Admin.jsx
│   │   ├── App.jsx
│   │   ├── ClothingItem.jsx
│   │   ├── App.css
│   │   └── index.css
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
├── migrations/
│   └── versions/
│
├── routers/
│   ├── __init__.py
│   ├── auth.py
│   ├── clothes.py
│   ├── customers.py
│   ├── orders.py
│   └── item_requests.py
│
├── tests/
│   └── test_main.py
│
├── SQL/
│   ├── schema.sql
│   ├── clothes_table_rows.sql
│   ├── create_database_clothingstore.sql
│   ├── insert_customers.sql
│   ├── join_queries.sql
│   └── rows_displayed.sql
│
├── database.py
├── models.py
├── schemas.py
├── main.py
├── alembic.ini
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

**Note:** The tree highlights the main project components. Additional files and migration revisions may exist in the repository.

### Important Backend Files

| File                       | Responsibility                                                        |
| -------------------------- | --------------------------------------------------------------------- |
| `main.py`                  | Creates the FastAPI application and registers routers and middleware. |
| `database.py`              | Configures database connectivity and sessions.                        |
| `models.py`                | Defines SQLAlchemy database models.                                   |
| `schemas.py`               | Defines Pydantic request and response schemas.                        |
| `routers/auth.py`          | Handles authentication-related endpoints.                             |
| `routers/clothes.py`       | Handles clothing inventory operations.                                |
| `routers/customers.py`     | Handles customer-related operations.                                  |
| `routers/orders.py`        | Handles order and payment operations.                                 |
| `routers/item_requests.py` | Handles special clothing requests.                                    |
| `tests/test_main.py`       | Contains automated backend tests.                                     |

---

## 8. Database Design

PURE STYLE uses PostgreSQL as its relational database.

The application has six main application tables.

| Table           | Purpose                                                         |
| --------------- | --------------------------------------------------------------- |
| `users`         | Stores registered user accounts and authentication information. |
| `clothes`       | Stores clothing inventory information.                          |
| `customers`     | Stores customer profile information.                            |
| `orders`        | Stores customer order information, including payment details.   |
| `order_items`   | Stores individual clothing items associated with orders.        |
| `item_requests` | Stores special clothing requests submitted by customers.        |

### Database Relationships

The main relationships include:

- A user account can be associated with a customer profile.
- A customer can have multiple orders.
- An order can contain multiple order items.
- Order items reference clothing records.
- Users can submit special item requests.

The database uses primary keys and foreign keys to maintain relationships between records.

### Orders Table

The orders table stores information about customer orders.

Important fields include:

| Column           | Purpose                                       |
| ---------------- | --------------------------------------------- |
| `order_id`       | Unique order identifier.                      |
| `customer_id`    | Identifies the customer who placed the order. |
| `order_date`     | Records the order date.                       |
| `status`         | Stores the order status.                      |
| `payment_method` | Records the selected payment method.          |
| `payment_status` | Records whether payment has been received.    |

### Payment Defaults

New orders receive the following payment defaults:

```text
payment_method = Cash on Delivery
payment_status = Unpaid
```

These defaults also allow existing orders to receive valid payment values when the payment columns are introduced through a database migration.

### SQL Schema

The initial database schema is maintained in:

```text
SQL/schema.sql
```

### Database Migrations

Alembic is used to manage database schema changes.

Migration files are stored in:

```text
migrations/versions/
```

Useful commands include:

```bash
alembic current
```

Checks the current migration revision.

```bash
alembic history
```

Displays migration history.

```bash
alembic upgrade head
```

Applies pending migrations.

```bash
alembic check
```

Checks whether the SQLAlchemy model metadata has pending schema differences.

**Important:** Always verify the database connection and migration revision before applying migrations. Never recreate or delete a production database to resolve a schema mismatch.

---

## 9. API Endpoints

The backend provides REST API endpoints for authentication, clothing inventory, customer profiles, orders, and special item requests.

### Base API URL

```text
https://pure-style-api-core.onrender.com
```

### Health Check

| Method | Endpoint  | Description              |
| ------ | --------- | ------------------------ |
| GET    | `/health` | Checks API availability. |

### Authentication

| Method | Endpoint    | Description                                       |
| ------ | ----------- | ------------------------------------------------- |
| POST   | `/register` | Registers a new user.                             |
| POST   | `/login`    | Authenticates a user and returns an access token. |
| GET    | `/me`       | Retrieves the currently authenticated user.       |

### Clothing Management

| Method | Endpoint                 | Description                         |
| ------ | ------------------------ | ----------------------------------- |
| GET    | `/clothes`               | Retrieves clothing inventory.       |
| POST   | `/clothes`               | Adds a clothing item.               |
| GET    | `/clothes/{clothing_id}` | Retrieves a specific clothing item. |
| PUT    | `/clothes/{clothing_id}` | Updates a clothing item.            |
| DELETE | `/clothes/{clothing_id}` | Deletes a clothing item.            |

### Customer Management

| Method | Endpoint        | Description                                     |
| ------ | --------------- | ----------------------------------------------- |
| GET    | `/customers`    | Retrieves customer records.                     |
| POST   | `/customers`    | Creates a customer profile.                     |
| GET    | `/customers/me` | Retrieves the authenticated customer's profile. |

### Order Management

| Method | Endpoint                     | Description                        |
| ------ | ---------------------------- | ---------------------------------- |
| GET    | `/orders`                    | Retrieves permitted order records. |
| POST   | `/orders`                    | Creates a new order.               |
| GET    | `/orders/{order_id}`         | Retrieves a specific order.        |
| POST   | `/orders/{order_id}/items`   | Adds an item to an order.          |
| PATCH  | `/orders/{order_id}/payment` | Marks an order as paid.            |

**Payment endpoint security:** The payment update endpoint is restricted to administrators. Customers cannot use it to mark their own orders as paid.

### Special Item Requests

| Method | Endpoint                      | Description                               |
| ------ | ----------------------------- | ----------------------------------------- |
| GET    | `/item-requests`              | Retrieves permitted item request records. |
| POST   | `/item-requests`              | Creates a special clothing request.       |
| GET    | `/item-requests/{request_id}` | Retrieves a specific request.             |
| PATCH  | `/item-requests/{request_id}` | Updates a request's status.               |

The special request workflow uses the statuses:

- `Pending`
- `Accepted`
- `Rejected`

### API Documentation

Interactive API documentation is available through Swagger UI:

https://pure-style-api-core.onrender.com/docs

Swagger UI allows developers to inspect endpoints, view request and response schemas, provide authentication tokens, and test API operations.

---

## 10. Installation and Local Setup

### Requirements

Before running the project locally, install:

- Python 3.12 or later.
- PostgreSQL or access to a PostgreSQL database.
- Node.js and npm.
- Git.
- Visual Studio Code or another code editor.
- A web browser.

### Step 1: Clone the Repository

```bash
git clone https://github.com/ngurepurity64-gif/Clothing-Store-API.git
```

### Step 2: Navigate to the Project

```bash
cd Clothing-Store-API
```

### Step 3: Create a Python Virtual Environment

```bash
python -m venv .venv
```

### Step 4: Activate the Virtual Environment

On Windows:

```cmd
.venv\Scripts\activate
```

### Step 5: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure Environment Variables

Create a `.env` file in the project root.

Add the required configuration values:

```env
DATABASE_URL=your_database_connection_string
SECRET_KEY=your_secret_key
```

Replace the example values with your actual configuration.

The database connection string and secret key must remain private.

The `.env.example` file provides an example of the required configuration without exposing actual credentials.

### Step 7: Configure the Database

Create or select a PostgreSQL database for local development.

The project includes its SQL schema and Alembic migration files.

Before applying migrations, check the current database revision and ensure that the database is correctly configured for the intended environment.

```bash
alembic current
```

Apply pending migrations when the database is ready:

```bash
alembic upgrade head
```

Do not run database setup or migration commands against production without verifying the target connection and reviewing the migration.

---

## 11. Running the Backend

Activate the Python virtual environment and run:

```bash
uvicorn main:app --reload
```

The backend will be available at:

```text
http://127.0.0.1:8000
```

Open the interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

You can use Swagger UI to inspect and test the available API endpoints.

---

## 12. Running the Frontend

### Original HTML, CSS, and JavaScript Frontend

The original frontend is located in:

```text
frontend/
```

Its main files are:

- `index.html`
- `style.css`
- `script.js`

The JavaScript Fetch API communicates with the FastAPI backend to retrieve and display application data.

The original frontend is retained as part of the project's development and implementation history.

### React Frontend

The React application is located in:

```text
frontend-react/
```

Navigate into the directory:

```bash
cd frontend-react
```

Install dependencies:

```bash
npm install
```

Start the Vite development server:

```bash
npm run dev
```

Open the local address displayed in the terminal. The default Vite address is:

```text
http://localhost:5173/
```

### Creating a Production Build

From inside `frontend-react/`, run:

```bash
npm run build
```

Vite creates an optimized production build in:

```text
frontend-react/dist/
```

To preview the production build locally:

```bash
npm run preview
```

### JavaScript Frontend vs React Frontend

| Feature             | Original Frontend                    | React Frontend             |
| ------------------- | ------------------------------------ | -------------------------- |
| Main technologies   | HTML, CSS, JavaScript                | React, CSS, JavaScript     |
| UI structure        | HTML pages and elements              | Reusable components        |
| State management    | JavaScript variables and DOM updates | `useState`                 |
| Data loading        | Fetch API                            | Fetch API with `useEffect` |
| UI updates          | Direct DOM manipulation              | React rendering            |
| Conditional display | JavaScript conditions                | Conditional rendering      |
| Development tool    | Browser and code editor              | Vite                       |

Both implementations communicate with the same FastAPI backend.

---

## 13. Authentication and Security

Security is an important part of the PURE STYLE application.

The backend uses JWT authentication and role-based authorization.

### Authentication Process

1. A user registers an account.
2. The backend validates the submitted information.
3. The password is hashed before storage.
4. The user logs in using their credentials.
5. The backend verifies the credentials.
6. A JWT access token is issued.
7. The frontend includes the token when making protected API requests.
8. The backend validates the token before allowing access to restricted operations.

### Security Measures

The application includes:

- Password hashing using Bcrypt.
- JWT access token authentication.
- Token validation.
- Customer and administrator roles.
- Role-based authorization.
- Protected API endpoints.
- Customer data access restrictions.
- Environment variables for sensitive configuration.
- `.gitignore` to prevent private configuration files from being committed.

### Customer Data Protection

Customers should only be able to access their permitted records.

The backend includes authorization checks to prevent customers from accessing another customer's protected order information.

### Administrator Protection

Administrator operations are restricted by backend role checks.

For example:

- Ordinary customers cannot update special item request statuses.
- Ordinary customers cannot mark orders as paid.
- Administrator-only operations require an authenticated administrator account.

The frontend controls which management features are displayed, while the backend enforces the actual permissions.

---

## 14. Payment on Delivery

PURE STYLE supports Cash on Delivery as its current payment method.

### Order Payment Details

When a new order is created, the backend assigns:

```text
Payment Method: Cash on Delivery
Payment Status: Unpaid
```

### Payment Confirmation Tracking

When an administrator marks an order as Paid, the system automatically records the payment confirmation date and time.

- Payment confirmation timestamps are stored in the database.
- Administrators can view the confirmation date and time in the Manage Orders dashboard.
- Customers can view their payment confirmation details in their account order history.
- Timestamps are displayed using the Africa/Nairobi timezone.

### Customer Experience

Customers can:

- Place an order.
- Confirm the Cash on Delivery arrangement.
- View the payment method in their order history.
- View whether the payment is still unpaid or has been marked as paid.

### Administrator Experience

Administrators can view order payment details and use the payment management action to mark an order as paid.

### Backend Endpoint

```http
PATCH /orders/{order_id}/payment
```

The endpoint:

1. Checks that the user is authenticated.
2. Verifies that the user has the administrator role.
3. Finds the requested order.
4. Updates the payment status to `Paid`.
5. Saves the change in the database.
6. Returns the updated order information.

A customer attempting to use this endpoint receives a forbidden response.

**Current limitation:** Payment processing is handled as a Cash on Delivery workflow. The application does not currently collect online payments or integrate an external payment gateway.

---

## 15. Validation and Error Handling

Pydantic schemas are used to validate submitted information and structure API responses.

The backend handles situations such as:

- Invalid request data.
- Missing records.
- Missing authentication credentials.
- Invalid or expired access tokens.
- Unauthorized operations.
- Forbidden operations.
- Database-related errors.

The API uses HTTP status codes to communicate request results.

| Status Code | Meaning                                                 |
| ----------- | ------------------------------------------------------- |
| 200         | Request completed successfully.                         |
| 201         | Resource created successfully.                          |
| 401         | Authentication required or invalid.                     |
| 403         | User does not have permission to perform the operation. |
| 404         | Requested resource not found.                           |
| 422         | Request validation error.                               |
| 500         | Internal server error.                                  |

---

## 16. Automated Testing

The backend uses Pytest to verify application functionality and security.

Run the tests from the project root:

```bash
pytest -q
```

Alternatively:

```bash
python -m pytest -q
```

### Test Coverage

The automated tests cover important backend behavior, including:

- API functionality.
- Authentication.
- Authorization.
- Customer access restrictions.
- Clothing and order operations.
- Input validation.
- Administrator-only operations.
- Special item request permissions.
- Payment status updates.
- Prevention of customer payment status modification.

### Payment Security Tests

The payment feature includes tests verifying that:

1. An administrator can mark an order as paid.
2. A customer cannot mark an order as paid.

These tests help ensure that the backend enforces the intended permissions rather than relying only on frontend restrictions.

### Latest Test Results

The latest recorded test execution completed successfully:

```text
12 passed, 2 warnings
```

The warnings relate to dependency deprecations in the testing environment. They did not cause test failures.

### React Production Build Verification

The React frontend was also checked using:

```bash
npm run build
```

The latest recorded build completed successfully:

```text
vite v8.4.0 building client environment for production...
✓ 29 modules transformed.
✓ built successfully
```

This confirms that the React application can be compiled into production-ready assets.

---

## Application Screenshots

The following screenshots demonstrate the PURE STYLE application's interface, database structure, API documentation, and automated testing results.

[View all project screenshots](screenshots/)

### 1. Homepage

![PURE STYLE Homepage](screenshots/homepage.png)

### 2. Clothing Products

![Clothing Products](screenshots/products.png)

### 3. Swagger API Documentation

![Swagger API Documentation](screenshots/swagger.png)

### 4. Database Structure

![Database Structure](screenshots/database.png)

### 5. Automated Testing Results

![Automated Testing Results](screenshots/api-testing.png)

## 17. Deployment

PURE STYLE uses separate platforms for frontend hosting, backend hosting, and database hosting.

### Frontend – Netlify

The React storefront is hosted on Netlify.

Live application:

https://clothing-store-api-zpf1.netlify.app/

Netlify serves the frontend application, which communicates with the deployed backend API.

### Backend – Render

The FastAPI application is hosted on Render.

Backend URL:

https://pure-style-api-core.onrender.com

Swagger documentation:

https://pure-style-api-core.onrender.com/docs

Render runs the backend API and connects it to the hosted PostgreSQL database.

### Database – Neon

Neon hosts the PostgreSQL database used by the deployed backend.

The backend uses environment variables to obtain the database connection information.

Database credentials and other sensitive configuration values should never be committed to GitHub.

### Application Communication

The deployed application follows this communication flow:

1. A user opens the Netlify website.
2. The frontend sends an HTTP request to the Render API.
3. FastAPI processes the request.
4. SQLAlchemy communicates with the Neon PostgreSQL database.
5. The backend returns a response.
6. The frontend displays the result to the user.

---

## 18. Contact and Social Media

PURE STYLE provides social media links to make it easier for customers and visitors to connect with the store.

The website footer includes the following contact and social media channels:

- **WhatsApp:** [Chat with PURE STYLE](https://wa.me/254748588451)
- **X (Twitter):** [@RITAlove](https://x.com/RITAlove)
- **Instagram:** [@RITAlove](https://instagram.com/RITAlove)
- **TikTok:** [@RITAlove](https://www.tiktok.com/@RITAlove)

These links provide channels through which customers can reach out and follow store updates.

_Note: Social media profile links are showcase links and depend on the corresponding profiles being available._

---

## 19. Version Control and GitHub

Git was used throughout development to track changes and maintain the project history.

GitHub hosts the source code repository.

Repository:

https://github.com/ngurepurity64-gif/Clothing-Store-API

Common commands used during development include:

Check the working tree:

```bash
git status
```

Review changes:

```bash
git diff
```

Stage selected files:

```bash
git add filename
```

Create a commit:

```bash
git commit -m "Describe the changes"
```

Push changes to GitHub:

```bash
git push origin main
```

The project uses commits to track development progress and changes to the frontend, backend, database, and tests.

---

## 20. Environment Variables and Project Security

The project uses environment variables to keep sensitive configuration separate from application source code.

Example configuration:

```env
DATABASE_URL=your_database_connection_string
SECRET_KEY=your_secret_key
```

The following files should not be committed if they contain private information:

- `.env`
- Database credentials.
- JWT secret keys.
- Private access tokens.
- Other deployment secrets.

The repository includes `.env.example` to show the required configuration variable names without exposing actual secret values.

---

## 21. Troubleshooting

### 1. npm is not recognized

**Problem:** The terminal reports that npm is not recognized.

**Solution:**

- Install Node.js.
- Restart the terminal.
- Verify installation:

```bash
node --version
npm --version
```

### 2. React dependencies are missing

**Problem:** The React application reports missing packages.

**Solution:**

```bash
cd frontend-react
npm install
```

Then run:

```bash
npm run dev
```

### 3. Unable to connect to the API

**Problem:** The frontend cannot retrieve application data.

**Solution:**

- Check whether the backend is available.
- Open the Swagger documentation.
- Verify the API base URL.
- Inspect the browser developer console.
- Check the backend logs for errors.

### 4. CORS errors

**Problem:** The browser blocks frontend requests because the frontend origin is not allowed by the backend.

**Solution:**

Check the CORS middleware configuration in `main.py`.

Ensure that the correct frontend origins are included in `allow_origins`, including the deployed frontend origin and the local development origin when required.

### 5. Database connection errors

**Problem:** The backend cannot connect to PostgreSQL.

**Solution:**

- Verify the `DATABASE_URL`.
- Check database availability.
- Confirm the connection configuration.
- Check that the required database driver is installed.
- Inspect backend error messages.

Never expose database credentials publicly.

### 6. Database migration errors

**Problem:** The database schema does not match the application models or migration history.

**Solution:**

- Check the database connection.
- Run `alembic current`.
- Review migration history.
- Inspect the relevant migration file.
- Verify the database schema before applying changes.

Do not delete production tables or migration files to resolve migration errors.

### 7. Authentication errors

**Problem:** A protected endpoint returns an authentication error.

**Solution:**

- Verify the login credentials.
- Log in again to obtain a valid access token.
- Ensure the authorization header contains the token.
- Check whether the account has the required role.

### 8. Administrator features are unavailable

**Problem:** A user cannot access administrator functionality.

**Solution:**

- Confirm that the account has the administrator role.
- Check the current-user API response.
- Verify that the token is valid.
- Check the backend authorization rules.

Creating a normal customer account does not automatically grant administrator permissions.

### 9. React production build fails

**Problem:** Vite cannot create a production build.

**Solution:**

Navigate to `frontend-react/` and run:

```bash
npm install
npm run build
```

Review the terminal output for syntax errors, missing packages, or other build problems.

### 10. Screenshots are missing from GitHub

**Problem:** README images do not display.

**Solution:**

- Check that the screenshot directory exists.
- Confirm the filenames match the README paths.
- Ensure the screenshots have been committed and pushed.
- Correct any incorrect image paths.

---

## 22. Future Improvements

Possible future enhancements include:

- Integration with an online payment provider or M-Pesa.
- More advanced order tracking.
- Email notifications for order updates.
- Improved inventory reporting.
- Product search and filtering.
- Product reviews and ratings.
- Expanded automated frontend testing.
- Improved analytics for administrators.

These are potential future enhancements and are not represented as completed features.

---

## 23. Conclusion

PURE STYLE demonstrates the development of a full-stack web application using modern frontend technologies, Python, FastAPI, SQLAlchemy, and PostgreSQL.

The project progressed from database design and SQL operations to backend API development, frontend integration, authentication, role-based authorization, order management, database migrations, automated testing, and cloud deployment.

Building the application provided practical experience in:

- Relational database design.
- SQL and PostgreSQL.
- Python backend development.
- REST API design.
- Frontend development.
- React and component-based architecture.
- Authentication and authorization.
- Database migrations.
- Automated testing.
- Git and GitHub.
- Application deployment.

The result is a clothing store application with a separated frontend, backend, and database architecture, customer and administrator functionality, protected API operations, and Cash on Delivery order management.

**PURE STYLE is an ongoing development project, with room for further improvements and additional functionality.**
