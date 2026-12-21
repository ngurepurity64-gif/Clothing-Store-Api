
import { useMemo, useState } from "react";
import ClothingItem from "../ClothingItem";
import maisonCatalogue from "../maisonCatalogue.json";

const departments = Array.isArray(maisonCatalogue.departments)
  ? maisonCatalogue.departments
  : [];

const collections = Array.isArray(maisonCatalogue.collections)
  ? maisonCatalogue.collections
  : [];

const maisonProducts = Array.isArray(maisonCatalogue.products)
  ? maisonCatalogue.products.map((product) => ({
      ...product,
      id: `maison-${product.id}`,
      isMaisonProduct: true,
      quantity: 0,
      image: product.image,
    }))
  : [];

const getDepartment = (product) => {
  const category = String(product.category || "").toLowerCase();
  const tags = (product.tags || []).map((tag) =>
    String(tag).toLowerCase()
  );

  if (category.startsWith("kids") || tags.includes("kids")) {
    return "Kids";
  }

  if (
    category.includes("handbag") ||
    category.includes("bags") ||
    tags.includes("bag") ||
    tags.includes("bags")
  ) {
    return "Bags";
  }

  if (
    category.includes("footwear") ||
    category.includes("shoes") ||
    tags.includes("shoes") ||
    tags.includes("footwear")
  ) {
    return "Shoes";
  }

  if (
    category.includes("accessories") ||
    category.includes("jewellery") ||
    category.includes("jewelry") ||
    tags.includes("accessories") ||
    tags.includes("jewellery") ||
    tags.includes("jewelry")
  ) {
    return "Accessories";
  }

  if (category.startsWith("men") || tags.includes("men")) {
    return "Men";
  }

  if (category.startsWith("women") || tags.includes("women")) {
    return "Women";
  }

  return "All Departments";
};

