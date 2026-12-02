
function ClothingItem({ item, onOrder }) {
  // Prevent the component from crashing if an item is missing.
  if (!item || typeof item !== "object") {
    return null;
  }

  const name =
    item.name || item.item_name || item.title || "Unnamed Item";

  const price = Number(item.price);

  const imageMap = {
    "classic t-shirt": "/images/01-classic-tee.jpg",
    "denim jacket": "/images/02-denim-jacket.jpg",
    "classic hoodie": "/images/03-hoodie.jpg",
    "bodycon dress": "/images/04-bodycon-dress.jpg",
    "linen shirt": "/images/05-linen-shirt.jpg",
    "varsity jacket": "/images/06-varsity-jacket.jpg",
    "wide-leg trousers": "/images/07-wide-leg-trousers.jpg",
    "polo shirt": "/images/08-polo-shirt.jpg",
    "knit sweater": "/images/09-knit-sweater.jpg",
  };

  const image =
    imageMap[name.toLowerCase()] || "/images/featured-everyday.jpg";

  const clothingId = item.clothing_id ?? item.id;
  const quantity = Number(item.quantity ?? 0);

  return (
    <article className="product-card">
      <div className="product-image">
        <img src={image} alt={name} loading="lazy" />
        <span className="product-tag">PURE STYLE</span>
      </div>

      <div className="product-details">
        <h3>{name}</h3>

        {item.brand && (
          <p className="product-brand">{item.brand}</p>
        )}

        <p className="product-price">
          KSh{" "}
          {Number.isFinite(price)
            ? price.toLocaleString("en-KE")
            : "—"}
        </p>

        <p className="product-stock">
          {quantity > 0
            ? `${quantity} available`
            : "Currently unavailable"}
        </p>

        <button
          type="button"
          className="product-button"
          disabled={quantity <= 0 || !clothingId}
          onClick={() => onOrder(clothingId)}
        >
          {quantity > 0 ? "Order Now →" : "Out of Stock"}
        </button>
      </div>
    </article>
  );
}

export default ClothingItem;
