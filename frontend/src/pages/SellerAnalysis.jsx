
import { useMemo, useState } from "react";

const API = "http://127.0.0.1:5000";

function SellerNetworkIllustration() {
  return (
    <svg
      className="seller-network-art"
      viewBox="0 0 300 190"
      role="img"
      aria-label="Seller network illustration"
    >
      <path
        d="M145 94 L83 42 M145 94 L225 45 M145 94 L235 137 M145 94 L70 145"
        fill="none"
        stroke="#73c9a8"
        strokeWidth="2"
      />

      <circle cx="145" cy="94" r="29" fill="#159467" />
      <rect x="130" y="82" width="30" height="24" rx="5" fill="#ffffff" />
      <path d="M127 82 L145 71 L163 82 Z" fill="#ffffff" />
      <path
        d="M137 88 V99 M145 88 V99 M153 88 V99"
        stroke="#159467"
        strokeWidth="2"
      />

      <circle cx="83" cy="42" r="19" fill="#e1f5eb" stroke="#72c9a5" strokeWidth="2" />
      <circle cx="225" cy="45" r="19" fill="#e1f5eb" stroke="#72c9a5" strokeWidth="2" />
      <circle cx="235" cy="137" r="19" fill="#e1f5eb" stroke="#72c9a5" strokeWidth="2" />
      <circle cx="70" cy="145" r="19" fill="#e1f5eb" stroke="#72c9a5" strokeWidth="2" />

      <circle cx="83" cy="38" r="5" fill="#087c61" />
      <path d="M75 51 Q83 40 91 51" fill="#087c61" />

      <rect x="218" y="38" width="14" height="13" rx="2" fill="none" stroke="#087c61" strokeWidth="2" />
      <path d="M218 42 L225 35 L232 42" fill="none" stroke="#087c61" strokeWidth="2" />

      <path d="M227 133 H243 L240 144 H230 Z" fill="none" stroke="#087c61" strokeWidth="1.8" />
      <path d="M62 140 H78 V151 H62 Z M66 136 H74 V140 H66 Z" fill="none" stroke="#087c61" strokeWidth="2" />

      <circle cx="190" cy="15" r="3" fill="#a8ddc4" />
      <circle cx="275" cy="90" r="4" fill="#a8ddc4" />
      <circle cx="35" cy="88" r="3" fill="#a8ddc4" />
    </svg>
  );
}

