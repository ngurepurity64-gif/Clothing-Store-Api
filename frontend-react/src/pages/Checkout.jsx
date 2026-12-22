
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

function formatPrice(value) {
  return `KSh ${Number(value || 0).toLocaleString("en-KE")}`;
}

function Checkout({ cart, user, onPlaceOrder, message }) {
  const navigate = useNavigate();

  const [delivery, setDelivery] = useState({
    recipient_name: "",
    delivery_phone: "",
    delivery_county: "",
    delivery_town: "",
    delivery_address: "",
    delivery_instructions: "",
  });

  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const total = cart.reduce(
    (sum, item) =>
      sum + Number(item.price) * Number(item.cartQuantity),
    0
  );

  const itemCount = cart.reduce(
    (sum, item) => sum + Number(item.cartQuantity),
    0
  );

  function handleChange(event) {
    const { name, value } = event.target;

    setDelivery((current) => ({
      ...current,
      [name]: value,
    }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");

    if (!user) {
      navigate("/account", {
        state: { returnTo: "/checkout" },
      });
      return;
    }

    if (user.role !== "customer") {
      setError("Only customer accounts can place orders.");
      return;
    }

    if (cart.length === 0) {
      setError("Your shopping cart is empty.");
      return;
    }

    setSubmitting(true);

    try {
      await onPlaceOrder({
        ...delivery,
      items: cart.map((item) => ({
  clothing_id: item.clothing_id,
  quantity: item.cartQuantity,
  variant_id: item.variant_id ?? null,
  selected_size: item.selected_size ?? null,
})),
      });
    } catch (err) {
      setError(err.message || "Unable to complete your order.");
    } finally {
      setSubmitting(false);
    }
  }

  if (!cart.length) {
    return (
      <section className="checkout-section">
        <div className="content-card cart-empty">
          <h2>Your cart is empty</h2>
          <p>Add some beautiful pieces before proceeding to checkout.</p>
          <Link to="/shop" className="form-button">
            Explore Collection
          </Link>
        </div>
      </section>
    );
  }

  if (!user) {
    return (
      <section className="checkout-section">
        <div className="content-card checkout-login">
          <span className="eyebrow">ALMOST THERE</span>
          <h2>Login to complete your order</h2>
          <p>
            You can browse and add products to your cart as a guest.
            Please log in with your customer account to place your order.
          </p>
          <button
            type="button"
            className="form-button"
            onClick={() =>
              navigate("/account", {
                state: { returnTo: "/checkout" },
              })
            }
          >
            Login to Continue
          </button>
        </div>
      </section>
    );
  }

  return (
    <section className="checkout-section">
      <div className="section-heading">
        <span className="eyebrow">PURE STYLE</span>
        <h2>Secure Checkout</h2>
        <p>Complete your delivery details and review your order.</p>
      </div>

      {(error || message) && (
        <div className="checkout-message" role="alert">
          {error || message}
        </div>
      )}

      <div className="checkout-layout">
        <form className="content-card checkout-form" onSubmit={handleSubmit}>
          <div className="checkout-form-heading">
            <span className="eyebrow">DELIVERY INFORMATION</span>
            <h3>Where should we deliver?</h3>
          </div>

          <div className="checkout-fields">
            <label>
              Recipient's Full Name
              <input
                type="text"
                name="recipient_name"
                value={delivery.recipient_name}
                onChange={handleChange}
                minLength={2}
                maxLength={100}
                placeholder="Enter recipient's name"
                autoComplete="name"
                required
              />
            </label>

            <label>
              Delivery Phone Number
              <input
                type="tel"
                name="delivery_phone"
                value={delivery.delivery_phone}
                onChange={handleChange}
                minLength={7}
                maxLength={20}
                placeholder="e.g. 0712345678"
                autoComplete="tel"
                required
              />
            </label>

            <label>
              County
              <input
                type="text"
                name="delivery_county"
                value={delivery.delivery_county}
                onChange={handleChange}
                minLength={2}
                maxLength={100}
                placeholder="e.g. Nairobi"
                required
              />
            </label>

            <label>
              Town / Area
              <input
                type="text"
                name="delivery_town"
                value={delivery.delivery_town}
                onChange={handleChange}
                minLength={2}
                maxLength={100}
                placeholder="e.g. Westlands"
                required
              />
            </label>

            <label className="checkout-full-width">
              Delivery Address
              <textarea
                name="delivery_address"
                value={delivery.delivery_address}
                onChange={handleChange}
                minLength={3}
                maxLength={255}
                placeholder="Enter building, street, estate or landmark"
                rows={3}
                required
              />
            </label>

            <label className="checkout-full-width">
              Additional Delivery Instructions
              <textarea
                name="delivery_instructions"
                value={delivery.delivery_instructions}
                onChange={handleChange}
                maxLength={500}
                placeholder="Optional instructions for the delivery team"
                rows={3}
              />
            </label>
          </div>

          <div className="checkout-payment">
            <span className="eyebrow">PAYMENT METHOD</span>
            <div className="payment-method-card">
              <div>
                <strong>Cash on Delivery</strong>
                <p>Pay when your order is delivered.</p>
              </div>
              <span className="payment-check">✓</span>
            </div>
          </div>

          <button
            type="submit"
            className="form-button checkout-submit"
            disabled={submitting || user.role !== "customer"}
          >
            {submitting ? "Placing Order..." : "Confirm Order"}
          </button>

          <p className="checkout-note">
            Your order will be submitted using the delivery information above.
          </p>
        </form>

        <aside className="content-card checkout-summary">
          <span className="eyebrow">YOUR PURCHASE</span>
          <h3>Order Summary</h3>

          <div className="checkout-products">
            {cart.map((item) => 
 <div
  className="checkout-product"
  key={`${item.clothing_id}-${item.variant_id ?? item.selected_size ?? "default"}`}
>
  <div>
    <strong>{item.name}</strong>

    {item.selected_size && (
      <p>Size: {item.selected_size}</p>
    )}

    <p>Quantity: {item.cartQuantity}</p>
  </div>

  <strong>
    {formatPrice(
      Number(item.price) * item.cartQuantity
    )}
  </strong>
</div>
            )}
            </div>
         
          <div className="cart-summary-row">
            <span>Total items</span>
            <span>{itemCount}</span>
          </div>

          <div className="cart-summary-row">
            <span>Payment</span>
            <span>Cash on Delivery</span>
          </div>

          <div className="cart-summary-row cart-total">
            <strong>Order Total</strong>
            <strong>{formatPrice(total)}</strong>
          </div>

          <Link to="/cart" className="continue-shopping">
            Return to Cart
          </Link>
        </aside>
      </div>
    </section>
  );
}

export default Checkout;
