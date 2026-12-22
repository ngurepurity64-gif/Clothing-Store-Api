
import { useState } from "react";
import { Link } from "react-router-dom";

function formatPrice(value) {
  return `KSh ${Number(value || 0).toLocaleString("en-KE")}`;
}

function normalizeKenyanPhone(value) {
  let phone = value.trim().replace(/[\s-]/g, "");

  if (phone.startsWith("+")) {
    phone = phone.slice(1);
  }

  if (phone.startsWith("0") && phone.length === 10) {
    phone = `254${phone.slice(1)}`;
  }

  return phone;
}

function isValidKenyanPhone(phone) {
  return /^254[17]\d{8}$/.test(phone);
}

function Checkout({ cart, user, onPlaceOrder, message }) {
  const [delivery, setDelivery] = useState({
    recipient_name: "",
    delivery_phone: "",
    delivery_county: "",
    delivery_town: "",
    delivery_address: "",
    delivery_instructions: "",
  });

  const [paymentMethod, setPaymentMethod] = useState("Cash on Delivery");
  const [mpesaPhone, setMpesaPhone] = useState("");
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

    if (user && user.role !== "customer") {
      setError("Only customer accounts can place orders.");
      return;
    }

    if (!cart.length) {
      setError("Your shopping cart is empty.");
      return;
    }

    let normalizedMpesaPhone = null;

    if (paymentMethod === "M-Pesa") {
      normalizedMpesaPhone = normalizeKenyanPhone(mpesaPhone);

      if (!isValidKenyanPhone(normalizedMpesaPhone)) {
        setError(
          "Enter a valid Kenyan M-Pesa number, for example 0712345678."
        );
        return;
      }

      if (total < 1 || !Number.isInteger(total)) {
        setError(
          "M-Pesa payments require a total of at least KSh 1 in whole shillings."
        );
        return;
      }
    }

    setSubmitting(true);

    try {
      await onPlaceOrder({
        ...delivery,
        payment_method: paymentMethod,
        mpesa_phone: normalizedMpesaPhone,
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

  return (
    <section className="checkout-section">
      <div className="section-heading">
        <span className="eyebrow">PURE STYLE</span>
        <h2>Secure Checkout</h2>
        <p>
          Complete your delivery details and review your order.
          {user
            ? " Your customer account will be linked to this order."
            : " You can place your order without creating an account."}
        </p>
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

            <label className="payment-method-card">
              <div>
                <strong>Cash on Delivery</strong>
                <p>Pay when your order is delivered.</p>
              </div>

              <input
                type="radio"
                name="payment_method"
                value="Cash on Delivery"
                checked={paymentMethod === "Cash on Delivery"}
                onChange={(event) =>
                  setPaymentMethod(event.target.value)
                }
              />
            </label>

            <label className="payment-method-card">
              <div>
                <strong>M-Pesa</strong>
                <p>Receive a payment prompt on your phone.</p>
              </div>

              <input
                type="radio"
                name="payment_method"
                value="M-Pesa"
                checked={paymentMethod === "M-Pesa"}
                onChange={(event) =>
                  setPaymentMethod(event.target.value)
                }
              />
            </label>

            {paymentMethod === "M-Pesa" && (
              <label className="checkout-full-width">
                M-Pesa Phone Number
                <input
                  type="tel"
                  value={mpesaPhone}
                  onChange={(event) => setMpesaPhone(event.target.value)}
                  placeholder="e.g. 0712345678"
                  autoComplete="tel"
                  required
                />
                <small>
                  Enter the number that should receive the M-Pesa payment
                  prompt. It can be different from your delivery number.
                </small>
              </label>
            )}
          </div>

          <button
            type="submit"
            className="form-button checkout-submit"
            disabled={submitting || (user && user.role !== "customer")}
          >
            {submitting
              ? "Submitting Order..."
              : paymentMethod === "M-Pesa"
                ? "Place Order & Request Payment"
                : "Confirm Order"}
          </button>

          <p className="checkout-note">
            {paymentMethod === "M-Pesa"
              ? "Your order will remain unpaid until Safaricom confirms the payment."
              : "Your order will be submitted using the delivery information above."}
          </p>
        </form>

        <aside className="content-card checkout-summary">
          <span className="eyebrow">YOUR PURCHASE</span>
          <h3>Order Summary</h3>

          <div className="checkout-products">
            {cart.map((item) => (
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
            ))}
          </div>

          <div className="cart-summary-row">
            <span>Total items</span>
            <span>{itemCount}</span>
          </div>

          <div className="cart-summary-row">
            <span>Payment</span>
            <span>{paymentMethod}</span>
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
