
export default function HeroBanner() {
  return (
    <section className="hero-banner">
      <div className="hero-copy">
        <span className="hero-eyebrow">TRADEGRAPH / MARKET INTELLIGENCE</span>
        <h2>Understand your market network.</h2>
        <p>
          Discover connections between buyers, sellers and products.
          Analyze demand and explore your e-commerce network.
        </p>
        <a className="hero-link" href="#explorer">
          Explore Network <span>→</span>
        </a>
      </div>

      <div className="hero-art" aria-hidden="true">
        <div className="hero-orbit orbit-one"></div>
        <div className="hero-orbit orbit-two"></div>
        <div className="hero-center">TG</div>
        <i className="hero-node node-one"></i>
        <i className="hero-node node-two"></i>
        <i className="hero-node node-three"></i>
        <i className="hero-node node-four"></i>
        <i className="hero-node node-five"></i>
        <i className="hero-node node-six"></i>
      </div>
    </section>
  );
}