export default function SellerAnalysis() {
  const [sellerId, setSellerId] = useState("");
  const [seller, setSeller] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  // Dropdown states
  const [showDropdown, setShowDropdown] = useState(false);
  const [sellerList, setSellerList] = useState([]);
  const [loadingList, setLoadingList] = useState(false);
  const [listLoaded, setListLoaded] = useState(false);

  // Load all seller IDs when arrow is clicked
  async function toggleSellerDropdown() {
    if (showDropdown) {
      setShowDropdown(false);
      return;
    }

    setShowDropdown(true);

    if (listLoaded) return;

    setLoadingList(true);
    setError("");

    try {
      const response = await fetch(
        `${API}/api/entity-list?type=Seller`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.error || "Unable to load seller list."
        );
      }

      setSellerList(data);
      setListLoaded(true);
    } catch (err) {
      setError(err.message || "Unable to load seller IDs.");
    } finally {
      setLoadingList(false);
    }
  }

  function selectSeller(id) {
    setSellerId(id);
    setShowDropdown(false);
    setSeller(null);
    setError("");
  }

  async function searchSeller(event) {
    event.preventDefault();

    if (!sellerId.trim()) {
      setError("Enter a Seller ID to search.");
      setSeller(null);
      return;
    }

    setBusy(true);
    setError("");
    setSeller(null);
    setShowDropdown(false);

    try {
      const response = await fetch(
        `${API}/api/search-node?type=Seller&id=${encodeURIComponent(
          sellerId.trim()
        )}`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.error || data.message || "Seller not found."
        );
      }

      setSeller(data);
    } catch (err) {
      setError(err.message || "Unable to search seller.");
    } finally {
      setBusy(false);
    }
  }

  function clearSearch() {
    setSellerId("");
    setSeller(null);
    setError("");
    setShowDropdown(false);
  }

  const relationshipTypes = useMemo(() => {
    if (!seller || !Array.isArray(seller.neighbors)) {
      return [];
    }

    const types = seller.neighbors
      .map((neighbor) => neighbor.node_type || neighbor.relation)
      .filter(Boolean);

    return [...new Set(types)];
  }, [seller]);

  const totalNeighbors =
    seller?.total_neighbors ??
    seller?.neighbors?.length ??
    0;

  return (
    <div className="seller-analysis-page">

      {/* Seller Introduction */}
      <div className="section-intro seller-intro">
        <div>
          <span className="section-kicker">SELLER INSIGHTS</span>
          <h2>Explore Seller Connections</h2>
          <p>
            Search for a seller to view its graph degree and
            neighboring entities.
          </p>
        </div>

        <SellerNetworkIllustration />
      </div>

      {/* Seller Lookup */}
      <section className="panel seller-search-panel">
        <div className="panel-heading">
          <div className="seller-heading-title">
            <span className="seller-heading-icon">▣</span>

            <div>
              <h2>Seller Lookup</h2>
              <p>Uses the existing Seller node search API</p>
            </div>
          </div>

          <span className="panel-tag">⌁ SELLER</span>
        </div>

        <form className="seller-search-form" onSubmit={searchSeller}>
          <label htmlFor="seller-id">Seller ID</label>

          <div className="seller-search-row">
            <div
              className="seller-input-wrap"
              style={{ position: "relative" }}
            >
              <span className="seller-search-icon">⌕</span>

              <input
                id="seller-id"
                type="text"
                value={sellerId}
                onChange={(e) => setSellerId(e.target.value)}
                placeholder="Enter or select Seller ID"
                autoComplete="off"
              />

              {/* Dropdown Arrow */}
              <button
                type="button"
                onClick={toggleSellerDropdown}
                aria-label="Show seller IDs"
                title="Show all seller IDs"
                style={{
                  position: "absolute",
                  right: "10px",
                  top: "50%",
                  transform: "translateY(-50%)",
                  border: "none",
                  background: "transparent",
                  cursor: "pointer",
                  fontSize: "18px",
                  padding: "5px 10px",
                  color: "#159467"
                }}
              >
                {showDropdown ? "▲" : "▼"}
              </button>

              {/* Seller ID Dropdown */}
              {showDropdown && (
                <div
                  style={{
                    position: "absolute",
                    top: "calc(100% + 6px)",
                    left: 0,
                    right: 0,
                    maxHeight: "230px",
                    overflowY: "auto",
                    background: "#ffffff",
                    border: "1px solid #d5e5dc",
                    borderRadius: "8px",
                    boxShadow: "0 5px 15px rgba(0,0,0,0.12)",
                    zIndex: 1000
                  }}
                >
                  {loadingList ? (
                    <div style={{ padding: "12px" }}>
                      Loading seller IDs...
                    </div>
                  ) : sellerList.length > 0 ? (
                    sellerList.map((item) => (
                      <button
                        key={item.entity_id}
                        type="button"
                        onClick={() => selectSeller(item.entity_id)}
                        style={{
                          display: "flex",
                          justifyContent: "space-between",
                          alignItems: "center",
                          width: "100%",
                          padding: "10px 14px",
                          border: "none",
                          borderBottom: "1px solid #edf2ee",
                          background:
                            sellerId === item.entity_id
                              ? "#e1f5eb"
                              : "#ffffff",
                          cursor: "pointer",
                          textAlign: "left",
                          color: "#234b3b"
                        }}
                      >
                        <span>{item.entity_id}</span>
                        <small>Degree: {item.degree}</small>
                      </button>
                    ))
                  ) : (
                    <div style={{ padding: "12px" }}>
                      No seller IDs found.
                    </div>
                  )}
                </div>
              )}
            </div>

            <button
              className="primary-button seller-submit-button"
              type="submit"
              disabled={busy}
            >
              <span>⌕</span>
              {busy ? "Searching..." : "Search Seller"}
            </button>

            <button
              className="secondary-button seller-clear-button"
              type="button"
              onClick={clearSearch}
            >
              ↻ Clear
            </button>
          </div>
        </form>

        {error && (
          <div className="inline-error">{error}</div>
        )}
      </section>

      {/* Dynamic Seller Insight Cards */}
      <section className="seller-insight-cards">

        <article className="seller-insight-card">
          <span className="seller-insight-icon">⌘</span>

          <div>
            <h3>Node Degree</h3>
            <strong className="seller-insight-value">
              {seller ? formatNumber(seller.degree) : "—"}
            </strong>
            <p>
              {seller
                ? "Total graph connections"
                : "Find number of connections"}
            </p>
          </div>
        </article>

        <article className="seller-insight-card">
          <span className="seller-insight-icon">♧</span>

          <div>
            <h3>Neighbor Entities</h3>
            <strong className="seller-insight-value">
              {seller ? formatNumber(totalNeighbors) : "—"}
            </strong>
            <p>
              {seller
                ? "Connected graph nodes"
                : "View connected buyers and products"}
            </p>
          </div>
        </article>

        <article className="seller-insight-card">
          <span className="seller-insight-icon">⌁</span>

          <div>
            <h3>Market Relationship</h3>
            <strong className="seller-insight-value seller-relation-value">
              {seller
                ? relationshipTypes.length > 0
                  ? relationshipTypes.join(" / ")
                  : "No relationships"
                : "—"}
            </strong>
            <p>
              {seller
                ? "Actual neighboring entity types"
                : "Analyze seller's network in the market"}
            </p>
          </div>
        </article>

      </section>

      {/* Seller Connections Table */}
      {seller && (
        <section className="panel seller-connections-panel">

          <div className="panel-heading">
            <div>
              <h2>Seller Connections</h2>
              <p>
                Neighbor information returned by the graph search
              </p>
            </div>
          </div>

          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Entity</th>
                  <th>Entity ID</th>
                  <th>Relationship</th>
                </tr>
              </thead>

              <tbody>
                {(seller.neighbors || []).map((neighbor, index) => (
                  <tr key={`${neighbor.node_id}-${index}`}>
                    <td>{neighbor.node_type}</td>

                    <td className="table-id">
                      {neighbor.display_id || neighbor.node_id}
                    </td>

                    <td>{neighbor.relation || "Connected"}</td>
                  </tr>
                ))}

                {(!seller.neighbors ||
                  seller.neighbors.length === 0) && (
                  <tr>
                    <td colSpan="3">
                      No neighboring entities were returned for this seller.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>
      )}

    </div>
  );
}

function formatNumber(value) {
  return value == null
    ? "—"
    : Number(value).toLocaleString("en-IN");
}
