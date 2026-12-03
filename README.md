# PURE STYLE – Clothing Store API

## 1. Live Project Links

- **Live Website:** https://pure-style-clothing-store.netlify.app/
- **Live API:** https://pure-style-api.onrender.com
- **API Documentation (Swagger UI):** https://pure-style-api.onrender.com/docs
- **GitHub Repository:** https://github.com/ngurepurity64-gif/Clothing-Store-API

---

## 2. Project Overview

PURE STYLE is a clothing store web application developed to manage clothing inventory and provide an online platform for displaying clothing products.

The project consists of a frontend developed using HTML, CSS and JavaScript, and a backend developed using Python and FastAPI. The backend communicates with a PostgreSQL database to store and manage application data.

The frontend retrieves clothing records from the backend API using JavaScript Fetch API. The application is deployed online, with the frontend hosted on Netlify, the backend hosted on Render, and the database hosted on Neon PostgreSQL.

## The project also includes a separate React frontend developed using React and Vite. This frontend provides an alternative implementation of the storefront and connects to the same FastAPI backend to retrieve clothing inventory and support application features.

### Application Architecture

PURE STYLE follows a client-server architecture.

The application is organized into three main layers:

1. **Frontend layer:** The original HTML, CSS and JavaScript frontend and the alternative React frontend provide the user interface and communicate with the backend through HTTP requests.
2. **Backend layer:** FastAPI processes API requests, validates submitted data, handles authentication and manages application operations.
3. **Database layer:** PostgreSQL stores application information, including users, clothing items, customers and orders.

The frontend communicates with the backend API, while the backend handles all database operations using SQLAlchemy.

This separation allows the frontend, backend and database to perform their responsibilities independently.

## Demo Account Access

PURE STYLE supports user registration and secure authentication using JSON Web Tokens (JWT).

New users can create an account through the website and log in to access the application's authentication features.

### Getting Started

1. Visit the live application: https://pure-style-clothing-store.netlify.app/
2. Navigate to the registration section.
3. Create an account using a valid email address and password.
4. Log in using your registered credentials.
5. Once authenticated, you can access the available features according to your account permissions.

### API Authentication

The API also supports authentication through Swagger UI:

- API Documentation: https://pure-style-api.onrender.com/docs
- Registration endpoint: `POST /register`
- Login endpoint: `POST /login`

Authentication is handled using JWT access tokens to protect restricted API endpoints.

**Note:** Users should register their own accounts. No personal account credentials are published in this repository.

## 3. Technologies Used

### Frontend

- HTML5 – Used to structure the web pages.
- CSS3 – Used to style and design the website.
- JavaScript – Used to make the website interactive and communicate with the backend API.
- React – Used to build a component-based frontend interface.
- Vite – Used as the development server and build tool for the React application.

### Backend

- Python – Main programming language used for backend development.
- FastAPI – Used to build REST API endpoints.
- SQLAlchemy – Used to interact with the database.
- Pydantic – Used for data validation.
- JWT – Used for user authentication.
- Passlib and Bcrypt – Used for password hashing.

### Database

- PostgreSQL – Used to store application data.
- Neon – Used to host the PostgreSQL database online.

### Development and Deployment Tools

- Visual Studio Code – Code editor.
- Git – Version control.
- GitHub – Source code repository.
- Render – Backend hosting platform.
- Netlify – Frontend hosting platform.
- Swagger UI – Used to test and document API endpoints.
- Pytest and HTTPX – Used for backend testing.

---

## 4. Key Features

### Backend Features

- User registration and login.
- Password hashing.
- JWT-based authentication.
- Clothing inventory management.
- Customer management.
- Order management.
- Order-item management.
- Item request management.
- Input validation.
- Error handling.
- PostgreSQL database integration.

### Frontend Features

- Responsive clothing store website.
- Clothing product display.
- Dynamic loading of clothing records from the API.
- Clothing submission form.
- JavaScript Fetch API integration.
- Product images.
- Mobile-friendly layout.
- Navy, purple and lavender visual theme.

