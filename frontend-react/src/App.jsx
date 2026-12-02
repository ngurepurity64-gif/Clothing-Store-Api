
import { useEffect, useState } from "react";
import ClothingItem from "./ClothingItem";
import "./App.css";

const API_BASE_URL = "https://pure-style-api.onrender.com";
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
    throw new Error(data.detail || data.message || "Something went wrong.");
  }

  return data;
}

function App() {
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

  useEffect(() => {
    loadClothes();
    loadCurrentUser();
  }, []);

  useEffect(() => {
    if (isAdmin) loadAdminData();
  }, [isAdmin]);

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
      setMessage("Please log in before placing an order.");
      document.getElementById("account")?.scrollIntoView({
        behavior: "smooth",
      });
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
      let customer;

      try {
        customer = await apiRequest(`${API_BASE_URL}/customers/me`);
      } catch (error) {
        if (!error.message.includes("404")) throw error;

        const name = window.prompt("Enter your full name:");
        const phone = window.prompt("Enter your phone number:");

        if (!name || !phone) return;

        customer = await apiRequest(`${API_BASE_URL}/customers`, {
          method: "POST",
          body: JSON.stringify({ name, phone }),
        });
      }

      const order = await apiRequest(`${API_BASE_URL}/orders`, {
        method: "POST",
        body: JSON.stringify({ customer_id: customer.customer_id }),
      });

      await apiRequest(`${API_BASE_URL}/orders/${order.order_id}/items`, {
        method: "POST",
        body: JSON.stringify({
          clothing_id: clothingId,
          quantity,
        }),
      });

      setMessage("Your order has been placed successfully!");
      await loadClothes();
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

  return (
    <div className="store">
      <div className="announcement-bar">
        <div className="announcement-track">
          <span>
            WELCOME TO PURE STYLE ✦ DISCOVER YOUR STYLE ✦
            WELCOME TO PURE STYLE ✦ DISCOVER YOUR STYLE ✦
          </span>
          <span aria-hidden="true">
            WELCOME TO PURE STYLE ✦ DISCOVER YOUR STYLE ✦
            WELCOME TO PURE STYLE ✦ DISCOVER YOUR STYLE ✦
          </span>
        </div>
      </div>

      <header className="header">
        <a className="brand-name" href="#home">
          PURE <span>STYLE</span>
        </a>

        <nav>
          <a href="#home">Home</a>
          <a href="#collection">Collection</a>
          {isAdmin && <a href="#add-item">Add Item</a>}
         {isCustomer && <a href="#request-item">Request an Item</a>}
          {isAdmin && (
            <>
              <a href="#manage-item-requests">Requests</a>
              <a href="#manage-customers">Customers</a>
              <a href="#manage-orders">Orders</a>
            </>
          )}
          <a href="#about">About</a>
          <a href="#contact">Contact</a>
        </nav>

        <a className="nav-button" href="#collection">
          Explore Styles
        </a>
      </header>

      <main>
        <section className="welcome-section" id="home">
          <div className="hero-copy">
            <span className="eyebrow">THE ART OF EVERYDAY STYLE</span>
            <h1>
              Discover
              <br />
              Your <span>Style.</span>
            </h1>
            <p>
              Discover fashion that speaks your language. Explore timeless
              pieces, modern essentials and styles made for you.
            </p>
            <a className="hero-button" href="#collection">
              Explore Collection →
            </a>
          </div>

          <div className="hero-visual">
            <img
              src="/images/urban-fashion.png"
              alt="PURE STYLE fashion collection"
              className="hero-image"
            />
            <div className="hero-image-shade" />
            <div className="hero-image-caption">
              <span>PURE STYLE COLLECTION</span>
              <strong>Confidence in every detail.</strong>
            </div>
            <div className="hero-stamp">PS</div>
          </div>

          <div className="hero-bottom-label">
            MODERN FASHION · TIMELESS CONFIDENCE
          </div>
        </section>

        <section className="brand-highlights">
          <div>✦ Curated Styles</div>
          <div>✦ Everyday Confidence</div>
          <div>✦ Made for Your Moments</div>
        </section>

        <section className="featured-section">
          <div className="section-heading">
            <span className="eyebrow">FIND YOUR LOOK</span>
            <h2>Style for Every Mood</h2>
            <p>Explore the pieces that make every outfit feel special.</p>
          </div>

          <div className="featured-grid">
            <article className="featured-card">
              <img src="/images/featured-everyday.jpg" alt="Everyday fashion" />
              <div>
                <span>01 / THE ESSENTIALS</span>
                <h3>Everyday Classics</h3>
                <a href="#collection">Explore Collection →</a>
              </div>
            </article>

            <article className="featured-card">
              <img src="/images/featured-denim.jpg" alt="Denim fashion" />
              <div>
                <span>02 / STRUCTURED STYLE</span>
                <h3>Street & Structure</h3>
                <a href="#collection">Explore Collection →</a>
              </div>
            </article>

            <article className="featured-card">
              <img src="/images/featured-hoodie.jpg" alt="Relaxed fashion" />
              <div>
                <span>03 / EASY COMFORT</span>
                <h3>Relaxed Statements</h3>
                <a href="#collection">Explore Collection →</a>
              </div>
            </article>
          </div>
        </section>

        <section className="collection-section" id="collection">
          <div className="section-heading">
            <span className="eyebrow">THE PURE STYLE EDIT</span>
            <h2>Our Collection</h2>
            <p>Find your next favourite piece.</p>
          </div>

          {loading ? (
            <p className="inventory-status">Loading our collection...</p>
          ) : clothes.length === 0 ? (
            <p className="inventory-empty">
              No clothing items are available right now.
            </p>
          ) : (
            <div className="inventory-product-grid">
              {clothes.map((item) => (
                <ClothingItem
                  key={item.clothing_id ?? item.id}
                  item={item}
                  onOrder={startOrder}
                />
              ))}
            </div>
          )}
        </section>

        <section className="account-section" id="account">
          <div className="section-heading">
            <span className="eyebrow">YOUR PURE STYLE ACCOUNT</span>
            <h2>Welcome to Your Space</h2>
            <p>Sign in or create an account to enjoy your shopping experience.</p>
          </div>

          {user ? (
            <div className="content-card account-status">
              <h3>Welcome back!</h3>
              <p>{user.email}</p>
              <p>Account type: {user.role}</p>
              <button className="form-button" onClick={handleLogout}>
                Log Out
              </button>
            </div>
          ) : (
            <div className="account-grid">
              <form className="content-card" onSubmit={handleLogin}>
                <h3>Login</h3>
                <label>Email Address</label>
                <input
                  type="email"
                  required
                  value={loginForm.email}
                  onChange={(event) =>
                    setLoginForm({ ...loginForm, email: event.target.value })
                  }
                  placeholder="Enter your email"
                />
                <label>Password</label>
                <div className="password-input-wrapper">
                  <input
                    type={showLoginPassword ? "text" : "password"}
                    required
                    value={loginForm.password}
                    onChange={(event) =>
                      setLoginForm({
                        ...loginForm,
                        password: event.target.value,
                      })
                    }
                    placeholder="Enter your password"
                  />
                  <button
                    type="button"
                    className="toggle-password"
                    onClick={() => setShowLoginPassword(!showLoginPassword)}
                  >
                    {showLoginPassword ? "Hide" : "Show"}
                  </button>
                </div>
                <button className="form-button" type="submit">
                  Login
                </button>
              </form>

              <form className="content-card" onSubmit={handleRegister}>
                <h3>Create Account</h3>
                <label>Email Address</label>
                <input
                  type="email"
                  required
                  value={registerForm.email}
                  onChange={(event) =>
                    setRegisterForm({
                      ...registerForm,
                      email: event.target.value,
                    })
                  }
                  placeholder="Enter your email"
                />
                <label>Password</label>
                <div className="password-input-wrapper">
                  <input
                    type={showRegisterPassword ? "text" : "password"}
                    required
                    minLength="8"
                    value={registerForm.password}
                    onChange={(event) =>
                      setRegisterForm({
                        ...registerForm,
                        password: event.target.value,
                      })
                    }
                    placeholder="Create a password"
                  />
                  <button
                    type="button"
                    className="toggle-password"
                    onClick={() =>
                      setShowRegisterPassword(!showRegisterPassword)
                    }
                  >
                    {showRegisterPassword ? "Hide" : "Show"}
                  </button>
                </div>
                <button className="form-button" type="submit">
                  Create Account
                </button>
              </form>
            </div>
          )}

          {message && <p className="status-message">{message}</p>}
        </section>

        {isAdmin && (
          <>
            <section className="admin-section" id="add-item">
              <div className="section-heading">
                <span className="eyebrow">ADMINISTRATION</span>
                <h2>Add New Clothing</h2>
              </div>

              <form className="content-card admin-form" onSubmit={handleAddItem}>
                {Object.keys(addItemForm).map((field) => (
                  <label key={field}>
                    {field.charAt(0).toUpperCase() + field.slice(1)}
                    <input
                      required
                      type={
                        field === "quantity" || field === "price"
                          ? "number"
                          : "text"
                      }
                      min={
                        field === "quantity" || field === "price" ? "0" : undefined
                      }
                      value={addItemForm[field]}
                      onChange={(event) =>
                        setAddItemForm({
                          ...addItemForm,
                          [field]: event.target.value,
                        })
                      }
                    />
                  </label>
                ))}
                <button className="form-button" type="submit">
                  Add Item
                </button>
              </form>
            </section>

            <section className="admin-section" id="manage-item-requests">
              <div className="section-heading">
                <span className="eyebrow">CUSTOMER SUGGESTIONS</span>
                <h2>Manage Item Requests</h2>
              </div>

              <div className="table-container">
                <table>
                  <thead>
                    <tr>
                      <th>Item</th>
                      <th>Description</th>
                      <th>Status</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {requests.map((request) => (
                      <tr key={request.request_id}>
                        <td>{request.item_name}</td>
                        <td>{request.description}</td>
                        <td>{request.status}</td>
                        <td>
                          <select
  value={request.status || "Pending"}
  onChange={(event) =>
    updateRequestStatus(
      request.request_id,
      event.target.value
    )
  }
>
  <option value="Pending">Pending</option>
  <option value="Accepted">Accepted</option>
  <option value="Rejected">Rejected</option>
</select>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>

            <section className="admin-section" id="manage-customers">
              <div className="section-heading">
                <span className="eyebrow">CUSTOMER RELATIONSHIPS</span>
                <h2>Manage Customers</h2>
              </div>

              <div className="table-container">
                <table>
                  <thead>
                    <tr>
                      <th>Name</th>
                      <th>Email</th>
                      <th>Phone</th>
                    </tr>
                  </thead>
                  <tbody>
                    {customers.map((customer) => (
                      <tr key={customer.customer_id}>
                        <td>{customer.name}</td>
                        <td>{customer.email}</td>
                        <td>{customer.phone}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>

            <section className="admin-section" id="manage-orders">
              <div className="section-heading">
                <span className="eyebrow">STORE ACTIVITY</span>
                <h2>Manage Orders</h2>
              </div>

              <div className="table-container">
                <table>
                  <thead>
                    <tr>
                      <th>Order ID</th>
                      <th>Customer</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {orders.map((order) => (
                      <tr key={order.order_id}>
                        <td>#{order.order_id}</td>
                        <td>{order.customer_id}</td>
                        <td>{order.status}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          </>
        )}

      {isCustomer && (
  <section className="request-section" id="request-item">
          <div className="section-heading">
            <span className="eyebrow">WE WANT TO HEAR FROM YOU</span>
            <h2>Request an Item</h2>
            <p>Tell us what you'd love to see in our collection.</p>
          </div>

          <form className="content-card request-form" onSubmit={handleItemRequest}>
           
<label>Item Name</label>
<input
  required
  value={requestForm.item_name}
  onChange={(event) =>
    setRequestForm({
      ...requestForm,
      item_name: event.target.value,
    })
  }
  placeholder="What are you looking for?"
/>

<label>Your Name</label>
<input
  required
  value={requestForm.customer_name}
  onChange={(event) =>
    setRequestForm({
      ...requestForm,
      customer_name: event.target.value,
    })
  }
  placeholder="Enter your name"
/>

<label>Phone Number</label>
<input
  required
  type="tel"
  value={requestForm.customer_phone}
  onChange={(event) =>
    setRequestForm({
      ...requestForm,
      customer_phone: event.target.value,
    })
  }
  placeholder="Enter your phone number"
/>

<label>Quantity</label>
<input
  required
  type="number"
  min="1"
  value={requestForm.quantity}
  onChange={(event) =>
    setRequestForm({
      ...requestForm,
      quantity: Number(event.target.value),
    })
  }
/>

<label>Description</label>
<textarea
  value={requestForm.description}
  onChange={(event) =>
    setRequestForm({
      ...requestForm,
      description: event.target.value,
    })
  }
  placeholder="Tell us more about the item..."
/>

<button className="form-button" type="submit">
  Submit Request
</button>

          </form>
        </section>
)}
        <section className="about-section" id="about">
          <span className="eyebrow">OUR STORY</span>
          <h2>Style That Feels Like You.</h2>
          <p>
            PURE STYLE celebrates individuality through fashion. We bring
            together modern pieces, everyday essentials and timeless style
            to help you express yourself with confidence.
          </p>
        </section>

        <section className="contact-section" id="contact">
          <span className="eyebrow">LET'S CONNECT</span>
          <h2>Stay in Style</h2>
          <p>Thank you for being part of the PURE STYLE experience.</p>
          <a href="mailto:hello@purestyle.com">Contact PURE STYLE</a>
        </section>
      </main>

      <footer className="footer">
        <a className="brand-name" href="#home">
          PURE <span>STYLE</span>
        </a>
        <p>Discover Your Style. Express Your Confidence.</p>
        <small>© {new Date().getFullYear()} PURE STYLE. All rights reserved.</small>
      </footer>
    </div>
  );
}

export default App;
