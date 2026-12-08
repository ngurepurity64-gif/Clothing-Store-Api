import {
  Link,
  Routes,
  Route,
  useNavigate,
  useLocation,
} from "react-router-dom";

import { useEffect, useState } from "react";
import "./App.css";

import Home from "./pages/Home";
import Shop from "./pages/Shop";
import Account from "./pages/Account";
import Admin from "./pages/Admin";

const API_BASE_URL = "https://pure-style-api-core.onrender.com";
const REQUESTS_URL = `${API_BASE_URL}/item-requests`;

function getToken() {
  return sessionStorage.getItem("access_token");
}

function getAuthHeaders() {
  const token = getToken();
  return token ? { Authorization: `Bearer ${token}` } : {};
}

function formatPrice(value) {
  return `KSh ${Number(value || 0).toLocaleString("en-KE")}`;
}

async function apiRequest(url, options = {}) {
  const response = await fetch(url, {
    ...options,
    headers: {
      ...(options.body instanceof FormData
        ? {}
        : { "Content-Type": "application/json" }),
      ...getAuthHeaders(),
      ...(options.headers || {}),
    },
  });

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const errorDetail = data.detail || data.message || "Something went wrong.";

    const errorMessage =
      typeof errorDetail === "object"
        ? JSON.stringify(errorDetail)
        : errorDetail;

    throw new Error(errorMessage);
  }

  return data;
}