- Admin dashboard for managing store operations.
- Customer management screen for viewing active customer profiles.
- Order management screen for viewing customer orders.
- Special request management with status updates.
- Role-based visibility of administrator features.

### User Roles and Permissions

The application supports two user roles:

**Customer**

- Register and log in.
- Browse available clothing.
- Place clothing orders.
- Submit special item requests.
- View their permitted account information.

**Administrator**

- Log in using an administrator account.
- Add clothing items.
- View customer profiles.
- View and manage customer orders.
- View and update special item requests.

Access to restricted API endpoints is controlled through authentication and role-based authorization.

### Order Processing

The application supports order creation and order-item management.

When a customer places an order:

1. The customer selects an available clothing item.
2. The system checks the customer's authentication and profile.
3. An order is created.
4. The selected clothing item is added to the order.
5. The available clothing stock is updated.
6. The administrator can view the order through the management section.

## 5. Project Structure

The project is organized into frontend, backend, database, SQL and testing files.

````text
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
│   │   ├── App.jsx
│   │   ├── ClothingItem.jsx
│   │   ├── App.css
│   │   └── index.css
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
├── screenshots/
│   ├── homepage.png
│   ├── products.png
│   ├── swagger.png
│   ├── database.png
│   └── api-testing.png
│
├── alembic/
│   ├── versions/
│   └── env.py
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
├── alembic.ini
├── database.py
├── models.py
├── schemas.py
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md

**Note:** The `.env` file contains private configuration values and should not be uploaded to GitHub. The `.env.example` file provides sample configuration names without exposing secret values.

---

## 6. Database Design

The application uses PostgreSQL to store and manage its data.

The database contains six main application tables used to manage users, clothing inventory, customers, orders, order items and special item requests

| Table                      | Purpose                                                                    |
| ---                        | ---                                                                        |
| clothes                    | Stores clothing product information.                                       |
| customers                  | Stores customer information.                                               |
| orders                     | Stores customer order information.                                         |
| order_items                | Stores individual items associated with customer orders.                   |
| users                      | Stores registered user account information and login details.              |
| item_requests              | Stores customer requests for clothing items that may not be available.     |

### Clothes Table

The clothes table stores clothing inventory details, including:

- clothing_id – Unique identifier for each clothing item.
- name – Name of the clothing item.
- brand – Brand of the clothing item.
- color – Clothing color.
- size – Clothing size.
- quantity – Available stock.
- price – Price of the clothing item.

The database schema is available in the `SQL/schema.sql` file.

---

## 7. API Endpoints

The backend provides REST API endpoints for managing the application.

The API can be accessed through:

https://pure-style-api.onrender.com

## 7. API Endpoints

The backend provides REST API endpoints for managing the application.

The API can be accessed through:

https://pure-style-api.onrender.com

### Health Check

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/health` | Checks whether the API is running. |

### Authentication

| Method | Endpoint | Description |
| --- | --- | --- |
| POST | `/register` | Registers a new user. |
| POST | `/login` | Authenticates a user. |

### Current User and Profile

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/me` | Retrieves details of the currently logged-in user. |
| GET | `/customers/me` | Retrieves the customer profile of the currently logged-in customer. |

### Clothing Management

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/clothes` | Retrieves all clothing items. |
| POST | `/clothes` | Adds a new clothing item. |
| GET | `/clothes/{clothing_id}` | Retrieves a specific clothing item. |
| PUT | `/clothes/{clothing_id}` | Updates a clothing item. |
| DELETE | `/clothes/{clothing_id}` | Deletes a clothing item. |

### Customer Management

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/customers` | Retrieves customer records. |
| POST | `/customers` | Creates a customer record. |

