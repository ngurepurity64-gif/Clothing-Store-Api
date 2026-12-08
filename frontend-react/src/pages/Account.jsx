import Admin from "./Admin";
import { Link } from "react-router-dom";

function Account({
  user,
  orders = [],
  clothes = [],
  isAdmin,
  adminProps,
  loginForm,
  setLoginForm,
  registerForm,
  setRegisterForm,
  handleLogin,
  handleRegister,
  handleLogout,
  showLoginPassword,
  setShowLoginPassword,
  showRegisterPassword,
  setShowRegisterPassword,
  message,
  isCustomer,
  requestForm,
  setRequestForm,
  handleItemRequest,
}) {
  return (
    <>
      <section className="account-section" id="account">
        <div className="section-heading">
          <span className="eyebrow">YOUR PURE STYLE ACCOUNT</span>
          <h2>Welcome to Your Space</h2>
          <p>Sign in or create an account to enjoy your shopping experience.</p>
        </div>

        {user ? (
          <>
            {/* Account Information */}
            <div className="content-card account-status">
              <h3>Welcome back!</h3>
              <p>{user.email}</p>
              <p>Account type: {user.role}</p>

              <button className="form-button" onClick={handleLogout}>
                Log Out
              </button>
            </div>

            {/* Customer Order History */}
            {isCustomer && (
              <section className="orders-section">
                <div className="section-heading">
                  <span className="eyebrow">YOUR SHOPPING HISTORY</span>
                  <h2>My Orders</h2>
                  <p>Keep track of the pieces you've ordered.</p>
                </div>

                {orders.length === 0 ? (
                  <div className="content-card">
                    <p>You haven't placed any orders yet.</p>

                    <Link to="/shop" className="form-button">
                      Explore Collection
                    </Link>
                  </div>
                ) : (
                  <div className="orders-list">
                    {orders.map((order) => (
                      <div className="content-card" key={order.order_id}>
                        <h3>Order #{order.order_id}</h3>

                        <p>
                          <strong>Order Date:</strong> {order.order_date}
                        </p>

                        <p>
                          <strong>Payment Method:</strong>{" "}
                          {order.payment_method || "Cash on Delivery"}
                        </p>

                        <p>
                          <strong>Payment Status:</strong>{" "}
                          {order.payment_status || "Unpaid"}
                        </p>

<p>
  <strong>Payment Confirmed At:</strong>{" "}
  {order.payment_confirmed_at
    ? new Intl.DateTimeFormat("en-KE", {
        dateStyle: "medium",
        timeStyle: "short",
        timeZone: "Africa/Nairobi",
      }).format(new Date(order.payment_confirmed_at))
    : "Awaiting payment confirmation"}
</p>

                        <p>
                          <strong>Payment Information:</strong> Please pay when
                          your order is delivered.
                        </p>

                        {order.items?.map((item) => {
                          const clothing = clothes.find(
                            (product) =>
                              (product.clothing_id ?? product.id) ===
                              item.clothing_id,
                          );

                          return (
                            <div key={item.order_item_id}>
                              <p>
                                <strong>Item:</strong>{" "}
                                {clothing?.name ||
                                  `Clothing item #${item.clothing_id}`}
                              </p>

                              <p>
                                <strong>Quantity:</strong> {item.quantity}
                              </p>

                              <p>
                                <strong>Unit Price:</strong> KSh{" "}
                                {Number(item.unit_price).toLocaleString(
                                  "en-KE",
                                )}
                              </p>

                              <p>
                                <strong>Subtotal:</strong> KSh{" "}
                                {(
                                  Number(item.unit_price) * item.quantity
                                ).toLocaleString("en-KE")}
                              </p>
                            </div>
                          );
                        })}
                      </div>
                    ))}
                  </div>
                )}
              </section>
            )}

            {/* Administrator Dashboard */}
            {isAdmin && <Admin {...adminProps} />}
          </>
        ) : (
          /* Login and Registration */
          <div className="account-grid">
            <form className="content-card" onSubmit={handleLogin}>
              <h3>Login</h3>

              <label>Email Address</label>
              <input
                type="email"
                required
                value={loginForm.email}
                onChange={(event) =>
                  setLoginForm({
                    ...loginForm,
                    email: event.target.value,
                  })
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
                  onClick={() => setShowRegisterPassword(!showRegisterPassword)}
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

        {message && (
          <p className="status-message" role="status">
            {message}
          </p>
        )}
      </section>

      {/* Customer Item Request */}
      {isCustomer && user && (
        <section className="request-section" id="request-item">
          <div className="section-heading">
            <span className="eyebrow">WE WANT TO HEAR FROM YOU</span>
            <h2>Request an Item</h2>
            <p>Tell us what you'd love to see in our collection.</p>
          </div>

          <form
            className="content-card request-form"
            onSubmit={handleItemRequest}
          >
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
    </>
  );
}

export default Account;
