import { useEffect, useRef, useState } from "react";
import ForceGraph2D from "react-force-graph-2d";

const API = "http://127.0.0.1:5000";

const COLORS = {
  Buyer: "#39977d",
  Seller: "#e05252",
  Product: "#d69b45",
};

function NetworkExplorer() {
  const [type, setType] = useState("Product");
  const [entityId, setEntityId] = useState("");
  const [nodeData, setNodeData] = useState(null);

  const [entitySuggestions, setEntitySuggestions] = useState([]);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [selectedEntity, setSelectedEntity] = useState(null);

  const [entityList, setEntityList] = useState([]);
  const [showEntityDropdown, setShowEntityDropdown] = useState(false);
  const [loadingEntityList, setLoadingEntityList] = useState(false);
  const [entityListLoaded, setEntityListLoaded] = useState(false);

  const [graphData, setGraphData] = useState({
    nodes: [],
    links: [],
  });

  const [traversalGraphData, setTraversalGraphData] = useState({
    nodes: [],
    links: [],
  });

  const [algorithm, setAlgorithm] = useState("BFS");
  const [traversal, setTraversal] = useState([]);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [graphWidth, setGraphWidth] = useState(800);

  const graphContainerRef = useRef(null);

  // Responsive graph width
  useEffect(() => {
    const element = graphContainerRef.current;
    if (!element) return;

    const observer = new ResizeObserver((entries) => {
      setGraphWidth(Math.max(300, entries[0].contentRect.width));
    });

    observer.observe(element);
    return () => observer.disconnect();
  }, []);

  // Load entity list when dropdown arrow is clicked
  const toggleEntityDropdown = async () => {
    if (showEntityDropdown) {
      setShowEntityDropdown(false);
      return;
    }

    setShowEntityDropdown(true);

    if (entityListLoaded) return;

    setLoadingEntityList(true);
    setMessage("");

    try {
      const response = await fetch(
        `${API}/api/entity-list?type=${type}`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.error || "Unable to load entity list."
        );
      }

      // Show only first 100 Buyer IDs.
      // Seller and Product lists remain unchanged.
      const limitedData =
        type === "Buyer" ? data.slice(0, 100) : data;

      setEntityList(limitedData);
      setEntityListLoaded(true);

    } catch (error) {
      setEntityList([]);
      setMessage(
        error.message || "Unable to load entity list."
      );
    } finally {
      setLoadingEntityList(false);
    }
  };

  // Select entity from dropdown
  const selectEntity = (entity) => {
    setEntityId(entity.entity_id);
    setSelectedEntity(entity);
    setShowEntityDropdown(false);
    setMessage("");
  };

  // Search selected node
  const searchNode = async (event) => {
    if (event) event.preventDefault();

    if (!entityId.trim()) {
      setMessage("Please select or enter a valid entity ID.");
      return;
    }

    setLoading(true);
    setMessage("");
    setNodeData(null);
    setTraversal([]);

    setGraphData({
      nodes: [],
      links: [],
    });

    setTraversalGraphData({
      nodes: [],
      links: [],
    });

    setShowSuggestions(false);
    setShowEntityDropdown(false);

    try {
      const response = await fetch(
        `${API}/api/search-node?type=${type}&id=${encodeURIComponent(
          entityId.trim()
        )}`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.error || data.message || "Node not found."
        );
      }

      setNodeData(data);

      const nodes = [
        {
          id: data.node_id,
          type: data.node_type,
          degree: data.degree,
          isSelected: true,
          fx: 0,
          fy: 0,
        },

        ...data.neighbors.map((neighbor) => ({
          id: neighbor.node_id,
          type: neighbor.node_type,
          degree: neighbor.degree ?? null,
          isSelected: false,
        })),
      ];

      const links = data.neighbors.map((neighbor) => ({
        source: data.node_id,
        target: neighbor.node_id,
        relation: neighbor.relation || "connected",
      }));

      setGraphData({
        nodes,
        links,
      });

    } catch (error) {
      setMessage(error.message || "Unable to search node.");
    } finally {
      setLoading(false);
    }
  };

  // Run BFS or DFS
  const runTraversal = async () => {
    if (!nodeData) return;

    setLoading(true);
    setMessage("");
    setTraversal([]);

    setTraversalGraphData({
      nodes: [],
      links: [],
    });

    try {
      const response = await fetch(
        `${API}/api/traversal?node=${encodeURIComponent(
          nodeData.node_id
        )}&algorithm=${algorithm}&max_nodes=30&max_depth=3`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Traversal failed.");
      }

      const order = data.traversal_order || [];

      setTraversal(order);

      const nodes = order.map((node) => ({
        id: node.node_id,
        type: node.node_type,
        degree: node.degree,
        displayId: node.display_id || node.node_id,
        isSelected: node.node_id === nodeData.node_id,
      }));

      // Build adjacency
      const adjacency = new Map();

      nodes.forEach((node) => {
        adjacency.set(node.id, new Set());
      });

      (data.edges || []).forEach((edge) => {
        if (
          adjacency.has(edge.source) &&
          adjacency.has(edge.target)
        ) {
          adjacency.get(edge.source).add(edge.target);
          adjacency.get(edge.target).add(edge.source);
        }
      });

      // Build traversal tree
      const treeLinks = [];
      const startId = nodeData.node_id;

      for (let i = 0; i < order.length; i++) {
        const currentId = order[i].node_id;

        if (currentId === startId) continue;

        const earlierNeighbours = order
          .slice(0, i)
          .map((item) => item.node_id)
          .filter((previousId) =>
            adjacency.get(currentId)?.has(previousId)
          );

        const parentId =
          algorithm === "DFS"
            ? earlierNeighbours[earlierNeighbours.length - 1]
            : earlierNeighbours[0];

        if (parentId) {
          treeLinks.push({
            source: parentId,
            target: currentId,
            relation: "traversal",
          });
        }
      }

      setTraversalGraphData({
        nodes,
        links: treeLinks,
      });

    } catch (error) {
      setMessage(error.message || "Traversal failed.");
    } finally {
      setLoading(false);
    }
  };

  // Reset explorer
  const resetExplorer = () => {
    setEntityId("");
    setNodeData(null);
    setTraversal([]);
    setSelectedEntity(null);
    setEntitySuggestions([]);
    setShowSuggestions(false);

    setEntityList([]);
    setEntityListLoaded(false);
    setShowEntityDropdown(false);

    setGraphData({
      nodes: [],
      links: [],
    });

    setTraversalGraphData({
      nodes: [],
      links: [],
    });

    setMessage("");
  };

  // Draw graph nodes
  const drawNode = (node, ctx) => {
    const color = COLORS[node.type] || "#888888";

    const radius =
      node.isSelected ||
      node.type === "Seller" ||
      node.type === "Product"
        ? 9
        : 6;

    ctx.beginPath();
    ctx.arc(node.x, node.y, radius, 0, 2 * Math.PI);

    ctx.fillStyle = color;
    ctx.fill();

    ctx.lineWidth = node.isSelected ? 2.5 : 1.5;

    ctx.strokeStyle = node.isSelected
      ? "#174d3a"
      : "#ffffff";

    ctx.stroke();
  };

  return (
    <div className="explorer">

      {/* Search Card */}
      <section className="explorer-search-card">

        <div className="explorer-header">
          <div>
            <span className="explorer-eyebrow">
              NETWORK ANALYTICS
            </span>

            <h2>Market Network Explorer</h2>

            <p>
              Discover relationships between Buyers, Sellers and Products.
            </p>
          </div>

          <span className="explorer-badge">
            <span className="explorer-live-dot"></span>
            INTERACTIVE GRAPH
          </span>
        </div>

        {/* Search Controls */}
        <form className="explorer-controls" onSubmit={searchNode}>

          <div className="explorer-field explorer-type-field">

            <label htmlFor="entity-type">
              <span className="field-symbol">◇</span>
              Entity Type
            </label>

            <select
              id="entity-type"
              value={type}
              onChange={(e) => {
                setType(e.target.value);
                setEntityId("");
                setSelectedEntity(null);
                setNodeData(null);
                setEntitySuggestions([]);
                setShowSuggestions(false);

                setEntityList([]);
                setEntityListLoaded(false);
                setShowEntityDropdown(false);

                setMessage("");
              }}
            >
              <option value="Product">Product</option>
              <option value="Buyer">Buyer</option>
              <option value="Seller">Seller</option>
            </select>

          </div>

          {/* Search Field */}
          <div
            className="explorer-field explorer-search-field product-search-wrapper"
            style={{ position: "relative" }}
          >

            <label htmlFor="entity-id">
              <span className="field-symbol">▥</span>
              {`Search ${type}`}
            </label>

            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: "10px",
                position: "relative",
              }}
            >

              <input
                id="entity-id"
                value={entityId}
                onChange={(e) => {
                  setEntityId(e.target.value);
                  setSelectedEntity(null);
                  setShowEntityDropdown(false);
                }}
                placeholder={
                  type === "Product"
                    ? "Search by Product ID or Category..."
                    : `Search by ${type} ID...`
                }
                autoComplete="off"
                style={{
                  flex: 1,
                  minWidth: 0,
                }}
              />

              {/* Dropdown Arrow */}
              <button
                type="button"
                onClick={toggleEntityDropdown}
                title={`Show all ${type} IDs`}
                aria-label={`Show all ${type} IDs`}
                style={{
                  width: "46px",
                  height: "48px",
                  flexShrink: 0,
                  border: "1px solid #b8dcca",
                  borderRadius: "9px",
                  background: "#ffffff",
                  color: "#087c61",
                  fontSize: "18px",
                  cursor: "pointer",
                }}
              >
                {showEntityDropdown ? "▲" : "▼"}
              </button>

            </div>

            {/* Entity Dropdown */}
            {showEntityDropdown && (

              <div
                className="product-suggestions"
                style={{
                  position: "absolute",
                  top: "100%",
                  left: 0,
                  right: 0,
                  maxHeight: "250px",
                  overflowY: "auto",
                  zIndex: 1000,
                  background: "#ffffff",
                }}
              >

                {loadingEntityList ? (

                  <div style={{ padding: "12px" }}>
                    Loading {type} IDs...
                  </div>

                ) : entityList.length > 0 ? (

                  <>
                    {entityList.map((entity) => (

                      <button
                        type="button"
                        className="product-suggestion-item"
                        key={`${type}-${entity.entity_id}`}
                        onClick={() => selectEntity(entity)}
                      >

                        <div>
                          <strong>{entity.entity_id}</strong>
                          <small>{type} ID</small>
                        </div>

                        <span>
                          {entity.degree} connections
                        </span>

                      </button>

                    ))}

                    {type === "Buyer" && entityList.length === 100 && (
                      <div
                        style={{
                          padding: "10px 12px",
                          textAlign: "center",
                          color: "#6b8580",
                          fontSize: "12px",
                          borderTop: "1px solid #e5eee9",
                        }}
                      >
                        Showing first 100 Buyer IDs.
                      </div>
                    )}
                  </>

                ) : (

                  <div style={{ padding: "12px" }}>
                    No {type} IDs found.
                  </div>

                )}

              </div>

            )}

          </div>

          <button
            type="submit"
            className="explorer-search-btn"
            disabled={loading}
          >
            <span className="search-button-icon">⌕</span>
            {loading ? "Searching..." : "Search Node"}
          </button>

          <button
            type="button"
            className="explorer-reset-btn"
            onClick={resetExplorer}
            disabled={loading}
          >
            <span>↻</span>
            Reset
          </button>

        </form>

      </section>

      {/* Error Message */}
      {message && (
        <div className="explorer-message">
          {message}
        </div>
      )}

      {/* Selected Product Details */}
      {nodeData && nodeData.node_type === "Product" && (

        <section className="product-details-panel">

          <div className="product-details-heading">

            <div>
              <span className="explorer-eyebrow">
                SELECTED PRODUCT DETAILS
              </span>

              <h3>Product Overview</h3>
            </div>

            <span className="product-available-badge">
              Available
            </span>

          </div>

          <div className="product-identity">

            <span>PRODUCT ID</span>

            <h2>{nodeData.display_id || entityId}</h2>

            <p>
              Category: {nodeData.category || "Uncategorized / Unknown"}
            </p>

          </div>

          <div className="product-metrics-grid">

            <div className="product-metric-card">
              <span>Product Demand</span>

              <strong>
                {Number(nodeData.product_demand || 0).toLocaleString("en-IN")}
              </strong>

              <small>Order-item entries</small>
            </div>

            <div className="product-metric-card">
              <span>Connected Buyers</span>

              <strong>
                {Number(nodeData.connected_buyers || 0).toLocaleString("en-IN")}
              </strong>

              <small>Unique buyers</small>
            </div>

            <div className="product-metric-card">
              <span>Connected Sellers</span>

              <strong>
                {Number(nodeData.connected_sellers || 0).toLocaleString("en-IN")}
              </strong>

              <small>Unique sellers</small>
            </div>

          </div>

        </section>
      )}

      {/* Selected Buyer / Seller Information */}
      {nodeData && nodeData.node_type !== "Product" && (

        <div className="explorer-info-grid">

          <div className="explorer-info-card">
            <span>Selected Node</span>
            <strong>{nodeData.node_type}</strong>
            <small>Entity category</small>
          </div>

          <div className="explorer-info-card">
            <span>Node Degree</span>
            <strong>{nodeData.degree}</strong>
            <small>Number of unique connections</small>
          </div>

          <div className="explorer-info-card">
            <span>Total Neighbors</span>
            <strong>{nodeData.total_neighbors}</strong>
            <small>Connected nodes</small>
          </div>

          <div className="explorer-info-card explorer-id-card">
            <span>Node ID</span>

            <strong title={nodeData.node_id}>
              {nodeData.display_id || nodeData.node_id}
            </strong>

            <small>Selected entity identifier</small>
          </div>

        </div>
      )}

      {/* NETWORK VISUALIZATION */}
      <div className="explorer-graph-panel">

        <div className="explorer-panel-heading">

          <div>
            <h3>Network Visualization</h3>

            <p>
              Explore nodes and their relationships visually.
            </p>
          </div>

          <span className="explorer-node-count">
            {graphData.nodes.length} Nodes · {graphData.links.length} Edges
          </span>

        </div>

        {/* Graph Legend */}
        <div className="explorer-legend">

          <span>
            <i style={{ background: COLORS.Buyer }}></i>
            Buyer
          </span>

          <span>
            <i style={{ background: COLORS.Seller }}></i>
            Seller
          </span>

          <span>
            <i style={{ background: COLORS.Product }}></i>
            Product
          </span>

        </div>

        {/* Initial Network Graph */}
        <div className="graph-container" ref={graphContainerRef}>

          {graphData.nodes.length > 0 ? (

            <ForceGraph2D
              graphData={graphData}
              width={graphWidth}
              height={430}
              nodeId="id"

              nodeLabel={(node) =>
                `${node.type}: ${node.id}\nDegree: ${
                  node.degree ?? "Not available"
                }${node.isSelected ? "\nSelected Node" : ""}`
              }

              nodeColor={(node) =>
                COLORS[node.type] || "#888888"
              }

              nodeVal={(node) =>
                node.isSelected ? 12 : 6
              }

              nodeCanvasObject={drawNode}
              nodeCanvasObjectMode={() => "replace"}

              linkColor={() => "#a9c9b9"}
              linkWidth={1.8}
              linkDirectionalParticles={2}
              linkDirectionalParticleWidth={2}

              backgroundColor="#fbfdfb"
              cooldownTicks={100}

              onNodeClick={(node) => {
                setEntityId(
                  node.id.replace(`${node.type}_`, "")
                );

                setType(node.type);
                setNodeData(null);
                setSelectedEntity(null);
                setEntityList([]);
                setEntityListLoaded(false);
                setShowEntityDropdown(false);
                setMessage("");
              }}
            />

          ) : (

            <div className="graph-placeholder">

              <div
                className="graph-placeholder-icon"
                aria-hidden="true"
              >

                <svg
                  viewBox="0 0 64 64"
                  width="54"
                  height="54"
                  fill="none"
                  stroke="#36a77e"
                  strokeWidth="2.5"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                >

                  <path d="M15 40 L31 29 L48 17" />
                  <path d="M31 29 L48 47" />
                  <path d="M31 29 L23 10" />

                  <circle cx="15" cy="40" r="6" fill="#ffffff" />
                  <circle cx="31" cy="29" r="6" fill="#ffffff" />
                  <circle cx="48" cy="17" r="6" fill="#ffffff" />
                  <circle cx="48" cy="47" r="6" fill="#ffffff" />
                  <circle cx="23" cy="10" r="6" fill="#ffffff" />

                </svg>

              </div>

              <h3>Your network will appear here</h3>

              <p>
                Search a Buyer, Seller or Product ID to explore its connections.
              </p>

            </div>

          )}

        </div>

        <p className="graph-hint">
          Tip: Drag nodes to rearrange the graph and hover over nodes to view their details.
        </p>

      </div>

      {/* GRAPH TRAVERSAL SECTION */}
      {nodeData && (

        <div className="traversal-section">

          <div className="explorer-panel-heading">

            <div>
              <h3>Graph Traversal</h3>

              <p>
                Explore connected nodes using graph traversal algorithms.
              </p>
            </div>

          </div>

          {/* Traversal Controls */}
          <div className="traversal-controls">

            <div className="explorer-field">

              <label htmlFor="traversal-algorithm">
                Select Algorithm
              </label>

              <select
                id="traversal-algorithm"
                value={algorithm}
                onChange={(e) => setAlgorithm(e.target.value)}
              >

                <option value="BFS">
                  Breadth First Search (BFS)
                </option>

                <option value="DFS">
                  Depth First Search (DFS)
                </option>

              </select>

            </div>

            <button
              className="explorer-traversal-btn"
              onClick={runTraversal}
              disabled={loading}
            >
              {loading ? "Processing..." : `Run ${algorithm}`}
            </button>

          </div>

          {/* BFS / DFS Traversal Graph */}
          {traversalGraphData.nodes.length > 0 && (

            <div className="explorer-graph-panel traversal-graph-panel">

              <div className="explorer-panel-heading">

                <div>
                  <h3>{algorithm} Traversal Visualization</h3>

                  <p>
                    Tree-like view of nodes explored from the selected starting node.
                  </p>
                </div>

                <span className="explorer-node-count">
                  {traversalGraphData.nodes.length} Nodes · {traversalGraphData.links.length} Connections
                </span>

              </div>

              {/* Traversal Graph Legend */}
              <div className="explorer-legend">

                <span>
                  <i style={{ background: COLORS.Buyer }}></i>
                  Buyer
                </span>

                <span>
                  <i style={{ background: COLORS.Seller }}></i>
                  Seller
                </span>

                <span>
                  <i style={{ background: COLORS.Product }}></i>
                  Product
                </span>

              </div>

              {/* Traversal Graph */}
              <div className="graph-container">

                <ForceGraph2D
                  graphData={traversalGraphData}
                  width={graphWidth}
                  height={430}
                  nodeId="id"

                  dagMode="td"
                  dagLevelDistance={85}

                  nodeLabel={(node) =>
                    `${node.type}: ${node.displayId || node.id}\nDegree: ${
                      node.degree ?? "Not available"
                    }${node.isSelected ? "\nStarting Node" : ""}`
                  }

                  nodeColor={(node) =>
                    COLORS[node.type] || "#888888"
                  }

                  nodeVal={(node) =>
                    node.isSelected ? 12 : 6
                  }

                  nodeCanvasObject={drawNode}
                  nodeCanvasObjectMode={() => "replace"}

                  linkColor={() => "#a9c9b9"}
                  linkWidth={2}

                  backgroundColor="#fbfdfb"
                  cooldownTicks={100}
                />

              </div>

              <p className="graph-hint">
                Starting node is highlighted with a dark green border. Hover over nodes to view details.
              </p>

            </div>
          )}

          {/* Traversal Results */}
          {traversal.length > 0 && (

            <div className="traversal-results">

              <div className="traversal-result-heading">

                <strong>
                  {algorithm} Traversal Results
                </strong>

                <span>
                  {traversal.length} Nodes Visited
                </span>

              </div>

              <div className="traversal-list">

                {traversal.map((node, index) => (

                  <div
                    className="traversal-item"
                    key={node.node_id}
                  >

                    <span className="traversal-number">
                      {index + 1}
                    </span>

                    <div className="traversal-node-details">

                      <strong>
                        <i
                          style={{
                            background:
                              COLORS[node.node_type] || "#888",
                          }}
                        ></i>

                        {node.node_type}
                      </strong>

                      <small>
                        {node.display_id || node.node_id}
                      </small>

                    </div>

                    <span className="traversal-degree">
                      Degree: {node.degree}
                    </span>

                  </div>

                ))}

              </div>

            </div>
          )}

        </div>
      )}

    </div>
  );
}

export default NetworkExplorer;