### Order Management

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/orders` | Retrieves orders. |
| POST | `/orders` | Creates a new order. |
| GET | `/orders/{order_id}` | Retrieves a specific order. |
| POST | `/orders/{order_id}/items` | Adds an item to an existing order. |

### Item Requests

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/item-requests` | Retrieves item requests. |
| POST | `/item-requests` | Creates a new item request. |
| GET | `/item-requests/{request_id}` | Retrieves a specific item request. |
| PATCH | `/item-requests/{request_id}` | Updates the status of an item request. |

### API Documentation

Interactive API documentation is available through Swagger UI:


**Endpoint details:**

**1. GET `/me` – Get Current User**

- Returns information about the user making the request.
- Requires a valid JWT access token.
- Helps the application identify the logged-in user and their role (customer or admin).
- Returns an authentication error if the token is missing or invalid.

**2. GET `/customers/me` – Get Current Customer Profile**

- Retrieves the customer profile belonging to the logged-in customer.
- Requires a valid JWT access token.
- Allows customers to access their own profile without viewing another customer's private information.
- Returns an appropriate error if the customer profile does not exist.

### Clothing Management

| Method | Endpoint               | Description                         |
| ------ | ---------------------- | ----------------------------------- |
| GET    | /clothes               | Retrieves all clothing items.       |
| POST   | /clothes               | Adds a new clothing item.           |
| GET    | /clothes/{clothing_id} | Retrieves a specific clothing item. |
| PUT    | /clothes/{clothing_id} | Updates a clothing item.            |
| DELETE | /clothes/{clothing_id} | Deletes a clothing item.            |

### Customer Management

| Method | Endpoint   | Description                 |
| ------ | ---------- | --------------------------- |
| GET    | /customers | Retrieves customer records. |
| POST   | /customers | Adds a new customer.        |

### Order Management

| Method | Endpoint                 | Description                 |
| ------ | ------------------------ | --------------------------- |
| GET    | /orders                  | Retrieves orders.           |
| POST   | /orders                  | Creates a new order.        |
| GET    | /orders/{order_id}       | Retrieves a specific order. |
| POST   | /orders/{order_id}/items | Adds an item to an order.   |

### Item Requests

| Method | Endpoint                    | Description                        |
| ------ | --------------------------- | ---------------------------------- |
| GET    | /item-requests              | Retrieves item requests.           |
| POST   | /item-requests              | Creates an item request.           |
| GET    | /item-requests/{request_id} | Retrieves a specific item request. |
| PATCH  | /item-requests/{request_id} | Updates an item request.           |

The interactive API documentation is available through Swagger UI:

https://pure-style-api.onrender.com/docs

---

## 8. Installation and Setup

### Requirements

Before running the project locally, ensure that the following are installed:

- Python 3.12 or later.
- PostgreSQL or access to a PostgreSQL database.
- Visual Studio Code or another code editor.
- Git.
- A web browser.

### Step 1: Clone the Repository

Open the terminal and run:

```bash
git clone https://github.com/ngurepurity64-gif/Clothing-Store-API.git
````

### Step 2: Open the Project Folder

```bash
cd Clothing-Store-API
```

### Step 3: Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 4: Activate the Virtual Environment

On Windows:

```bash
.venv\Scripts\activate
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure Environment Variables

Create a `.env` file in the project root directory.

Add the required configuration values, such as:

```env
DATABASE_URL=your_database_connection_string
SECRET_KEY=your_secret_key
```

Replace the example values with your actual database connection string and a securely generated secret key. Do not share or commit your real `.env` file.

### Step 7: Set Up the Database

Create a PostgreSQL database and execute the SQL statements in:

```text
SQL/schema.sql
```

This creates the database tables required by the application.

---

### Database Migrations with Alembic

The project uses Alembic to manage database schema changes and track database migration history.

Alembic helps developers apply and track changes to the database structure as the application evolves.

Migration files are maintained in the project's Alembic migrations directory.

Before applying migrations, ensure that the `DATABASE_URL` environment variable is correctly configured and that the database is accessible.

To check the current database migration revision, run:

```bash
alembic current
```

To view the available migration history, run:

```bash
alembic history
```

