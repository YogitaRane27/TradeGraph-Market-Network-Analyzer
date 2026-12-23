
import { useMemo, useState } from "react";

function formatNumber(value) {
  return Number(value ?? 0).toLocaleString("en-IN");
}

const DONUT_COLORS = [
  "#08794f",
  "#159467",
  "#36a77e",
  "#65b991",
  "#8bc9a5"
];

function DonutPanel({ title, subtitle, items, nameKey, type }) {
  const topItems = items.slice(0, 5);

  const total = topItems.reduce(
    (sum, item) => sum + (Number(item.order_item_entries) || 0),
    0
  );

  let accumulated = 0;

  const segments = topItems.map((item, index) => {
    const value = Number(item.order_item_entries) || 0;
    const percentage = total > 0 ? (value / total) * 100 : 0;

    const segment = {
      ...item,
      value,
      percentage,
      color: DONUT_COLORS[index],
      offset: accumulated
    };

    accumulated += percentage;
    return segment;
  });

  return (
    <section className="product-panel category-visual-panel green-panel-border">
      <div className="product-panel-heading">
        <div>
          <h2>{title}</h2>
          <p>{subtitle}</p>
        </div>

        <span className="product-top-tag">TOP 5</span>
      </div>

      {topItems.length === 0 ? (
        <div className="product-empty">No demand data available.</div>
      ) : (
        <div className="category-donut-layout">
          <div className="category-donut">
            <svg
              viewBox="0 0 180 180"
              role="img"
              aria-label={`${title} donut chart`}
            >
              <circle
                cx="90"
                cy="90"
                r="68"
                fill="none"
                stroke="#edf3ef"
                strokeWidth="23"
              />

              {segments.map((item) => (
                <circle
                  key={item[nameKey]}
                  cx="90"
                  cy="90"
                  r="68"
                  fill="none"
                  stroke={item.color}
                  strokeWidth="23"
                  strokeDasharray={`${(item.percentage / 100) * 427.26} 427.26`}
                  strokeDashoffset={`${-(item.offset / 100) * 427.26}`}
                  transform="rotate(-90 90 90)"
                  className="donut-segment"
                />
              ))}
            </svg>

            <div className="category-donut-center">
              <strong>{formatNumber(total)}</strong>
              <span>Top 5 Entries</span>
            </div>
          </div>

          <div className="category-legend">
            {segments.map((item) => {
              const itemName =
                type === "category"
                  ? String(item[nameKey] ?? "Unknown").replaceAll("_", " ")
                  : String(item[nameKey] ?? "Unknown");

              return (
                <div className="category-legend-row" key={item[nameKey]}>
                  <span
                    className="category-legend-dot"
                    style={{ background: item.color }}
                  />

                  <span className="category-legend-name" title={itemName}>
                    {itemName}
                  </span>

                  <strong>{formatNumber(item.value)}</strong>
                  <small>{item.percentage.toFixed(1)}%</small>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </section>
  );
}

export default function ProductAnalysis({
  products = [],
  categories = []
}) {
  const [searchTerm, setSearchTerm] = useState("");

  const topProducts = useMemo(
    () => products.slice(0, 5),
    [products]
  );

  const maxProduct = Math.max(
    ...topProducts.map((item) => Number(item.order_item_entries) || 0),
    1
  );

  const displayedProductTotal = topProducts.reduce(
    (sum, item) => sum + (Number(item.order_item_entries) || 0),
    0
  );

  const filteredProducts = useMemo(() => {
    const query = searchTerm.trim().toLowerCase();

    if (!query) return topProducts;

    return topProducts.filter((item) =>
      String(item.product_id).toLowerCase().includes(query)
    );
  }, [topProducts, searchTerm]);

  return (
    <div className="product-analysis-page">

      {/* Top Products and Category Demand */}
      <div className="product-analysis-grid">

        <DonutPanel
          title="Top Products"
          subtitle="Most frequently ordered products based on order entries"
          items={products}
          nameKey="product_id"
          type="product"
        />

        <DonutPanel
          title="Category Demand"
          subtitle="Order-item distribution across product categories"
          items={categories}
          nameKey="category"
          type="category"
        />

      </div>

      {/* Product Demand Details */}
      <section className="product-details-panel">
        <div className="product-details-heading">
          <div>
            <h2>Product Demand Details</h2>
            <p>Detailed list of products and their demand (order entries)</p>
          </div>

          <div className="product-table-search">
            <span>⌕</span>
            <input
              type="text"
              value={searchTerm}
              onChange={(event) => setSearchTerm(event.target.value)}
              placeholder="Search Product ID..."
              aria-label="Search Product ID"
            />
          </div>
        </div>

        {filteredProducts.length === 0 ? (
          <div className="product-empty">
            No matching product found.
          </div>
        ) : (
          <div className="product-table-wrap">
            <table className="product-demand-table">
              <thead>
                <tr>
                  <th>Rank</th>
                  <th>Product ID</th>
                  <th>Order-item Entries</th>
                  <th>Demand Share</th>
                  <th>Visual Demand</th>
                </tr>
              </thead>

              <tbody>
                {filteredProducts.map((item) => {
                  const originalIndex = topProducts.findIndex(
                    (product) => product.product_id === item.product_id
                  );

                  const value = Number(item.order_item_entries) || 0;

                  const share =
                    displayedProductTotal > 0
                      ? (value / displayedProductTotal) * 100
                      : 0;

                  const relativeDemand = (value / maxProduct) * 100;

                  return (
                    <tr key={item.product_id}>
                      <td>
                        <span className={`product-table-rank rank-${originalIndex + 1}`}>
                          {originalIndex + 1}
                        </span>
                      </td>

                      <td>
                        <span
                          className="product-table-id"
                          title={item.product_id}
                        >
                          {item.product_id}
                        </span>
                      </td>

                      <td className="product-table-count">
                        {formatNumber(value)}
                      </td>

                      <td className="product-share">
                        {share.toFixed(2)}%
                      </td>

                      <td>
                        <div className="product-table-demand">
                          <div className="product-table-track">
                            <div
                              className="product-table-fill"
                              style={{ width: `${relativeDemand}%` }}
                            />
                          </div>
                          <span>{relativeDemand.toFixed(1)}%</span>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}

        <div className="product-table-footer">
          <span>
            Showing {filteredProducts.length} of {topProducts.length} products
          </span>

          <span>
            Demand share is calculated within the displayed top products.
          </span>
        </div>
      </section>
    </div>
  );
}
