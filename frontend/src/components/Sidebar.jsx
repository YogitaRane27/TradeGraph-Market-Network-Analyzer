const NAV_ITEMS = [
  { id: "dashboard", icon: "▦", label: "Dashboard" },
  { id: "products", icon: "◈", label: "Product Analysis" },
  { id: "sellers", icon: "♙", label: "Seller Analysis" },
  { id: "connectivity", icon: "◎", label: "Connectivity" },
  { id: "explorer", icon: "⌘", label: "Network Explorer" }
];

export default function Sidebar({ activePage, onNavigate }) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-icon">T</div>

        <div>
          <h2>TradeGraph</h2>
          <span>Market Network Analyzer</span>
        </div>
      </div>

      <p className="nav-heading">WORKSPACE</p>

      <nav className="navigation">
        {NAV_ITEMS.map((item) => (
          <a
            key={item.id}
            href={`#${item.id}`}
            className={`nav-link ${
              activePage === item.id ? "active" : ""
            }`}
            onClick={() => onNavigate(item.id)}
          >
            <span className="nav-icon">{item.icon}</span>
            {item.label}
          </a>
        ))}
      </nav>

      <div className="sidebar-bottom">
        <span className="status-dot" />

        <div>
          <strong>TradeGraph System</strong>
          <small>Market data analytics</small>
        </div>
      </div>
    </aside>
  );
}