**Important:** Do not apply migrations to an existing database without first checking its current migration revision and schema state.

To apply all pending database migrations, run:

```bash
alembic upgrade head
```

This applies the migration files up to the latest available revision.

Before running this command, confirm that `DATABASE_URL` points to the intended database and check its current migration status. For an existing database, make sure its migration history is correctly established before applying changes.

## 9. Running the Backend API

After completing the installation and database configuration, activate the virtual environment and run:

```bash
uvicorn main:app --reload
```

The backend API will be available at:

```text
http://127.0.0.1:8000
```

Open the API documentation in a browser:

```text
http://127.0.0.1:8000/docs
```

Swagger UI allows users to view and test the available API endpoints.

---

## 10. Frontend Development and API Integration

The frontend is developed using HTML, CSS and JavaScript.

The main frontend files are:

- `index.html` – Provides the structure of the website.
- `style.css` – Controls the appearance and layout of the website.
- `script.js` – Handles interactions and communication with the backend.

The JavaScript Fetch API is used to retrieve clothing records from the backend.

The API base URL is configured in `frontend/script.js`:

```javascript
const API_BASE_URL = "https://pure-style-api.onrender.com";
```

The frontend sends requests to the backend API to retrieve and display clothing records.

The frontend does not connect directly to the PostgreSQL database. Instead, the backend API handles communication with the database.

### React Frontend

The project includes a second frontend implementation in the `frontend-react/` directory.

The React application uses:

- React components to organize the user interface.
- `useState` to manage application data and interface state.
- `useEffect` to load data when components are displayed or when relevant state changes.
- Fetch API integration to communicate with the FastAPI backend.
- Conditional rendering to display loading messages, error messages and inventory records.

The React frontend retrieves live clothing inventory from the same backend API.

### JavaScript Frontend vs React Frontend

| Feature          | Original JavaScript Frontend         | React Frontend            |
| ---------------- | ------------------------------------ | ------------------------- |
| Technology       | HTML, CSS and JavaScript             | React, CSS and JavaScript |
| UI structure     | HTML elements                        | Reusable React components |
| State management | JavaScript variables and DOM updates | React useState            |
| Data loading     | Fetch API                            | Fetch API with useEffect  |
| UI updates       | Direct DOM manipulation              | React re-rendering        |
| Rendering        | Updates HTML elements manually       | Conditional rendering     |
| Development      | Traditional frontend structure       | Component-based structure |

Both frontend implementations communicate with the FastAPI backend through API requests. Neither frontend connects directly to the PostgreSQL database.

### Running the React Frontend Locally

Requirements:

- Node.js and npm.

Open a terminal in the project directory and navigate to the React frontend:

```bash
cd frontend-react
```

Install the project dependencies:

```bash
npm install
```

Start the Vite development server:

```bash
npm run dev
```

Open the local URL displayed in the terminal, normally:

```text
http://localhost:5173/
```

The React frontend uses the deployed FastAPI backend to retrieve clothing inventory.

### Building the React Frontend for Production

To create an optimized production build of the React application, navigate to the `frontend-react` directory and run:

```bash
npm install
npm run build
```

Vite generates the production-ready files in the `dist` directory.

These files can then be deployed to a suitable static hosting platform.

To preview the production build locally, run:

```bash
npm run preview
```

## 11. Validation and Error Handling

The application uses Pydantic schemas to validate incoming data.

Validation helps ensure that the information submitted to the API follows the required data formats and conditions.

The application also handles errors such as:

- Missing records.
- Invalid input data.
- Missing authentication credentials.
- Invalid authentication tokens.
- Database-related errors.

HTTP status codes are used to communicate the results of API requests.

Examples include:

| Status Code | Meaning                             |
| ----------- | ----------------------------------- |
| 200         | Request successful.                 |
| 201         | Resource created successfully.      |
| 401         | Authentication required or invalid. |
| 404         | Requested resource not found.       |
| 422         | Validation error.                   |
| 500         | Internal server error.              |

---

