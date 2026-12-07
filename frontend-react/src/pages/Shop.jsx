
import ClothingItem from "../ClothingItem";

function Shop({ clothes, loading, onOrder, message }) {
  return (
    <section className="collection-section" id="collection">
      <div className="section-heading">
        <span className="eyebrow">THE PURE STYLE EDIT</span>
        <h2>Our Collection</h2>
        <p>Find your next favourite piece.</p>
      </div>

      {/* Display order success or error messages */}
      {message && (
        <p className="form-message" role="status">
          {message}
        </p>
      )}

      {loading ? (
        <p className="inventory-status">
          Loading our collection...
        </p>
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
              onOrder={onOrder}
            />
          ))}
        </div>
      )}
    </section>
  );
}

export default Shop;
