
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
import Checkout from "./pages/Checkout";
import OrderConfirmation from "./pages/OrderConfirmation";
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
    const detail = data.detail || data.message || "Something went wrong.";
    throw new Error(
      typeof detail === "object" ? JSON.stringify(detail) : detail
    );
  }

  return data;
}

function readSavedCart() {
  try {
    const saved = localStorage.getItem("pure_style_cart");
    const parsed = saved ? JSON.parse(saved) : [];

    if (!Array.isArray(parsed)) return [];

    return parsed.map((item) => {
      const clothingId = item.clothing_id ?? item.id;
      const variantId = item.variant_id ?? null;
      const selectedSize = item.selected_size ?? null;

      return {
        ...item,
        clothing_id: clothingId,
        variant_id: variantId,
        selected_size: selectedSize,
        cartKey:
          item.cartKey ??
          `${clothingId}-${variantId ?? selectedSize ?? "default"}`,
      };
    });
  } catch {
    return [];
  }
}

function CartPage({ cart, updateCartQuantity, removeFromCart, navigate }) {
  const total = cart.reduce(
    (sum, item) => sum + Number(item.price) * item.cartQuantity,
    0
  );

  return (
    <section className="cart-section">
      <div className="section-heading">
        <span className="eyebrow">YOUR SELECTED PIECES</span>
        <h2>Shopping Cart</h2>
        <p>Review your selections before checkout.</p>
      </div>

      {cart.length === 0 ? (
        <div className="content-card cart-empty">
          <h3>Your cart is waiting for something special.</h3>
          <p>You haven't added any pieces yet.</p>
          <Link to="/shop" className="form-button">
            Explore Collection
          </Link>
        </div>
      ) : (
        <div className="cart-layout">
          <div className="cart-items">
            {cart.map((item) => (
              <article
                className="content-card cart-item"
                key={item.cartKey}
              >
                <div className="cart-item-details">
                  <h3>{item.name}</h3>

                  {item.brand && <p>{item.brand}</p>}

                  <strong>{formatPrice(item.price)}</strong>

                  {item.selected_size && (
                    <p>
                      <strong>Size:</strong> {item.selected_size}
                    </p>
                  )}

                  <p>{item.quantity} available in stock</p>
                </div>

                <div className="cart-item-actions">
                  <div className="quantity-control">
                    <button
                      type="button"
                      aria-label={`Decrease ${item.name} quantity`}
                      disabled={item.cartQuantity <= 1}
                      onClick={() =>
                        updateCartQuantity(
                          item.cartKey,
                          item.cartQuantity - 1
                        )
                      }
                    >
                      −
                    </button>

                    <span>{item.cartQuantity}</span>

                    <button
                      type="button"
                      aria-label={`Increase ${item.name} quantity`}
                      disabled={item.cartQuantity >= item.quantity}
                      onClick={() =>
                        updateCartQuantity(
                          item.cartKey,
                          item.cartQuantity + 1
                        )
                      }
                    >
                      +
                    </button>
                  </div>

                  <button
                    type="button"
                    className="remove-cart-item"
                    onClick={() => removeFromCart(item.cartKey)}
                  >
                    Remove
                  </button>
                </div>

                <p className="cart-subtotal">
                  Subtotal:{" "}
                  <strong>
                    {formatPrice(Number(item.price) * item.cartQuantity)}
                  </strong>
                </p>
              </article>
            ))}
          </div>

          <aside className="content-card cart-summary">
            <span className="eyebrow">ORDER SUMMARY</span>
            <h3>Your Total</h3>

            <div className="cart-summary-row">
              <span>Items</span>
              <span>
                {cart.reduce((sum, item) => sum + item.cartQuantity, 0)}
              </span>
            </div>

            <div className="cart-summary-row cart-total">
              <strong>Total</strong>
              <strong>{formatPrice(total)}</strong>
            </div>

            <button
              type="button"
              className="form-button"
              onClick={() => navigate("/checkout")}
            >
              Proceed to Checkout
            </button>

            <Link to="/shop" className="continue-shopping">
              Continue Shopping
            </Link>
          </aside>
        </div>
      )}
    </section>
  );
}


