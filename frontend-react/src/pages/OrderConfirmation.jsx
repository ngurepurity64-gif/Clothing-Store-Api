
import { useEffect, useState } from "react";
import { Link, useLocation } from "react-router-dom";

const API_BASE_URL = "https://pure-style-api-core.onrender.com";

function formatPrice(value) {
  return `KSh ${Number(value || 0).toLocaleString("en-KE")}`;
}

function OrderConfirmation() {
  const location = useLocation();

  const [order, setOrder] = useState(location.state?.order || null);
  const [trackingError, setTrackingError] = useState("");
  const [trackingLoading, setTrackingLoading] = useState(false);

  const isMpesa = order?.payment_method === "M-Pesa";
  const isPaid = order?.payment_status === "Paid";
  const isFailed =
    order?.payment_status === "Failed" ||
    order?.status === "Cancelled";

  // Recover a guest's order after a page refresh.
  useEffect(() => {
    if (order) return;

    const savedOrderId = sessionStorage.getItem(
      "pure_style_guest_order_id"
    );

    const trackingToken = sessionStorage.getItem(
      "pure_style_guest_tracking_token"
    );

    if (!savedOrderId || !trackingToken) return;

    let cancelled = false;

    async function recoverOrder() {
      setTrackingLoading(true);
      setTrackingError("");

      try {
        const response = await fetch(
          `${API_BASE_URL}/orders/track-guest`,
          {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
            },
            body: JSON.stringify({
              order_id: Number(savedOrderId),
              tracking_token: trackingToken,
            }),
          }
        );

        const result = await response.json().catch(() => ({}));

        if (!response.ok) {
          throw new Error(
            result.detail || "Could not retrieve your order."
          );
        }

        if (!cancelled) {
          setOrder(result);
        }
      } catch (error) {
        if (!cancelled) {
          setTrackingError(error.message);
        }
      } finally {
        if (!cancelled) {
          setTrackingLoading(false);
        }
      }
    }

    recoverOrder();

    return () => {
      cancelled = true;
    };
  }, [order]);

  if (!order && trackingLoading) {
    return (
      <section className="checkout-section">
        <div className="content-card cart-empty">
          <span className="eyebrow">PURE STYLE</span>
          <h2>Retrieving Your Order</h2>
          <p>Please wait while we retrieve your order details.</p>
        </div>
      </section>
    );
  }

  if (!order) {
    return (
      <section className="checkout-section">
        <div className="content-card cart-empty">
          <span className="eyebrow">PURE STYLE</span>
          <h2>No Recent Order Found</h2>

          <p>
            {trackingError ||
              "Your order confirmation is not available on this page."}
          </p>

          <Link to="/account" className="form-button">
            View My Account
          </Link>

          <Link to="/shop" className="continue-shopping">
            Continue Shopping
          </Link>
        </div>
      </section>
    );
  }

  const paymentMessage = isPaid
    ? "Your M-Pesa payment has been confirmed successfully."
    : isFailed
      ? "This order's payment was unsuccessful or the order was cancelled. Please contact support if you need assistance."
      : isMpesa
        ? order.checkout_message ||
          "Check your phone for the M-Pesa payment prompt. Your order is awaiting payment confirmation."
        : "Your order has been placed successfully. Please prepare payment when your order is delivered.";

  return (
    <section className="checkout-section">
      <div className="content-card order-confirmation">
        <div className="confirmation-icon">
          {isFailed ? "!" : isPaid ? "✓" : "✓"}
        </div>

        <span className="eyebrow">PURE STYLE</span>

        <h2>
          {isFailed
            ? "Order Payment Update"
            : isPaid
              ? "Payment Confirmed!"
              : "Thank You for Your Order!"}
        </h2>

        <p className="confirmation-message">
          {paymentMessage}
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
            <span>Payment Method</span>
            <strong>{order.payment_method || "Not specified"}</strong>
          </div>

          <div className="cart-summary-row">
            <span>Payment Status</span>
            <strong>{order.payment_status || "Unpaid"}</strong>
          </div>

          <div className="cart-summary-row">
            <span>Order Status</span>
            <strong>{order.status || "Pending"}</strong>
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

        {isMpesa && !isPaid && !isFailed && (
          <p className="checkout-note">
            Do not make another payment while this transaction is awaiting
            confirmation. Check your M-Pesa messages or contact support
            if the prompt does not arrive.
          </p>
        )}

        {!isMpesa && (
          <p className="checkout-note">
            Please prepare payment when your order is delivered.
          </p>
        )}

        <div className="confirmation-actions">
          <Link to="/account" className="form-button">
            View My Account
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
