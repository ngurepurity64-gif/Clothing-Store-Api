import { useMemo } from "react";
import { Link } from "react-router-dom";
import ClothingItem from "../ClothingItem";
import "./Home.css";

const departmentNames = [
  "Women",
  "Men",
  "Kids",
  "Shoes",
  "Bags",
  "Accessories",
];

function getDepartment(product) {
  const saved = String(product.department || "").trim();

  if (departmentNames.includes(saved)) return saved;

  const category = String(product.category || "").toLowerCase();
  const name = String(product.name || "").toLowerCase();

  if (/kids|children|boys|girls|baby|toddler/.test(category)) return "Kids";
  if (category.includes("bag") || name.includes("bag")) return "Bags";
  if (/shoe|footwear/.test(category) || name.includes("shoe")) return "Shoes";
  if (/accessor|jewellery|jewelry/.test(category)) return "Accessories";
  if (category.startsWith("men") || category.includes(" men")) return "Men";
  if (category.startsWith("women") || category.includes(" women")) return "Women";

  const legacy = {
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

  return legacy[name] || "";
}

function getProductDate(product) {
  const value =
    product.created_at ||
    product.createdAt ||
    product.date_added ||
    product.date_created ||
    "";

  const date = Date.parse(value);
  return Number.isNaN(date) ? 0 : date;
}

function Home({
  clothes = [],
  loading = false,
  onAddToCart,
  message = "",
}) {
  const products = Array.isArray(clothes) ? clothes : [];

  const newArrivals = useMemo(() => {
    return [...products]
      .sort((a, b) => {
        const dateDifference = getProductDate(b) - getProductDate(a);

        if (dateDifference !== 0) return dateDifference;

        return (
          Number(b.clothing_id || b.id || 0) -
          Number(a.clothing_id || a.id || 0)
        );
      })
      .slice(0, 4);
  }, [products]);

  const availableDepartments = useMemo(() => {
    const counts = {};

    products.forEach((product) => {
      const department = getDepartment(product);

      if (department) {
        counts[department] = (counts[department] || 0) + 1;
      }
    });

    return departmentNames.filter((name) => counts[name] > 0);
  }, [products]);

  return (
    <div className="pure-home">
      {/* HERO */}
      <section className="ps-hero" id="home">
        <div className="ps-hero-glow ps-hero-glow-one" />
        <div className="ps-hero-glow ps-hero-glow-two" />

        <div className="ps-hero-copy">
          <span className="ps-kicker">
            THE NEW EXPRESSION OF EVERYDAY LUXURY
          </span>

          <h1>
            Wear your
            <br />
            <span>own story.</span>
          </h1>

          <p>
            Thoughtfully selected fashion. Confident details.
            Pieces that make your presence unforgettable.
          </p>

          <div className="ps-hero-actions">
            <Link to="/shop" className="ps-button ps-button-light">
              Explore the collection <span>↗</span>
            </Link>

            <a href="#new-arrivals" className="ps-text-link">
              Discover what’s new <span>↓</span>
            </a>
          </div>

          <div className="ps-hero-signature">
            <span className="ps-signature-line" />
            <span>PURE STYLE — EST. FOR YOUR EVERYDAY</span>
          </div>
        </div>

        {/* Editorial collage: existing store images, no large cover image */}
        <div className="ps-hero-art" aria-label="PURE STYLE fashion collection">
          <div className="ps-art-frame ps-art-frame-main">
            <img
              src="/images/04-bodycon-dress.jpg"
              alt="Fashion from the PURE STYLE collection"
            />
            <span className="ps-art-caption">THE STATEMENT EDIT</span>
          </div>

          <div className="ps-art-frame ps-art-frame-top">
            <img
              src="/images/01-classic-tee.jpg"
              alt="Classic everyday fashion"
            />
          </div>

          <div className="ps-art-frame ps-art-frame-bottom">
            <img
              src="/images/06-varsity-jacket.jpg"
              alt="Contemporary streetwear"
            />
          </div>

          <div className="ps-art-orbit">
            <span>PS</span>
            <small>STYLE<br />WITHOUT<br />LIMITS</small>
          </div>

          <div className="ps-art-number">01 / 26</div>
        </div>

        <div className="ps-hero-bottom">
          <span>CONFIDENCE IN EVERY DETAIL</span>
          <span>SCROLL TO EXPLORE ↓</span>
        </div>
      </section>

      {/* BRAND PROMISE */}
      <section className="ps-promise-strip">
        <div><span>✦</span> Curated fashion</div>
        <div><span>✦</span> Everyday expression</div>
        <div><span>✦</span> Made for your moments</div>
        <div><span>✦</span> Your style, your story</div>
      </section>

      {/* DEPARTMENTS */}
      <section className="ps-departments ps-section">
        <div className="ps-section-topline">
          <span className="ps-kicker">FIND YOUR DIRECTION</span>
          <span className="ps-section-index">01 — DEPARTMENTS</span>
        </div>

        <div className="ps-section-heading">
          <div>
            <h2>Find your <em>kind of style.</em></h2>
            <p>Explore the collections that speak to you.</p>
          </div>

          <Link to="/shop" className="ps-inline-link">
            View all pieces ↗
          </Link>
        </div>

        <div className="ps-department-list">
          {availableDepartments.length > 0 ? (
            availableDepartments.map((department, index) => (
              <Link
                key={department}
                to={`/shop?department=${encodeURIComponent(department)}`}
                className="ps-department-link"
              >
                <span className="ps-department-number">
                  0{index + 1}
                </span>
                <span className="ps-department-name">{department}</span>
                <span className="ps-department-arrow">↗</span>
              </Link>
            ))
          ) : (
            <p className="ps-muted">
              {loading
                ? "Preparing your departments..."
                : "Our departments will appear here as products become available."}
            </p>
          )}
        </div>
      </section>

      {/* NEW ARRIVALS */}
      <section className="ps-arrivals ps-section" id="new-arrivals">
        <div className="ps-section-topline">
          <span className="ps-kicker">FRESH FROM THE COLLECTION</span>
          <span className="ps-section-index">02 — THE LATEST EDIT</span>
        </div>

        <div className="ps-section-heading">
          <div>
            <h2>New <em>arrivals.</em></h2>
            <p>Discover pieces selected to refresh your wardrobe.</p>
          </div>

          <Link to="/shop" className="ps-inline-link">
            Shop everything ↗
          </Link>
        </div>

        {message && (
          <p className="ps-home-message" role="status">
            {message}
          </p>
        )}

        {loading ? (
          <div className="ps-loading">
            <span className="ps-loading-dot" />
            Curating your collection...
          </div>
        ) : newArrivals.length > 0 ? (
          <div className="ps-arrival-grid">
            {newArrivals.map((item) => (
              <ClothingItem
                key={item.clothing_id ?? item.id}
                item={item}
                onAddToCart={onAddToCart}
              />
            ))}
          </div>
        ) : (
          <div className="ps-empty-arrivals">
            <h3>Your next favourite piece is on its way.</h3>
            <p>There are no products to display just yet.</p>
            <Link to="/shop" className="ps-button ps-button-light">
              Visit the collection
            </Link>
          </div>
        )}
      </section>

      {/* EDITORIAL IMAGE COLLECTIONS */}
      <section className="ps-edits ps-section">
        <div className="ps-section-topline">
          <span className="ps-kicker">A LITTLE INSPIRATION</span>
          <span className="ps-section-index">03 — THE STYLE EDIT</span>
        </div>

        <div className="ps-section-heading">
          <div>
            <h2>Style is in the <em>details.</em></h2>
            <p>Different moods. One unmistakable point of view.</p>
          </div>
        </div>

        <div className="ps-edit-grid">
          <Link to="/shop" className="ps-edit-card ps-edit-large">
            <img
              src="/images/05-linen-shirt.jpg"
              alt="Relaxed contemporary fashion"
              loading="lazy"
            />
            <div className="ps-edit-overlay">
              <span>THE EVERYDAY EDIT</span>
              <h3>Effortless<br />by nature.</h3>
              <span className="ps-edit-cta">Explore pieces ↗</span>
            </div>
          </Link>

          <Link to="/shop" className="ps-edit-card">
            <img
              src="/images/02-denim-jacket.jpg"
              alt="Modern denim styling"
              loading="lazy"
            />
            <div className="ps-edit-overlay">
              <span>THE MODERN CLASSICS</span>
              <h3>Make it<br />memorable.</h3>
              <span className="ps-edit-cta">Explore pieces ↗</span>
            </div>
          </Link>

          <Link to="/shop" className="ps-edit-card">
            <img
              src="/images/03-hoodie.jpg"
              alt="Relaxed streetwear style"
              loading="lazy"
            />
            <div className="ps-edit-overlay">
              <span>THE OFF-DUTY EDIT</span>
              <h3>Comfort with<br />character.</h3>
              <span className="ps-edit-cta">Explore pieces ↗</span>
            </div>
          </Link>
        </div>
      </section>

      {/* BRAND STORY */}
      <section className="ps-story">
        <div className="ps-story-mark">PS.</div>

        <div className="ps-story-content">
          <span className="ps-kicker">MORE THAN WHAT YOU WEAR</span>
          <h2>
            Fashion changes.
            <br />
            <em>Your confidence stays.</em>
          </h2>
          <p>
            PURE STYLE celebrates individuality through considered
            fashion, modern essentials and timeless pieces.
            Discover your style. Express your confidence.
          </p>
          <Link to="/shop" className="ps-button ps-button-outline">
            Find your style <span>↗</span>
          </Link>
        </div>
      </section>

      {/* FINAL CALL TO ACTION */}
      <section className="ps-final-cta">
        <span className="ps-kicker">YOUR NEXT LOOK STARTS HERE</span>
        <h2>Make room for <em>something new.</em></h2>
        <Link to="/shop" className="ps-button ps-button-light">
          Explore PURE STYLE <span>↗</span>
        </Link>
      </section>
    </div>
  );
}

export default Home;