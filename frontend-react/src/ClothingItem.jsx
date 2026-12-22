
function ClothingItem({ item, onAddToCart, onQuickView }) {
  if (!item || typeof item !== "object") return null;

  const name = item.name || item.item_name || item.title || "Unnamed Item";
  const price = Number(item.price);
  const clothingId = item.clothing_id ?? item.id;

  const variants = Array.isArray(item.variants) ? item.variants : [];
  const hasVariants = variants.length > 0;

  const activeVariants = variants.filter(
    (variant) => variant.is_active !== false
  );

  const quantity = hasVariants
    ? activeVariants.reduce(
        (total, variant) =>
          total + Math.max(0, Number(variant.quantity) || 0),
        0
      )
    : Math.max(0, Number(item.quantity) || 0);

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
    "maxi skirt": "/images/featured-everyday.jpg",
  };

  const image = item.image_url
    ? /^https?:\/\//i.test(String(item.image_url))
      ? String(item.image_url)
      : `/${String(item.image_url).replace(/^\/+/, "")}`
    : imageMap[name.trim().toLowerCase()] ||
      "/images/featured-everyday.jpg";

  const canOpenProduct =
    clothingId != null &&
    Number.isFinite(price) &&
    price > 0;

  const handleProductAction = () => {
    if (!canOpenProduct || quantity <= 0) return;

    if (hasVariants) {
      onQuickView?.(item);
    } else {
      onAddToCart?.(item);
    }
  };

  return (
    <article className="product-card">
      <div className="product-image">
        <img
          src={image}
          alt={name}
          loading="lazy"
          onError={(event) => {
            event.currentTarget.onerror = null;
            event.currentTarget.src = "/images/featured-everyday.jpg";
          }}
        />

        <span className="product-tag">PURE STYLE</span>
      </div>

      <div className="product-details">
        <h3>{name}</h3>

        {item.category && (
          <p className="product-brand">{item.category}</p>
        )}

        <p className="product-price">
          KSh {Number.isFinite(price)
            ? price.toLocaleString("en-KE")
            : "—"}
        </p>

        <p className="product-stock">
          {quantity > 0
            ? hasVariants
              ? `${quantity} available across sizes`
              : `${quantity} available`
            : "Currently unavailable"}
        </p>

        <div className="product-card-actions">
          <button
            type="button"
            className="product-quick-view"
            onClick={() => onQuickView?.(item)}
          >
            View Details
          </button>

          <button
            type="button"
            className="product-button"
            disabled={!canOpenProduct || quantity <= 0}
            onClick={handleProductAction}
          >
            {quantity <= 0
              ? "Out of Stock"
              : hasVariants
                ? "Choose Size"
                : "Add to Cart +"}
          </button>
        </div>
      </div>
    </article>
  );
}

export default ClothingItem;
