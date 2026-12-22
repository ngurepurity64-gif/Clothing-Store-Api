
import { useMemo, useState, useEffect } from "react";
import { useSearchParams } from "react-router-dom";
import ClothingItem from "../ClothingItem";
import pureStyleCatalogue from "../pureStyleCatalogue.json";

const departments = Array.isArray(pureStyleCatalogue.departments)
  ? pureStyleCatalogue.departments
  : [];

const collections = Array.isArray(pureStyleCatalogue.collections)
  ? pureStyleCatalogue.collections
  : [];

// Assign departments to existing products whose database category is empty.
const legacyDepartments = {
  "linen shirt": "Men",
  "varsity jacket": "Men",
  "polo shirt": "Men",
  "classic t-shirt": "Men",
  "knit sweater": "Men",
  "classic hoodie": "Men",
  "denim jacket": "Men",
  "bodycon dress": "Women",
  "maxi skirt": "Women",
  "wide-leg trousers": "Women",
};

const getDepartment = (product) => {
  const category = String(product.category || "").trim().toLowerCase();

  if (category.includes("kids") || category.includes("children")) {
    return "Kids";
  }

  if (category.includes("handbag") || category.includes("bags")) {
    return "Bags";
  }

  if (category.includes("footwear") || category.includes("shoes")) {
    return "Shoes";
  }

  if (
    category.includes("accessories") ||
    category.includes("jewellery") ||
    category.includes("jewelry")
  ) {
    return "Accessories";
  }

  if (category.startsWith("men") || category.includes(" men")) {
    return "Men";
  }

  if (category.startsWith("women") || category.includes(" women")) {
    return "Women";
  }

  const productName = String(product.name || "").trim().toLowerCase();

  return legacyDepartments[productName] || "Unassigned";
};

const getProductType = (item) => {
  const name = String(item.name || "").toLowerCase();
  const category = String(item.category || "").toLowerCase();
  const text = `${name} ${category}`;

  if (text.includes("t-shirt") || text.includes("tee")) return "T-Shirts";
  if (text.includes("trouser") || text.includes("pant")) return "Trousers";
  if (text.includes("skirt")) return "Skirts";
  if (text.includes("dress")) return "Dresses";
  if (text.includes("hoodie")) return "Hoodies";
  if (text.includes("sweater") || text.includes("knitwear")) return "Knitwear";
  if (text.includes("jacket") || text.includes("coat")) return "Jackets";
  if (text.includes("shirt") || text.includes("blouse")) return "Shirts";
  if (text.includes("shoe") || text.includes("footwear")) return "Shoes";
  if (text.includes("bag") || text.includes("handbag")) return "Bags";
  if (
    text.includes("accessory") ||
    text.includes("jewellery") ||
    text.includes("jewelry")
  ) {
    return "Accessories";
  }

  return "Other";
};

const getProductImage = (item) => {
  if (item.image_url) {
    const imagePath = String(item.image_url);

    if (/^https?:\/\//i.test(imagePath)) {
      return imagePath;
    }

    return `/${imagePath.replace(/^\/+/, "")}`;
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
    images[String(item.name || "").trim().toLowerCase()] ||
    "/images/featured-everyday.jpg"
  );
};

function Shop({ clothes = [], loading, onAddToCart, message }) {
  const [searchParams, setSearchParams] = useSearchParams();

  const initialDepartment =
    searchParams.get("department") || "All Departments";

  const [search, setSearch] = useState("");
  const [department, setDepartment] = useState(initialDepartment);
  const [category, setCategory] = useState("All Categories");
  const [sort, setSort] = useState("featured");
  const [selectedItem, setSelectedItem] = useState(null);
  const [selectedVariantId, setSelectedVariantId] = useState("");

  const allProducts = Array.isArray(clothes) ? clothes : [];

  useEffect(() => {
    const urlDepartment =
      searchParams.get("department") || "All Departments";

    setDepartment(urlDepartment);
  }, [searchParams]);

  const availableDepartments = useMemo(() => {
    const productDepartments = new Set(
      allProducts.map(getDepartment)
    );

    return departments.filter((item) =>
      productDepartments.has(item.name)
    );
  }, [allProducts]);

  const categories = useMemo(() => {
    const values = allProducts.map(getProductType);

    return [
      "All Categories",
      ...Array.from(new Set(values)).sort(),
    ];
  }, [allProducts]);

  const filteredProducts = useMemo(() => {
    let products = [...allProducts];

    if (department !== "All Departments") {
      products = products.filter(
        (item) => getDepartment(item) === department
      );
    }

    if (category !== "All Categories") {
      products = products.filter(
        (item) => getProductType(item) === category
      );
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
          getProductType(item),
        ];

        return searchable
          .filter(Boolean)
          .some((value) =>
            String(value).toLowerCase().includes(searchTerm)
          );
      });
    }

    if (sort === "price-low") {
      products.sort(
        (a, b) => Number(a.price) - Number(b.price)
      );
    } else if (sort === "price-high") {
      products.sort(
        (a, b) => Number(b.price) - Number(a.price)
      );
    } else if (sort === "name") {
      products.sort((a, b) =>
        String(a.name || "").localeCompare(
          String(b.name || "")
        )
      );
    }

    return products;
  }, [allProducts, department, category, search, sort]);

  const clearFilters = () => {
    setSearch("");
    setDepartment("All Departments");
    setCategory("All Categories");
    setSort("featured");
    setSearchParams({});
  };

  const selectDepartment = (name) => {
    setDepartment(name);
    setCategory("All Categories");

    if (name === "All Departments") {
      setSearchParams({});
    } else {
      setSearchParams({ department: name });
    }
  };

 const closeQuickView = () => {
  setSelectedItem(null);
  setSelectedVariantId("");
};

