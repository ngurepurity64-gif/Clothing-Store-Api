
import { Link, useLocation } from "react-router-dom";

function formatPrice(value) {
  return `KSh ${Number(value || 0).toLocaleString("en-KE")}`;
}

function OrderConfirmation() {
  const location = useLocation();
  const order = location.state?.order;

  if (!order) {
    return (
      <section className="checkout-section">
        <div className="content-card cart-empty">
          <span className="eyebrow">PURE STYLE</span>
          <h2>No recent order found</h2>
          <p>
            Your order confirmation is not available on this page.
            You can visit your account to view your orders.
          </p>
          <Link to="/account" className="form-button">
            View My Account
          </Link>
        </div>
      </section>
    );
  }

  return (
    <section className="checkout-section">
      <div className="content-card order-confirmation">
        <div className="confirmation-icon">✓</div>

        <span className="eyebrow">PURE STYLE</span>

        <h2>Thank You for Your Order!</h2>

        <p className="confirmation-message">
          Your order has been placed successfully.
          We appreciate your shopping with PURE STYLE.
        </p>

        <div className="confirmation-order-number">
          <span>ORDER NUMBER</span>
          <strong>#{order.order_id}</strong>
        </div>

        <div className="confirmation-details">
          <h3>Order Details</h3>

          <div className="cart-summary-row">
            <span>Recipient</span>
            <strong>{order.recipient_name || "Not provided"}</strong>
          </div>

          <div className="cart-summary-row">
            <span>Phone</span>
            <strong>{order.delivery_phone || "Not provided"}</strong>
          </div>

          <div className="cart-summary-row">
            <span>County</span>
            <strong>{order.delivery_county || "Not provided"}</strong>
          </div>

          <div className="cart-summary-row">
            <span>Town / Area</span>
            <strong>{order.delivery_town || "Not provided"}</strong>
          </div>

          <div className="cart-summary-row">
            <span>Payment</span>
            <strong>Cash on Delivery</strong>
          </div>

          <div className="cart-summary-row">
            <span>Payment Status</span>
            <strong>{order.payment_status || "Unpaid"}</strong>
          </div>

          <div className="cart-summary-row cart-total">
            <strong>Order Total</strong>
            <strong>{formatPrice(order.order_total)}</strong>
          </div>
        </div>

        {order.delivery_address && (
          <div className="confirmation-address">
            <strong>Delivery Address</strong>
            <p>{order.delivery_address}</p>
          </div>
        )}

        {order.delivery_instructions && (
          <div className="confirmation-address">
            <strong>Delivery Instructions</strong>
            <p>{order.delivery_instructions}</p>
          </div>
        )}

        <p className="checkout-note">
          Please prepare payment when your order is delivered.
        </p>

        <div className="confirmation-actions">
          <Link to="/account" className="form-button">
            View My Orders
          </Link>

          <Link to="/shop" className="continue-shopping">
            Continue Shopping
          </Link>
        </div>
      </div>
    </section>
  );
}

export default OrderConfirmation;