const getProductImage = (item) => {
  if (item.isMaisonProduct && item.image) {
    return `/images/maison-elera/${item.image}`;
  }

  if (item.image_url) {
    return `/${item.image_url.replace(/^\/+/, "")}`;
  }

  const images = {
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

  return (
    images[(item.name || "").toLowerCase()] ||
    "/images/featured-everyday.jpg"
  );
};

function Shop({ clothes = [], loading, onAddToCart, message }) {
  const [search, setSearch] = useState("");
  const [department, setDepartment] = useState("All Departments");
  const [category, setCategory] = useState("All Categories");
  const [sort, setSort] = useState("featured");
  const [selectedItem, setSelectedItem] = useState(null);

  const apiProducts = Array.isArray(clothes) ? clothes : [];

  const allProducts = useMemo(
    () => [...apiProducts, ...maisonProducts],
    [apiProducts]
  );

  const categories = useMemo(() => {
    const values = allProducts
      .map((item) => {
        if (item.isMaisonProduct) {
          return String(item.category || "").split("·").pop().trim();
        }

        return item.category || item.name || "";
      })
      .filter(Boolean);

    return ["All Categories", ...new Set(values)];
  }, [allProducts]);

  const filteredProducts = useMemo(() => {
    let products = [...allProducts];

    if (department !== "All Departments") {
      products = products.filter(
        (item) =>
          item.isMaisonProduct &&
          getDepartment(item) === department
      );
    }

    if (category !== "All Categories") {
      products = products.filter((item) => {
        if (item.isMaisonProduct) {
          return (
            String(item.category || "")
              .split("·")
              .pop()
              .trim() === category
          );
        }

        return (
          String(item.category || item.name || "").toLowerCase() ===
          category.toLowerCase()
        );
      });
    }

    const searchTerm = search.trim().toLowerCase();

    if (searchTerm) {
      products = products.filter((item) => {
        const searchable = [
          item.name,
          item.brand,
          item.color,
          item.size,
          item.category,
          item.description,
          ...(item.tags || []),
          ...(item.sizes || []),
        ];

        return searchable
          .filter(Boolean)
          .some((value) =>
            String(value).toLowerCase().includes(searchTerm)
          );
      });
    }

    if (sort === "price-low") {
      products.sort((a, b) => Number(a.price) - Number(b.price));
    } else if (sort === "price-high") {
      products.sort((a, b) => Number(b.price) - Number(a.price));
    } else if (sort === "name") {
      products.sort((a, b) =>
        (a.name || "").localeCompare(b.name || "")
      );
    }

    return products;
  }, [allProducts, department, category, search, sort]);

  const clearFilters = () => {
    setSearch("");
    setDepartment("All Departments");
    setCategory("All Categories");
    setSort("featured");
  };

  const selectDepartment = (name) => {
    setDepartment(name);
    setCategory("All Categories");
  };

  return (
    <section className="collection-section" id="collection">
      <div className="section-heading">
        <span className="eyebrow">THE PURE STYLE EDIT</span>
        <h2>Our Collection</h2>
        <p>Discover considered pieces for every occasion.</p>
      </div>

      {message && (
        <p className="form-message" role="status">
          {message}
        </p>
      )}

      <div className="maison-editorial">
        <div className="maison-editorial-heading">
          <span className="eyebrow">THE EDITORIAL COLLECTIONS</span>
          <h2>Discover the Edits</h2>
          <p>Explore timeless style, thoughtful details and effortless elegance.</p>
        </div>

        <div className="maison-collection-grid">
          {collections.map((collection) => (
            <button
              type="button"
              className="maison-collection-tile"
              key={collection.slug}
              onClick={() => {
                setDepartment("All Departments");
                setCategory("All Categories");
                setSearch("");
                setSort("featured");
              }}
            >
              <img
                src={`/images/maison-elera/${collection.image}`}
                alt={collection.title}
                loading="lazy"
              />
              <span className="maison-collection-overlay">
                <small>COLLECTION {collection.number}</small>
                <strong>{collection.title}</strong>
                <span>{collection.description}</span>
                <span className="maison-collection-link">
                  Explore the edit
                </span>
              </span>
            </button>
          ))}
        </div>
      </div>

      <div className="maison-departments">
        <div className="maison-editorial-heading">
          <span className="eyebrow">SHOP BY DEPARTMENT</span>
          <h2>Find Your Style</h2>
        </div>

        <div className="maison-department-grid">
          <button
            type="button"
            className={
              department === "All Departments"
                ? "maison-department active"
                : "maison-department"
            }
            onClick={() => selectDepartment("All Departments")}
          >
            All Departments
          </button>

          {departments.map((item) => (
            <button
              type="button"
              key={item.slug}
              className={
                department === item.name
                  ? "maison-department active"
                  : "maison-department"
              }
              onClick={() => selectDepartment(item.name)}
            >
              {item.name}
            </button>
          ))}
        </div>
      </div>

      <div className="shop-toolbar">
        <div className="shop-search">
          <input
            type="search"
            placeholder="Search by name, brand, description or size..."
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            aria-label="Search products"
          />
        </div>

        <div className="shop-sort">
          <label htmlFor="shop-sort">Sort by</label>
          <select
            id="shop-sort"
            value={sort}
            onChange={(event) => setSort(event.target.value)}
          >
            <option value="featured">Featured</option>
            <option value="price-low">Price: Low to High</option>
            <option value="price-high">Price: High to Low</option>
            <option value="name">Name: A to Z</option>
          </select>
        </div>
      </div>

      <div className="maison-category-filter">
        <label htmlFor="product-category">Product category</label>
        <select
          id="product-category"
          value={category}
          onChange={(event) => setCategory(event.target.value)}
        >
          {categories.map((item) => (
            <option key={item} value={item}>
              {item}
            </option>
          ))}
        </select>
      </div>

      {loading ? (
        <p className="inventory-status">Loading our collection...</p>
      ) : (
        <>
          <div className="shop-results">
            <p>
              Showing {filteredProducts.length} of {allProducts.length} pieces
            </p>

            <button
              type="button"
              className="clear-filters"
              onClick={clearFilters}
            >
              Clear filters
            </button>
          </div>

          {filteredProducts.length === 0 ? (
            <p className="inventory-empty">
              No matching pieces found. Try changing your search or filters.
            </p>
          ) : (
            <div className="inventory-product-grid">
              {filteredProducts.map((item) => (
                <ClothingItem
                  key={item.clothing_id ?? item.id}
                  item={item}
                  onAddToCart={onAddToCart}
                  onQuickView={setSelectedItem}
                />
              ))}
            </div>
          )}
        </>
      )}

      {selectedItem && (
        <div
          className="quick-view-overlay"
          onClick={() => setSelectedItem(null)}
        >
          <div
            className="quick-view-modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="quick-view-title"
            onClick={(event) => event.stopPropagation()}
          >
            <button
              type="button"
              className="quick-view-close"
              onClick={() => setSelectedItem(null)}
              aria-label="Close product details"
            >
              ×
            </button>

            <div className="quick-view-content">
              <div className="quick-view-image">
                <img
                  src={getProductImage(selectedItem)}
                  alt={selectedItem.name}
                />
              </div>

              <div className="quick-view-details">
                <span className="eyebrow">
                  {selectedItem.isMaisonProduct
                    ? "MAISON ÉLÉRA COLLECTION"
                    : "PURE STYLE COLLECTION"}
                </span>

                <h2 id="quick-view-title">{selectedItem.name}</h2>

                {selectedItem.category && (
                  <p className="quick-view-brand">
                    {selectedItem.category}
                  </p>
                )}

                {selectedItem.brand && (
                  <p className="quick-view-brand">
                    {selectedItem.brand}
                  </p>
                )}

                <p className="quick-view-price">
                  KSh{" "}
                  {Number(selectedItem.price).toLocaleString("en-KE")}
                </p>

                {selectedItem.description && (
                  <p className="quick-view-description">
                    {selectedItem.description}
                  </p>
                )}

                <div className="quick-view-specs">
                  {selectedItem.isMaisonProduct ? (
                    <>
                      <p>
                        <strong>Sizes:</strong>{" "}
                        {selectedItem.sizes?.join(", ") || "Not specified"}
                      </p>
                      <p>
                        <strong>Collection:</strong> Maison ÉLÉRA
                      </p>
                      <p>
                        <strong>Availability:</strong> Catalogue preview
                      </p>
                    </>
                  ) : (
                    <>
                      <p>
                        <strong>Colour:</strong>{" "}
                        {selectedItem.color || "Not specified"}
                      </p>
                      <p>
                        <strong>Size:</strong>{" "}
                        {selectedItem.size || "Not specified"}
                      </p>
                      <p>
                        <strong>Availability:</strong>{" "}
                        {Number(selectedItem.quantity) > 0
                          ? `${selectedItem.quantity} pieces available`
                          : "Out of stock"}
                      </p>
                    </>
                  )}
                </div>

                <button
                  type="button"
                  className="product-button quick-view-cart"
                  disabled={
                    selectedItem.isMaisonProduct ||
                    Number(selectedItem.quantity) <= 0 ||
                    !Number.isFinite(Number(selectedItem.price)) ||
                    Number(selectedItem.price) <= 0
                  }
                  onClick={() => {
                    onAddToCart(selectedItem);
                    setSelectedItem(null);
                  }}
                >
                  {selectedItem.isMaisonProduct
                    ? "Coming Soon"
                    : "Add to Cart +"}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </section>
  );
}

export default Shop;
