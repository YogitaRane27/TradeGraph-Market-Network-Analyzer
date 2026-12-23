
import HeroBanner from "../components/HeroBanner";

const number = (value) =>
  value?.toLocaleString("en-IN") ?? "—";

function StatCard({ label, value, note, icon, tone }) {
  return (
    <article className="stat-card">
      <div className="stat-top">
        <span>{label}</span>
        <span className={`stat-icon ${tone}`}>{icon}</span>
      </div>

      <h2>{number(value)}</h2>
      <p>{note}</p>
    </article>
  );
}

export default function Dashboard({ stats }) {
  return (
    <>
      <HeroBanner />

      <section className="stats-grid">
        <StatCard
          label="Total Vertices"
          value={stats.total_vertices}
          note="Buyers, sellers and products"
          icon="◎"
          tone="teal"
        />

        <StatCard
          label="Total Edges"
          value={stats.total_edges}
          note="Connections in the market graph"
          icon="⌁"
          tone="blue"
        />

        <StatCard
          label="Connected Components"
          value={stats.connected_components}
          note="Separate connected groups"
          icon="◉"
          tone="gold"
        />

        <StatCard
          label="Largest Component"
          value={stats.largest_component_vertices}
          note="Vertices in the largest group"
          icon="⌘"
          tone="purple"
        />
      </section>

      <section className="network-panel">
        <div className="panel-heading">
          <div>
            <h2>Network Structure</h2>
            <p>
              The market network contains{" "}
              {number(stats.connected_components)} connected components.
            </p>
          </div>

          <span
            className={`connection-status ${
              stats.is_connected
                ? "connected"
                : "multiple-components"
            }`}
          >
            {stats.is_connected
              ? "Connected"
              : "Multiple Components"}
          </span>
        </div>

        <div className="network-details">
          <div>
            <span>Graph Status</span>
            <strong>
              {stats.is_connected
                ? "Connected"
                : "Multiple Components"}
            </strong>
          </div>

          <div>
            <span>Connected Groups</span>
            <strong>{number(stats.connected_components)}</strong>
          </div>

          <div>
            <span>Largest Group</span>
            <strong>
              {number(stats.largest_component_vertices)}
            </strong>
          </div>
        </div>
      </section>
    </>
  );
}