function App() {
  const navigate = useNavigate();
  const location = useLocation();

  const [clothes, setClothes] = useState([]);
  const [user, setUser] = useState(null);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(true);

  const [loginForm, setLoginForm] = useState({
    email: "",
    password: "",
  });

  const [registerForm, setRegisterForm] = useState({
    email: "",
    password: "",
  });

  const [requestForm, setRequestForm] = useState({
    item_name: "",
    customer_name: "",
    customer_phone: "",
    quantity: 1,
    description: "",
  });

  const [addItemForm, setAddItemForm] = useState({
    name: "",
    brand: "",
    color: "",
    size: "",
    quantity: "",
    price: "",
  });

  const [requests, setRequests] = useState([]);
  const [customers, setCustomers] = useState([]);
  const [orders, setOrders] = useState([]);

  const [showLoginPassword, setShowLoginPassword] = useState(false);
  const [showRegisterPassword, setShowRegisterPassword] = useState(false);

  const isAdmin = user?.role === "admin";
  const isCustomer = user?.role === "customer";

  async function loadClothes() {
    try {
      const data = await apiRequest(`${API_BASE_URL}/clothes`);
      setClothes(Array.isArray(data) ? data : data.items || []);
    } catch (error) {
      setMessage(`Unable to load products: ${error.message}`);
    } finally {
      setLoading(false);
    }
  }

  async function loadCurrentUser() {
    if (!getToken()) return;

    try {
      const data = await apiRequest(`${API_BASE_URL}/me`);
      setUser(data);
    } catch {
      sessionStorage.removeItem("access_token");
      setUser(null);
    }
  }

  async function loadAdminData() {
    if (!isAdmin) return;

    try {
      const [requestData, customerData, orderData] = await Promise.all([
        apiRequest(REQUESTS_URL),
        apiRequest(`${API_BASE_URL}/customers`),
        apiRequest(`${API_BASE_URL}/orders`),
      ]);

      setRequests(Array.isArray(requestData) ? requestData : []);
      setCustomers(Array.isArray(customerData) ? customerData : []);
      setOrders(Array.isArray(orderData) ? orderData : []);
    } catch (error) {
      setMessage(`Unable to load management data: ${error.message}`);
    }
  }
  async function loadCustomerOrders() {
    if (!isCustomer) return;

    try {
      const data = await apiRequest(`${API_BASE_URL}/orders`);
      setOrders(Array.isArray(data) ? data : []);
    } catch (error) {
      setMessage(`Unable to load your orders: ${error.message}`);
    }
  }
  useEffect(() => {
    loadClothes();
    loadCurrentUser();
  }, []);

  useEffect(() => {
    if (isAdmin) loadAdminData();
  }, [isAdmin]);

  useEffect(() => {
    if (isCustomer) loadCustomerOrders();
  }, [isCustomer]);

  async function handleLogin(event) {
    event.preventDefault();
    setMessage("");

    try {
      const formData = new URLSearchParams();
      formData.append("username", loginForm.email);
      formData.append("password", loginForm.password);

      const response = await fetch(`${API_BASE_URL}/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
        },
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Login failed.");
      }

      sessionStorage.setItem("access_token", data.access_token);

      const currentUser = await apiRequest(`${API_BASE_URL}/me`);

      setUser(currentUser);
      setLoginForm({ email: "", password: "" });
      setMessage("Welcome back! You are logged in.");

      if (currentUser.role === "customer" && location.state?.returnTo) {
        const returnTo = location.state.returnTo;
        navigate(returnTo, { replace: true });
      }
    } catch (error) {
      setMessage(error.message);
    }
  }

  async function handleRegister(event) {
    event.preventDefault();
    setMessage("");

    try {
      await apiRequest(`${API_BASE_URL}/register`, {
        method: "POST",
        body: JSON.stringify(registerForm),
      });

      setMessage("Account created! Please log in.");
      setRegisterForm({ email: "", password: "" });
    } catch (error) {
      setMessage(error.message);
    }
  }

  function handleLogout() {
    sessionStorage.removeItem("access_token");
    setUser(null);
    setMessage("You have logged out.");
  }

  async function startOrder(clothingId) {
    if (!user) {
      setMessage("Please log in to place your order.");
      navigate("/account", {
        state: { returnTo: "/shop" },
      });
      return;
    }

    if (!isCustomer) {
      setMessage("Customer accounts are required to place orders.");
      return;
    }

    const quantity = Number(
      window.prompt("How many items would you like to order?", "1"),
    );

    if (!Number.isInteger(quantity) || quantity < 1) return;

    try {
      let customer;
      try {
        customer = await apiRequest(`${API_BASE_URL}/customers/me`);
      } catch (error) {
        if (error.message !== "Customer profile not found") {
          throw error;
        }

        const name = window.prompt("Enter your full name:");
        const phone = window.prompt("Enter your phone number:");

        if (!name || !phone) return;

        customer = await apiRequest(`${API_BASE_URL}/customers`, {
          method: "POST",
          body: JSON.stringify({ name, phone }),
        });
      }
      if (
        !window.confirm(
          "Payment method: Cash on Delivery.\n\nYou will pay when your order is delivered. Would you like to continue?",
        )
      ) {
        return;
      }
      const order = await apiRequest(`${API_BASE_URL}/orders`, {
        method: "POST",
        body: JSON.stringify({
          order_date: new Date().toISOString().split("T")[0],
        }),
      });

      await apiRequest(`${API_BASE_URL}/orders/${order.order_id}/items`, {
        method: "POST",
        body: JSON.stringify({
          clothing_id: clothingId,
          quantity,
        }),
      });
      setMessage(
        `Order #${order.order_id} placed successfully! Payment: Cash on Delivery. Please pay when your order is delivered.`,
      );

      await loadClothes();
      await loadCustomerOrders();
    } catch (error) {
      setMessage(`Order failed: ${error.message}`);
    }
  }

  async function handleAddItem(event) {
    event.preventDefault();

    try {
      await apiRequest(`${API_BASE_URL}/clothes`, {
        method: "POST",
        body: JSON.stringify({
          ...addItemForm,
          quantity: Number(addItemForm.quantity),
          price: Number(addItemForm.price),
        }),
      });

      setMessage("New clothing item added successfully!");

      setAddItemForm({
        name: "",
        brand: "",
        color: "",
        size: "",
        quantity: "",
        price: "",
      });

      await loadClothes();
    } catch (error) {
      setMessage(error.message);
    }
  }

  async function handleItemRequest(event) {
    event.preventDefault();
    setMessage("");

    try {
      await apiRequest(REQUESTS_URL, {
        method: "POST",
        body: JSON.stringify({
          ...requestForm,
          quantity: Number(requestForm.quantity),
        }),
      });

      setMessage("Your item request has been submitted!");

      setRequestForm({
        item_name: "",
        customer_name: "",
        customer_phone: "",
        quantity: 1,
        description: "",
      });
    } catch (error) {
      setMessage(error.message);
    }
  }

  async function updateRequestStatus(requestId, status) {
    try {
      await apiRequest(`${REQUESTS_URL}/${requestId}`, {
        method: "PATCH",
        body: JSON.stringify({ status }),
      });

      await loadAdminData();
      setMessage("Request status updated.");
    } catch (error) {
      setMessage(error.message);
    }
  }

  async function handleMarkOrderPaid(orderId) {
    try {
      await apiRequest(`${API_BASE_URL}/orders/${orderId}/payment`, {
        method: "PATCH",
      });

      await loadAdminData();

      setMessage(`Order #${orderId} has been marked as paid.`);
    } catch (error) {
      setMessage(`Unable to update payment: ${error.message}`);
    }
  }

  return (
    <div className="store">
      <div className="announcement-bar">
        <div className="announcement-track">
          <span>
            WELCOME TO PURE STYLE ✦ DISCOVER YOUR STYLE ✦ WELCOME TO PURE STYLE
            ✦ DISCOVER YOUR STYLE ✦
          </span>

          <span aria-hidden="true">
            WELCOME TO PURE STYLE ✦ DISCOVER YOUR STYLE ✦ WELCOME TO PURE STYLE
            ✦ DISCOVER YOUR STYLE ✦
          </span>
        </div>
      </div>

      <header className="header">
        <Link className="brand-name" to="/">
          PURE <span>STYLE</span>
        </Link>

        <nav>
          <Link to="/">Home</Link>
          <Link to="/shop">Collection</Link>
          <Link to="/account">My Account</Link>

          {isAdmin && <Link to="/admin">Admin Dashboard</Link>}
        </nav>

        <Link className="nav-button" to="/shop">
          Explore Styles
        </Link>
      </header>

      <main>
        <Routes>
          <Route path="/" element={<Home />} />

          <Route
            path="/shop"
            element={
              <Shop
                clothes={clothes}
                loading={loading}
                onOrder={startOrder}
                message={message}
              />
            }
          />

          <Route
            path="/account"
            element={
              <Account
                user={user}
                orders={orders}
                clothes={clothes}
                loginForm={loginForm}
                setLoginForm={setLoginForm}
                registerForm={registerForm}
                setRegisterForm={setRegisterForm}
                handleLogin={handleLogin}
                handleRegister={handleRegister}
                handleLogout={handleLogout}
                showLoginPassword={showLoginPassword}
                setShowLoginPassword={setShowLoginPassword}
                showRegisterPassword={showRegisterPassword}
                setShowRegisterPassword={setShowRegisterPassword}
                message={message}
                isCustomer={isCustomer}
                requestForm={requestForm}
                setRequestForm={setRequestForm}
                handleItemRequest={handleItemRequest}
              />
            }
          />

          <Route
            path="/admin"
            element={
              <Admin
                isAdmin={isAdmin}
                addItemForm={addItemForm}
                setAddItemForm={setAddItemForm}
                handleAddItem={handleAddItem}
                requests={requests}
                updateRequestStatus={updateRequestStatus}
                customers={customers}
                orders={orders}
                clothes={clothes}
                handleMarkOrderPaid={handleMarkOrderPaid}
              />
            }
          />
        </Routes>
      </main>

<footer className="footer">
  <Link className="brand-name" to="/">
    PURE <span>STYLE</span>
  </Link>

  <p>Discover Your Style. Express Your Confidence.</p>

  <div className="footer-socials">
    <h3>Connect With Us</h3>

    <div className="social-links">
      <a
        href="https://wa.me/254748588451"
        target="_blank"
        rel="noopener noreferrer"
        aria-label="Chat with PURE STYLE on WhatsApp"
      >
        WhatsApp
      </a>

      <a
        href="https://x.com/RITAlove"
        target="_blank"
        rel="noopener noreferrer"
        aria-label="PURE STYLE on X"
      >
        X (Twitter)
      </a>

      <a
        href="https://instagram.com/RITAlove"
        target="_blank"
        rel="noopener noreferrer"
        aria-label="PURE STYLE on Instagram"
      >
        Instagram
      </a>

      <a
        href="https://www.tiktok.com/@RITAlove"
        target="_blank"
        rel="noopener noreferrer"
        aria-label="PURE STYLE on TikTok"
      >
        TikTok
      </a>
    </div>
  </div>

  <small>
    © {new Date().getFullYear()} PURE STYLE. All rights reserved.
  </small>
</footer>
      </div>
    );
}

export default App;