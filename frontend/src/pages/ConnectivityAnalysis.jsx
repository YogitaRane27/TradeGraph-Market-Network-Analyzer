
const number = (value) =>
  value?.toLocaleString("en-IN") ?? "—";

export default function ConnectivityAnalysis({ stats }) {
  const connected = Boolean(stats.is_connected);
  const largest = Number(stats.largest_component_vertices || 0);
  const total = Number(stats.total_vertices || 0);

  const coverage =
    total > 0 ? ((largest / total) * 100).toFixed(2) : "0.00";

  const statCards = [
    {
      title: "Total Vertices",
      value: number(stats.total_vertices),
      description: "Buyer, seller and product nodes",
      icon: "◎",
      color: "teal",
    },
    {
      title: "Total Edges",
      value: number(stats.total_edges),
      description: "Relationships in the graph",
      icon: "⌁",
      color: "blue",
    },
    {
      title: "Connected Components",
      value: number(stats.connected_components),
      description: "Separate connected groups",
      icon: "◉",
      color: "gold",
    },
    {
      title: "Largest Component",
      value: number(stats.largest_component_vertices),
      description: "Vertices in the largest group",
      icon: "⌘",
      color: "purple",
    },
  ];

  return (
    <div className="connectivity-page">

      {/* Page Introduction */}
      <section className="connectivity-hero">
        <div className="connectivity-hero-content">
          <span className="section-kicker">
            GRAPH STRUCTURE
          </span>

          <h2>Connectivity Overview</h2>

          <p>
            Understand how buyers, sellers and products are
            connected across the market network.
          </p>
        </div>

        <div className="connectivity-visual" aria-hidden="true">
          <div className="visual-line line-one"></div>
          <div className="visual-line line-two"></div>
          <div className="visual-line line-three"></div>

          <span className="visual-node node-one">B</span>
          <span className="visual-node node-two">S</span>
          <span className="visual-node node-three">P</span>
          <span className="visual-node node-four">B</span>

          <div className="visual-center">NETWORK</div>
        </div>
      </section>

      {/* Statistics */}
      <section className="connectivity-stats">
        {statCards.map((item) => (
          <article className="connectivity-stat-card" key={item.title}>
            <div className="connectivity-stat-top">
              <span>{item.title}</span>
              <span className={`connectivity-stat-icon ${item.color}`}>
                {item.icon}
              </span>
            </div>

            <h3>{item.value}</h3>
            <p>{item.description}</p>
          </article>
        ))}
      </section>

      {/* Largest Component Coverage */}
      <section className="connectivity-coverage panel">
        <div className="coverage-heading">
          <div>
            <span className="connectivity-label">
              NETWORK DISTRIBUTION
            </span>

            <h2>Largest Component Coverage</h2>

            <p>
              Percentage of total vertices present in the
              largest connected component.
            </p>
          </div>

          <span
            className={`connectivity-status ${
              connected ? "connected" : "multiple-components"
            }`}
          >
            <span className="status-dot-small"></span>
            {connected ? "Connected" : "Multiple Components"}
          </span>
        </div>

        <div className="coverage-main">
          <div className="coverage-value">
            <h3>{coverage}<span>%</span></h3>
            <p>Largest component share</p>
          </div>

          <div className="coverage-visual">
            <div className="coverage-track">
              <div
                className="coverage-fill"
                style={{
                  width: `${Math.min(100, Number(coverage))}%`,
                }}
              />
            </div>

            <div className="coverage-scale">
              <span>0%</span>
              <span>100%</span>
            </div>
          </div>
        </div>

        <div className="coverage-footer">
          <span className="coverage-footer-dot"></span>

          <p>
            <strong>
              {number(stats.largest_component_vertices)}
            </strong>
            {" "}of{" "}
            <strong>{number(stats.total_vertices)}</strong>
            {" "}vertices are in the largest component.
          </p>
        </div>
      </section>

    </div>
  );
}