const selectedVariants = (selectedItem?.variants || []).filter(
  (variant) => variant.is_active !== false
);

const selectedVariant = selectedVariants.find(
  (variant) => String(variant.variant_id) === selectedVariantId
);

const hasVariants = selectedVariants.length > 0;

const selectedQuantity = hasVariants
  ? Number(selectedVariant?.quantity || 0)
  : Number(selectedItem?.quantity || 0);

const selectedPrice = Number(selectedItem?.price);

const canAddSelectedItem =
  selectedItem &&
  (!hasVariants || Boolean(selectedVariant)) &&
  selectedQuantity > 0 &&
  Number.isFinite(selectedPrice) &&
  selectedPrice > 0 &&
  typeof onAddToCart === "function";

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

      <div className="pure-style-editorial">
        <div className="pure-style-editorial-heading">
          <span className="eyebrow">THE EDITORIAL COLLECTIONS</span>
          <h2>Discover the Edits</h2>
          <p>
            Explore timeless style, thoughtful details and
            effortless elegance.
          </p>
        </div>

        <div className="pure-style-collection-grid">
          {collections.map((collection) => (
            <button
              type="button"
              className="pure-style-collection-tile"
              key={collection.slug}
              onClick={() => {
                clearFilters();
                document
                  .getElementById("product-grid")
                  ?.scrollIntoView({ behavior: "smooth" });
              }}
            >
              <img
                src={`/images/${collection.image}`}
                alt={collection.title}
                loading="lazy"
              />

              <span className="pure-style-collection-overlay">
                <small>COLLECTION {collection.number}</small>
                <strong>{collection.title}</strong>
                <span>{collection.description}</span>
                <span className="pure-style-collection-link">
                  Explore the edit
                </span>
              </span>
            </button>
          ))}
        </div>
      </div>

      <div className="pure-style-departments">
        <div className="pure-style-editorial-heading">
          <span className="eyebrow">SHOP BY DEPARTMENT</span>
          <h2>Find Your Style</h2>
        </div>

        <div className="pure-style-department-grid">
          <button
            type="button"
            className={
              department === "All Departments"
                ? "pure-style-department active"
                : "pure-style-department"
            }
            onClick={() => selectDepartment("All Departments")}
          >
            All Departments
          </button>

          {availableDepartments.map((item) => (
            <button
              type="button"
              key={item.slug}
              className={
                department === item.name
                  ? "pure-style-department active"
                  : "pure-style-department"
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

      <div className="pure-style-category-filter">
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
        <p className="inventory-status">
          Loading our collection...
        </p>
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
            <div className="inventory-product-grid" id="product-grid">
              {filteredProducts.map((item) => (
                <ClothingItem
                  key={item.clothing_id}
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
          onClick={closeQuickView}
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
              onClick={closeQuickView}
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
                  {selectedItem.brand || "PURE STYLE COLLECTION"}
                </span>

                <h2 id="quick-view-title">
                  {selectedItem.name}
                </h2>

                {selectedItem.category && (
                  <p className="quick-view-brand">
                    {selectedItem.category}
                  </p>
                )}

                <p className="quick-view-price">
                  KSh {Number(selectedItem.price).toLocaleString("en-KE")}
                </p>

                {selectedItem.description && (
                  <p className="quick-view-description">
                    {selectedItem.description}
                  </p>
                )}

                <div className="quick-view-specs">
  <p>
    <strong>Colour:</strong>{" "}
    {selectedItem.color || "Not specified"}
  </p>

  {hasVariants ? (
    <div className="product-size-selector">
      <label htmlFor="quick-view-size">
        <strong>Size</strong>
      </label>

      <select
        id="quick-view-size"
        value={selectedVariantId}
        onChange={(event) =>
          setSelectedVariantId(event.target.value)
        }
      >
        <option value="">Choose your size</option>

        {selectedVariants.map((variant) => (
          <option
            key={variant.variant_id}
            value={String(variant.variant_id)}
            disabled={Number(variant.quantity) <= 0}
          >
            {variant.size} —{" "}
            {Number(variant.quantity) > 0
              ? `${variant.quantity} available`
              : "Out of stock"}
          </option>
        ))}
      </select>
    </div>
  ) : (
    <p>
      <strong>Size:</strong>{" "}
      {selectedItem.size || "No size selection"}
    </p>
  )}

  <p>
    <strong>Availability:</strong>{" "}
    {hasVariants
      ? selectedVariant
        ? `${selectedQuantity} pieces available`
        : "Choose a size to check availability"
      : selectedQuantity > 0
        ? `${selectedQuantity} pieces available`
        : "Out of stock"}
  </p>
</div>

                <button
  type="button"
  className="product-button quick-view-cart"
  disabled={!canAddSelectedItem}
  onClick={() => {
    if (!canAddSelectedItem) return;

    onAddToCart({
      ...selectedItem,
      variant_id: selectedVariant?.variant_id ?? null,
      selected_size: selectedVariant?.size ?? selectedItem.size ?? null,
    });

    closeQuickView();
  }}
>
  {!canAddSelectedItem
    ? hasVariants && !selectedVariant
      ? "Choose a Size"
      : "Out of Stock"
    : "Add to Bag +"}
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
