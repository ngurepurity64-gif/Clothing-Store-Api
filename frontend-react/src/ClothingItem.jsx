
function ClothingItem({ item, onAddToCart, onQuickView }) {
  if (!item || typeof item !== "object") {
    return null;
  }

  const name =
    item.name || item.item_name || item.title || "Unnamed Item";

  const price = Number(item.price);
  const isMaisonProduct = item.isMaisonProduct === true;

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

  let image = "/images/featured-everyday.jpg";

  if (isMaisonProduct && item.image) {
    image = `/images/maison-elera/${item.image}`;
  } else if (item.image_url) {
    image = `/${item.image_url.replace(/^\/+/, "")}`;
  } else {
    image = imageMap[name.toLowerCase()] || image;
  }

  const clothingId = item.clothing_id ?? item.id;
  const quantity = Number(item.quantity ?? 0);

  const canAddToCart =
    !isMaisonProduct &&
    typeof onAddToCart === "function" &&
    clothingId != null &&
    Number.isInteger(quantity) &&
    quantity > 0 &&
    Number.isFinite(price) &&
    price > 0;

  return (
    <article className="product-card">
      <div className="product-image">
        <img src={image} alt={name} loading="lazy" />

        <span className="product-tag">
          {isMaisonProduct
            ? item.badge || "MAISON ÉLÉRA"
            : "PURE STYLE"}
        </span>
      </div>

      <div className="product-details">
        <h3>{name}</h3>

        {item.brand && (
          <p className="product-brand">{item.brand}</p>
        )}

        {item.category && (
          <p className="product-brand">{item.category}</p>
        )}

        <p className="product-price">
          KSh{" "}
          {Number.isFinite(price)
            ? price.toLocaleString("en-KE")
            : "—"}
        </p>

        <p className="product-stock">
          {isMaisonProduct
            ? "Catalogue preview"
            : quantity > 0
              ? `${quantity} available`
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
            disabled={!canAddToCart}
            onClick={() => onAddToCart(item)}
          >
            {isMaisonProduct
              ? "Coming Soon"
              : quantity > 0
                ? "Add to Cart +"
                : "Out of Stock"}
          </button>
        </div>
      </div>
    </article>
  );
}

export default ClothingItem;