function App() {
  const navigate = useNavigate();
  const location = useLocation();

  const [clothes, setClothes] = useState([]);
  const [user, setUser] = useState(null);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(true);

  const [cart, setCart] = useState(readSavedCart);

  const [loginForm, setLoginForm] = useState({
    email: "",
    password: "",
  });

  const [registerForm, setRegisterForm] = useState({
    name: "",
    phone: "",
    email: "",
    password: "",
  });

  const [requestForm, setRequestForm] = useState({
    item_name: "",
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

  const cartCount = cart.reduce(
    (sum, item) => sum + item.cartQuantity,
    0
  );

  useEffect(() => {
    localStorage.setItem("pure_style_cart", JSON.stringify(cart));
  }, [cart]);

 
function addToCart(product) {
  const clothingId = product.clothing_id ?? product.id;
  const variants = Array.isArray(product.variants)
    ? product.variants
    : [];

  const hasVariants = variants.length > 0;
  const variantId = product.variant_id ?? null;

  if (!clothingId) {
    setMessage("Unable to add this item to your cart.");
    return;
  }

  if (hasVariants && !variantId) {
    setMessage("Please select a size first.");
    return;
  }

  const variant = hasVariants
    ? variants.find(
        (item) =>
          Number(item.variant_id) === Number(variantId) &&
          item.is_active !== false
      )
    : null;

  if (hasVariants && !variant) {
    setMessage("The selected size is unavailable.");
    return;
  }

  const selectedSize = variant?.size ?? product.size ?? null;
  const stock = Number(
    variant ? variant.quantity : product.quantity
  );

  if (!Number.isInteger(stock) || stock <= 0) {
    setMessage("This item is currently out of stock.");
    return;
  }

  const cartKey = `${clothingId}-${variantId ?? "default"}`;

  const existing = cart.find(
    (item) => item.cartKey === cartKey
  );

  if (existing && existing.cartQuantity >= stock) {
    setMessage("You have reached the available stock for this size.");
    return;
  }

  if (existing) {
    setCart((currentCart) =>
      currentCart.map((item) =>
        item.cartKey === cartKey
          ? {
              ...item,
              quantity: stock,
              cartQuantity: item.cartQuantity + 1,
            }
          : item
      )
    );
  } else {
    setCart((currentCart) => [
      ...currentCart,
      {
        ...product,
        clothing_id: clothingId,
        variant_id: variantId,
        selected_size: selectedSize,
        quantity: stock,
        cartKey,
        cartQuantity: 1,
      },
    ]);
  }

  setMessage(`${product.name || "Item"} added to your bag.`);
}


function updateCartQuantity(cartKey, newQuantity) {
  if (!Number.isInteger(newQuantity) || newQuantity < 1) return;

  const cartItem = cart.find((item) => item.cartKey === cartKey);
  if (!cartItem) return;

  const product = clothes.find(
    (item) =>
      Number(item.clothing_id ?? item.id) === Number(cartItem.clothing_id)
  );

  if (!product) {
    setMessage("Product could not be found.");
    return;
  }

  const hasVariants =
    Array.isArray(product.variants) && product.variants.length > 0;

  const variant = cartItem.variant_id
    ? (product.variants || []).find(
        (item) =>
          Number(item.variant_id) === Number(cartItem.variant_id) &&
          item.is_active !== false
      )
    : null;

  const stock = cartItem.variant_id
    ? Number(variant?.quantity ?? 0)
    : hasVariants
      ? 0
      : Number(product.quantity ?? 0);

  if (newQuantity > stock) {
    setMessage(`Only ${stock} of this size are currently available.`);
    return;
  }

  setCart((currentCart) =>
    currentCart.map((item) =>
      item.cartKey === cartKey
        ? { ...item, cartQuantity: newQuantity, quantity: stock }
        : item
    )
  );

  setMessage("Cart quantity updated.");
}

function removeFromCart(cartKey) {
  setCart((currentCart) =>
    currentCart.filter((item) => item.cartKey !== cartKey)
  );

  setMessage("Item removed from your bag.");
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

async function loadClothes() {
  try {
    setLoading(true);

    const data = await apiRequest(`${API_BASE_URL}/clothes`);

    setClothes(Array.isArray(data) ? data : []);
  } catch (error) {
    setMessage(`Unable to load products: ${error.message}`);
  } finally {
    setLoading(false);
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
        navigate(location.state.returnTo, { replace: true });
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

      setMessage("Account created successfully! Please log in.");

      setRegisterForm({
        name: "",
        phone: "",
        email: "",
        password: "",
      });
    } catch (error) {
      setMessage(error.message);
    }
  }

  function handleLogout() {
    sessionStorage.removeItem("access_token");
    setUser(null);
    setMessage("You have logged out.");
  }

async function handleCheckout(checkoutData) {
  const token = getToken();

  const response = await fetch(`${API_BASE_URL}/orders/checkout`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...(token ? getAuthHeaders() : {}),
    },
    body: JSON.stringify(checkoutData),
  });

  const result = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(
      result.detail || "Your order could not be placed. Please try again."
    );
  }

  // Save guest tracking details for this browser session.
  if (result.guest_tracking_token) {
    sessionStorage.setItem(
      "pure_style_guest_tracking_token",
      result.guest_tracking_token
    );

    sessionStorage.setItem(
      "pure_style_guest_order_id",
      String(result.order_id)
    );
  }

  // Clear the cart only after the backend confirms the order.
  setCart([]);
  localStorage.removeItem("pure_style_cart");

  // Show the correct payment message.
  const confirmationMessage =
    result.checkout_message ||
    (result.payment_method === "M-Pesa"
      ? `Order #${result.order_id} created. Check your phone for the M-Pesa payment prompt. Your payment is awaiting confirmation.`
      : `Order #${result.order_id} placed successfully! Payment is due on delivery.`);

  setMessage(confirmationMessage);

  // Display the order confirmation.
  navigate("/order-confirmation", {
    replace: true,
    state: { order: result },
  });

  // Refresh products and, for registered customers, their order history.
  try {
    await loadClothes();

    if (token) {
      await loadCustomerOrders();
    }
  } catch (error) {
    console.error("Could not refresh store information:", error);
  }

  return result;
}

  async function startOrder(clothingId) {
    if (!user) {
      setMessage("Please log in to place your order.");
      navigate("/account", { state: { returnTo: "/shop" } });
      return;
    }

    if (!isCustomer) {
      setMessage("Customer accounts are required to place orders.");
      return;
    }

    const quantity = Number(
      window.prompt("How many items would you like to order?", "1")
    );

    if (!Number.isInteger(quantity) || quantity < 1) return;

    try {
      await apiRequest(`${API_BASE_URL}/customers/me`);

      if (
        !window.confirm(
          "Payment method: Cash on Delivery.\n\nYou will pay when your order is delivered. Would you like to continue?"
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
        body: JSON.stringify({ clothing_id: clothingId, quantity }),
      });

      setMessage(`Order #${order.order_id} placed successfully!`);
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
      if (!user || !isCustomer) {
        throw new Error("Please log in with your customer account.");
      }

      const customer = await apiRequest(`${API_BASE_URL}/customers/me`);

      await apiRequest(REQUESTS_URL, {
        method: "POST",
        body: JSON.stringify({
          ...requestForm,
          customer_name: customer.name,
          customer_phone: customer.phone,
          quantity: Number(requestForm.quantity),
        }),
      });

      setMessage("Your item request has been submitted!");

      setRequestForm({
        item_name: "",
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
    <Link to="/#new-arrivals">New Arrivals</Link>
    <Link to="/shop">Collection</Link>
    <Link to="/cart">Bag ({cartCount})</Link>
    <Link to="/account">My Account</Link>
    {isAdmin && <Link to="/admin">Admin</Link>}
  </nav>

  <Link className="nav-button" to="/shop">
    Explore Styles ↗
  </Link>
</header>

      <main>
        <Routes>
        <Route
  path="/"
  element={
    <Home
      clothes={clothes}
      loading={loading}
      onAddToCart={addToCart}
      message={message}
    />
  }
/>

          <Route
            path="/shop"
            element={
             <Shop
  clothes={clothes}
  loading={loading}
  onAddToCart={addToCart}
  message={message}
/>

            }
          />

          <Route
            path="/cart"
            element={
              <CartPage
                cart={cart}
                updateCartQuantity={updateCartQuantity}
                removeFromCart={removeFromCart}
                navigate={navigate}
              />
            }
          />
<Route
  path="/checkout"
  element={
    <Checkout
      cart={cart}
      user={user}
      onPlaceOrder={handleCheckout}
      message={message}
    />
  }
/>
<Route
  path="/order-confirmation"
  element={<OrderConfirmation />}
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
            <a href="https://wa.me/254748588451" target="_blank" rel="noopener noreferrer">WhatsApp</a>
            <a href="https://x.com/RITAlove" target="_blank" rel="noopener noreferrer">X (Twitter)</a>
            <a href="https://instagram.com/RITAlove" target="_blank" rel="noopener noreferrer">Instagram</a>
            <a href="https://www.tiktok.com/@RITAlove" target="_blank" rel="noopener noreferrer">TikTok</a>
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
