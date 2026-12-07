
import { Link } from "react-router-dom";

function Home() {
  return (
    <>
      {/* Hero Section */}
      <section className="welcome-section" id="home">
        <div className="hero-copy">
          <span className="eyebrow">THE ART OF EVERYDAY STYLE</span>

          <h1>
            Discover
            <br />
            Your <span>Style.</span>
          </h1>

          <p>
            Discover fashion that speaks your language. Explore timeless
            pieces, modern essentials and styles made for you.
          </p>

          <Link className="hero-button" to="/shop">
            Explore Collection →
          </Link>
        </div>

        <div className="hero-visual">
          <img
            src="/images/urban-fashion.png"
            alt="PURE STYLE fashion collection"
            className="hero-image"
          />
          <div className="hero-image-shade" />
          <div className="hero-image-caption">
            <span>PURE STYLE COLLECTION</span>
            <strong>Confidence in every detail.</strong>
          </div>
          <div className="hero-stamp">PS</div>
        </div>

        <div className="hero-bottom-label">
          MODERN FASHION · TIMELESS CONFIDENCE
        </div>
      </section>

      {/* Brand Highlights */}
      <section className="brand-highlights">
        <div>✦ Curated Styles</div>
        <div>✦ Everyday Confidence</div>
        <div>✦ Made for Your Moments</div>
      </section>

      {/* Featured Categories */}
      <section className="featured-section">
        <div className="section-heading">
          <span className="eyebrow">FIND YOUR LOOK</span>
          <h2>Style for Every Mood</h2>
          <p>Explore the pieces that make every outfit feel special.</p>
        </div>

        <div className="featured-grid">
          <article className="featured-card">
            <img src="/images/featured-everyday.jpg" alt="Everyday fashion" />
            <div>
              <span>01 / THE ESSENTIALS</span>
              <h3>Everyday Classics</h3>
              <Link to="/shop">Explore Collection →</Link>
            </div>
          </article>

          <article className="featured-card">
            <img src="/images/featured-denim.jpg" alt="Denim fashion" />
            <div>
              <span>02 / STRUCTURED STYLE</span>
              <h3>Street & Structure</h3>
              <Link to="/shop">Explore Collection →</Link>
            </div>
          </article>

          <article className="featured-card">
            <img src="/images/featured-hoodie.jpg" alt="Relaxed fashion" />
            <div>
              <span>03 / EASY COMFORT</span>
              <h3>Relaxed Statements</h3>
              <Link to="/shop">Explore Collection →</Link>
            </div>
          </article>
        </div>
      </section>

      {/* About */}
      <section className="about-section" id="about">
        <span className="eyebrow">OUR STORY</span>
        <h2>Style That Feels Like You.</h2>
        <p>
          PURE STYLE celebrates individuality through fashion. We bring
          together modern pieces, everyday essentials and timeless style
          to help you express yourself with confidence.
        </p>
      </section>

      {/* Contact */}
      <section className="contact-section" id="contact">
        <span className="eyebrow">LET'S CONNECT</span>
        <h2>Stay in Style</h2>
        <p>Thank you for being part of the PURE STYLE experience.</p>
        <a href="mailto:hello@purestyle.com">Contact PURE STYLE</a>
      </section>
    </>
  );
}

export default Home;