## 12. Authentication and Security

The application uses JWT-based authentication to protect secured API endpoints.

Security features include:

- User registration and login.
- Password hashing using Bcrypt.
- JWT access tokens.
- Token validation.
- Environment variables for sensitive configuration.
- `.gitignore` to prevent private files from being uploaded to GitHub.

The secret key is stored in the `.env` file and should never be exposed publicly.

---

## 13. Testing

The backend includes tests using Pytest and HTTPX.

To run the tests, execute:

```bash
python -m pytest -q
```

The tests help check whether the API behaves as expected.

### Test Coverage

The automated tests cover important application functionality, including:

- API endpoint responses.
- User authentication and authorization.
- Clothing inventory operations.
- Input validation.
- Access control for restricted operations.

### Latest Test Results

The latest recorded test run completed successfully:

```text
10 passed, 2 warnings
```

The warnings relate to dependency deprecations and do not indicate test failures.

Run the test command again to verify the current state of the application.
The API can also be tested manually through Swagger UI:

```text
https://pure-style-api.onrender.com/docs
```

Swagger UI provides an interactive way to test API requests and view their responses.

---

## 14. Screenshots

The following screenshots demonstrate the application's user interface, API documentation, database structure and automated test results.

### 14.1 PURE STYLE Homepage

![PURE STYLE Homepage](screenshots/homepage.png)

### 14.2 Clothing Products Display

![PURE STYLE Clothing Products](screenshots/products.png)

### 14.3 Swagger API Documentation

![PURE STYLE Swagger API Documentation](screenshots/swagger.png)

### 14.4 Database Tables

![PURE STYLE PostgreSQL Database Tables](screenshots/database.png)

### 14.5 API Testing Results

![PURE STYLE API Testing Results](screenshots/api-testing.png)

---

## 15. Deployment

The project is deployed using three platforms.

### Frontend Deployment – Netlify

The frontend website is hosted on Netlify.

Live website:

https://pure-style-clothing-store.netlify.app/

### Backend Deployment – Render

The FastAPI backend is hosted on Render.

API URL:

https://pure-style-api.onrender.com

Swagger documentation:

https://pure-style-api.onrender.com/docs

### Database Deployment – Neon

The PostgreSQL database is hosted on Neon.

Neon provides the database connection used by the deployed backend.

---

## 16. Git and GitHub

Git was used for version control during development.

GitHub was used to store and manage the project source code.

Repository:

https://github.com/ngurepurity64-gif/Clothing-Store-API

Common Git commands used during development include:

```bash
git status
git add .
git commit -m "Update project"
git push origin main
```

---

17. Project Status

The project has been developed with a frontend, backend API and PostgreSQL database.

The frontend is deployed on Netlify, the backend API is deployed on Render, and the database is hosted on Neon.

The live website retrieves clothing records from the deployed backend API and displays the available products.

### The project also includes a React frontend built with Vite, providing an alternative component-based interface that connects to the same backend API.

18. Troubleshooting

The following are common problems that may occur when setting up or running PURE STYLE, together with their possible solutions.

### 1. npm is not recognized

**Problem:** The terminal displays an error stating that `npm` is not recognized.

**Solution:**

- Install Node.js from https://nodejs.org/.
- Choose the LTS version.
- Restart the terminal or Visual Studio Code.
- Verify installation using:

```bash
node --version
npm --version
```

### 2. Missing React dependencies

**Problem:** The React application reports missing packages or modules.

**Solution:**

Navigate to the React frontend directory and install the dependencies:

```bash
cd frontend-react
npm install
```

After installation, start the development server:

```bash
npm run dev
```

### 3. Unable to connect to the API

**Problem:** The frontend cannot retrieve clothing records or communicate with the FastAPI backend.

**Solution:**

- Check whether the backend API is available.
- Open https://pure-style-api.onrender.com/docs to check the API.
- Check the browser developer console for network errors.
- Confirm that the API base URL in the React application is correct.
- Check whether the backend is responding successfully.
- Retry the request if the hosted backend is waking up.

