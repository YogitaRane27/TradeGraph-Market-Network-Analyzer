export default function Header({ title, subtitle, breadcrumb }) {
  return (
    <header className="topbar">
      <div>
        <span className="breadcrumb">{breadcrumb}</span>
        <h1>{title}</h1>
        <p>{subtitle}</p>
      </div>

      <div className="topbar-right">
        <span className="live-dot" />
        <span>System Online</span>
      </div>
    </header>
  );
}