### 4. CORS errors

**Problem:** The browser blocks requests from the React frontend to the FastAPI backend because the frontend origin is not allowed by the backend's Cross-Origin Resource Sharing (CORS) configuration.

For example, the React development server normally runs at:

```text
http://localhost:5173
```

The backend must allow this origin before the browser can access its responses.

**Solution:**

1. Open the backend `main.py` file.
2. Locate the FastAPI CORS middleware configuration.
3. Confirm that the React development origin is included in the `allow_origins` list.

Example:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://pure-style-clothing-store.netlify.app",
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

4. Save the changes.
5. Restart the local backend or redeploy the backend if the change is intended for the live API.
6. Refresh the React application and try the request again.

**Important:** The allowed origins must match the actual frontend addresses. If the React frontend is deployed to a different domain, its exact origin must also be added to the backend CORS configuration.

CORS is controlled by the backend, not by the React frontend.

### 5. Database connection errors

**Problem:** The backend cannot connect to PostgreSQL.

**Solution:**

- Check the `DATABASE_URL` in the `.env` file.
- Confirm that the database connection details are correct.
- Ensure that the PostgreSQL database is accessible.
- Check that the database driver and connection URL are configured correctly.
- Check the backend terminal for additional error messages.

Never upload your actual `.env` file or expose database credentials publicly.

### 6. Database migration errors

**Problem:** The backend reports missing database tables or database schema differences.

**Solution:**

- Confirm that the PostgreSQL database is accessible.
- Check the Alembic migration configuration.
- Review the available migration files.
- Apply the required migrations using the project's documented Alembic setup instructions.
- Check the migration status before making further database changes.

Do not manually delete database tables or migration files to resolve migration errors.

### 7. Authentication errors

**Problem:** Login fails or a protected endpoint returns an authentication error.

**Solution:**

- Confirm that the user has registered an account.
- Check that the login credentials are correct.
- Log in again to obtain a valid access token.
- Ensure that protected requests include the required authorization token.
- Confirm that the account has the necessary permissions for the requested operation.

### 8. React development server errors

**Problem:** The React development server fails to start.

**Solution:**

- Confirm that Node.js and npm are installed.
- Make sure the terminal is inside the `frontend-react` directory.
- Run `npm install`.
- Start the application using:

```bash
npm run dev
```

### 9. Port already in use

**Problem:** Vite reports that the development port is already occupied.

**Solution:**

- Check whether another development server is already running.
- Stop the previous server using `Ctrl + C` in its terminal.
- Start the React application again using:

```bash
npm run dev
```

If the port is still occupied, Vite may offer another available local port. Open the URL displayed in the terminal.

### 10. Login works but administrator features are unavailable

**Problem:** An authenticated user cannot access administrator features.

**Solution:**

- Confirm that the account has the administrator role.
- Check the role returned by the current-user API endpoint.
- Confirm that the access token is valid.
- Ensure that the backend authorization rules allow the requested operation.

Registering a normal account does not automatically grant administrator permissions.

### 11. React production build errors

**Problem:** The React application fails when creating a production build.

**Solution:**

Navigate to the React frontend directory and install the dependencies:

```bash
npm install
```

Then run:

```bash
npm run build
```

Check the terminal for missing dependencies, syntax errors or other build-related messages.

The production build is normally generated in the `dist` directory.

### 12. Project screenshots are not displaying

**Problem:** Images referenced in the README do not appear on GitHub.

**Solution:**

- Confirm that the `screenshots` directory exists in the project.
- Check that the screenshot filenames match the paths used in the README.
- Ensure that the screenshot files have been added to Git and pushed to GitHub.
- Correct any incorrect image paths.

19. Conclusion

PURE STYLE demonstrates the development of a clothing store application using frontend web technologies, Python, FastAPI and PostgreSQL.

The project provides practical experience in frontend development, REST API development, database management, authentication, validation, testing, version control and deployment.
