
from pathlib import Path
from collections import deque

import pandas as pd
import networkx as nx
import streamlit as st
import plotly.graph_objects as go


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="TradeGraph - Market Network Analyzer",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR / "dataset"

TRANSACTIONS_FILE = DATASET_DIR / "transactions.csv"
PRODUCTS_FILE = DATASET_DIR / "products_cleaned.csv"


# ==================================================
# 2. LOAD DATA
# ==================================================

@st.cache_data
def load_data():
    if not TRANSACTIONS_FILE.exists():
        raise FileNotFoundError(
            f"File not found: {TRANSACTIONS_FILE}"
        )

    transactions = pd.read_csv(TRANSACTIONS_FILE)

    if PRODUCTS_FILE.exists():
        products = pd.read_csv(PRODUCTS_FILE)
    else:
        products = pd.DataFrame()

    required_columns = [
        "Buyer_ID",
        "Seller_ID",
        "Product_ID"
    ]

    for column in required_columns:
        if column not in transactions.columns:
            raise ValueError(
                f"Required column missing: {column}"
            )

    return transactions, products


@st.cache_resource
def build_graph():
    transactions, _ = load_data()

    graph = nx.Graph()

    for buyer_id, seller_id, product_id in transactions[
        ["Buyer_ID", "Seller_ID", "Product_ID"]
    ].itertuples(index=False, name=None):

        buyer = f"Buyer_{buyer_id}"
        seller = f"Seller_{seller_id}"
        product = f"Product_{product_id}"

        graph.add_node(buyer, node_type="Buyer")
        graph.add_node(seller, node_type="Seller")
        graph.add_node(product, node_type="Product")

        graph.add_edge(buyer, seller)
        graph.add_edge(buyer, product)
        graph.add_edge(seller, product)

    return graph


try:
    transactions, products = load_data()
    graph = build_graph()

except Exception as error:
    st.error(f"Could not load project data: {error}")
    st.stop()


# ==================================================
# 3. HELPER FUNCTIONS
# ==================================================

def get_node_type(node):
    return graph.nodes[node].get("node_type", "Unknown")


def get_node_color(node):
    colors = {
        "Buyer": "#3498DB",
        "Seller": "#F39C12",
        "Product": "#2ECC71"
    }
    return colors.get(get_node_type(node), "#95A5A6")


def get_product_demand():
    return (
        transactions["Product_ID"]
        .value_counts()
        .rename_axis("Product_ID")
        .reset_index(name="Order_Item_Entries")
    )


def get_category_demand():
    if products.empty or "product_id" not in products.columns:
        return pd.DataFrame(
            columns=["Category", "Order_Item_Entries"]
        )

    if "product_category_name_english" in products.columns:
        category_column = "product_category_name_english"
    elif "product_category_name" in products.columns:
        category_column = "product_category_name"
    else:
        return pd.DataFrame(
            columns=["Category", "Order_Item_Entries"]
        )

    demand = transactions["Product_ID"].value_counts()

    demand_df = demand.rename(
        "Order_Item_Entries"
    ).reset_index()

    demand_df.columns = [
        "Product_ID",
        "Order_Item_Entries"
    ]

    product_categories = products[
        ["product_id", category_column]
    ].copy()

    product_categories.columns = [
        "Product_ID",
        "Category"
    ]

    product_categories["Category"] = (
        product_categories["Category"].fillna("Unknown Category")
    )

    merged = demand_df.merge(
        product_categories,
        on="Product_ID",
        how="left"
    )

    merged["Category"] = merged["Category"].fillna(
        "Unknown Category"
    )

    return (
        merged.groupby("Category")["Order_Item_Entries"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )


def make_network_figure(nodes, edges):
    figure = go.Figure()

    subgraph = graph.subgraph(nodes)

    if len(subgraph) == 0:
        return figure

    positions = nx.spring_layout(
        subgraph,
        seed=42
    )

    edge_x = []
    edge_y = []

    for source, target in edges:
        if source in positions and target in positions:
            x0, y0 = positions[source]
            x1, y1 = positions[target]

            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])

    figure.add_trace(
        go.Scatter(
            x=edge_x,
            y=edge_y,
            mode="lines",
            line=dict(width=1, color="#A0A0A0"),
            hoverinfo="none",
            name="Connections"
        )
    )

    node_x = []
    node_y = []
    node_colors = []
    node_hover = []
    node_labels = []

    for node in subgraph.nodes():
        x, y = positions[node]

        node_x.append(x)
        node_y.append(y)
        node_colors.append(get_node_color(node))
        node_labels.append(node)

        node_hover.append(
            f"Entity: {node}<br>"
            f"Type: {get_node_type(node)}<br>"
            f"Degree: {graph.degree(node)}"
        )

    figure.add_trace(
        go.Scatter(
            x=node_x,
            y=node_y,
            mode="markers+text",
            text=node_labels,
            textposition="top center",
            textfont=dict(size=9),
            hovertext=node_hover,
            hoverinfo="text",
            marker=dict(
                size=13,
                color=node_colors,
                line=dict(width=1, color="white")
            ),
            name="Entities"
        )
    )

    figure.update_layout(
        height=500,
        showlegend=False,
        margin=dict(l=10, r=10, t=20, b=10),
        xaxis=dict(visible=False),
        yaxis=dict(visible=False)
    )

    return figure


# ==================================================
# 4. BFS ALGORITHM
# ==================================================

def bfs_traversal(graph, start_node, limit):
    visited = set()
    traversal_order = []
    queue = deque([start_node])

    visited.add(start_node)

    while queue and len(traversal_order) < limit:
        current = queue.popleft()
        traversal_order.append(current)

        for neighbor in sorted(graph.neighbors(current)):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)

                if len(traversal_order) + len(queue) >= limit:
                    break

    return traversal_order


# ==================================================
# 5. DFS ALGORITHM
# ==================================================

def dfs_traversal(graph, start_node, limit):
    visited = set()
    traversal_order = []
    stack = [start_node]

    while stack and len(traversal_order) < limit:
        current = stack.pop()

        if current in visited:
            continue

        visited.add(current)
        traversal_order.append(current)

        neighbors = sorted(
            graph.neighbors(current),
            reverse=True
        )

        for neighbor in neighbors:
            if neighbor not in visited:
                stack.append(neighbor)

    return traversal_order


# ==================================================
# 6. MAIN TITLE
# ==================================================

st.title("📊 TradeGraph - Market Network Analyzer")

st.write(
    "Analyze buyers, sellers and products using "
    "Graph Theory and e-commerce transaction data."
)

st.caption(
    "Dataset: Olist E-commerce | "
    "Graph: Undirected Network"
)

st.divider()


# ==================================================
# 7. NETWORK STATISTICS
# ==================================================

st.header("1. Market Network Statistics")

total_vertices = graph.number_of_nodes()
total_edges = graph.number_of_edges()
total_components = nx.number_connected_components(graph)

largest_component_size = (
    max(
        len(component)
        for component in nx.connected_components(graph)
    )
    if total_vertices > 0
    else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Vertices", f"{total_vertices:,}")
col2.metric("Total Edges", f"{total_edges:,}")
col3.metric("Connected Components", f"{total_components:,}")
col4.metric("Largest Component", f"{largest_component_size:,}")

st.info(
    "Vertices represent Buyers, Sellers and Products. "
    "Edges represent relationships between entities."
)


# ==================================================
# 8. PRODUCT DEMAND
# ==================================================

st.divider()
st.header("2. Top 10 Products by Demand")

product_demand = get_product_demand()

if not product_demand.empty:
    top_products = product_demand.head(10)

    st.bar_chart(
        top_products.set_index("Product_ID")[
            "Order_Item_Entries"
        ]
    )

    st.dataframe(
        top_products,
        width="stretch",
        hide_index=True
    )

    st.caption(
        "Demand represents order-item entries, "
        "not revenue or actual units sold."
    )


# ==================================================
# 9. CATEGORY DEMAND
# ==================================================

st.divider()
st.header("3. Top 10 Product Categories")

category_demand = get_category_demand()

if not category_demand.empty:
    st.bar_chart(
        category_demand.set_index("Category")[
            "Order_Item_Entries"
        ]
    )

    st.dataframe(
        category_demand,
        width="stretch",
        hide_index=True
    )
else:
    st.warning("Category demand data is unavailable.")


# ==================================================
# 10. TOP CONNECTED ENTITIES
# ==================================================

st.divider()
st.header("4. Top 10 Connected Entities")

degrees = dict(graph.degree())

top_entities = sorted(
    degrees.items(),
    key=lambda item: item[1],
    reverse=True
)[:10]

top_entities_df = pd.DataFrame([
    {
        "Entity": node,
        "Type": get_node_type(node),
        "Degree": degree
    }
    for node, degree in top_entities
])

st.bar_chart(
    top_entities_df.set_index("Entity")["Degree"]
)

st.dataframe(
    top_entities_df,
    width="stretch",
    hide_index=True
)

st.caption(
    "Degree is the number of unique neighboring vertices."
)


# ==================================================
# 11. INTERACTIVE NETWORK GRAPH
# ==================================================

st.divider()
st.header("5. Interactive Market Network Graph")

top_node_names = [
    node for node, degree in top_entities
]

selected_top_node = st.selectbox(
    "Choose a top connected entity",
    top_node_names,
    key="interactive_top_node"
)

manual_node = st.text_input(
    "Or enter a complete entity name",
    placeholder="Example: Seller_4a3ca9315b744ce9f8e9374361493884",
    key="interactive_manual_node"
).strip()

selected_node = manual_node if manual_node else selected_top_node

if selected_node in graph:
    neighbors = sorted(
        list(graph.neighbors(selected_node)),
        key=lambda node: graph.degree(node),
        reverse=True
    )

    max_neighbors = st.slider(
        "Maximum neighbors to display",
        min_value=5,
        max_value=50,
        value=20,
        key="interactive_max_neighbors"
    )

    displayed_neighbors = neighbors[:max_neighbors]

    visible_nodes = [selected_node] + displayed_neighbors

    visible_edges = [
        (selected_node, neighbor)
        for neighbor in displayed_neighbors
    ]

    col1, col2, col3 = st.columns(3)

    col1.metric("Entity Degree", f"{graph.degree(selected_node):,}")
    col2.metric("Total Neighbors", f"{len(neighbors):,}")
    col3.metric("Displayed Neighbors", len(displayed_neighbors))

    st.plotly_chart(
        make_network_figure(visible_nodes, visible_edges),
        width="stretch"
    )

    neighbor_df = pd.DataFrame([
        {
            "Entity": node,
            "Type": get_node_type(node),
            "Degree": graph.degree(node)
        }
        for node in displayed_neighbors
    ])

    with st.expander("View Connected Entities"):
        st.dataframe(
            neighbor_df,
            width="stretch",
            hide_index=True
        )
else:
    st.warning("Entity not found. Check the entity name.")


# ==================================================
# 12. ENTITY SEARCH
# ==================================================

st.divider()
st.header("6. Entity Search & Graph Theory Analysis")

entity_type = st.selectbox(
    "Select entity type",
    ["Buyer", "Seller", "Product"],
    key="entity_search_type"
)

entity_id = st.text_input(
    f"Enter {entity_type} ID",
    placeholder="Paste the ID without the prefix",
    key="entity_search_id"
).strip()

if entity_id:
    search_entity = f"{entity_type}_{entity_id}"

    if search_entity in graph:
        neighbors = list(graph.neighbors(search_entity))

        st.success(f"{entity_type} found!")

        col1, col2, col3 = st.columns(3)

        col1.metric("Entity Degree", graph.degree(search_entity))
        col2.metric("Total Neighbors", len(neighbors))
        col3.metric("Entity Type", entity_type)

        neighbor_data = pd.DataFrame([
            {
                "Entity": node,
                "Type": get_node_type(node),
                "Degree": graph.degree(node)
            }
            for node in neighbors
        ])

        st.dataframe(
            neighbor_data,
            width="stretch",
            height=350,
            hide_index=True
        )

        st.download_button(
            "Download Connections as CSV",
            data=neighbor_data.to_csv(index=False).encode("utf-8"),
            file_name=f"{entity_type.lower()}_connections.csv",
            mime="text/csv"
        )
    else:
        st.warning(
            f"{search_entity} was not found. Check the ID."
        )
else:
    st.info("Enter an entity ID to search the network.")


# ==================================================
# 13. BFS AND DFS GRAPH TRAVERSAL
# ==================================================

st.divider()
st.header("7. BFS & DFS Graph Traversal")

st.write(
    "Explore the market network from a starting Buyer, Seller or Product "
    "using Breadth-First Search (BFS) and Depth-First Search (DFS)."
)

st.markdown(
    """
    - **BFS:** Visits nearby vertices first, level by level.
    - **DFS:** Follows one path as far as possible before backtracking.
    """
)

traversal_type = st.selectbox(
    "Starting entity type",
    ["Buyer", "Seller", "Product"],
    key="traversal_entity_type"
)

traversal_id = st.text_input(
    "Starting entity ID",
    placeholder="Enter ID without Buyer_, Seller_ or Product_",
    key="traversal_entity_id"
).strip()

traversal_limit = st.slider(
    "Maximum vertices to visit",
    min_value=10,
    max_value=500,
    value=100,
    step=10
)

if st.button("Run BFS and DFS", type="primary"):
    start_node = f"{traversal_type}_{traversal_id}"

    if not traversal_id:
        st.warning("Please enter a starting entity ID.")

    elif start_node not in graph:
        st.error(
            f"{start_node} was not found. Check the entity type and ID."
        )

    else:
        bfs_order = bfs_traversal(
            graph,
            start_node,
            traversal_limit
        )

        dfs_order = dfs_traversal(
            graph,
            start_node,
            traversal_limit
        )

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("BFS Results")
            st.metric("Vertices Visited", len(bfs_order))

            bfs_df = pd.DataFrame({
                "Visit Order": range(1, len(bfs_order) + 1),
                "Entity": bfs_order,
                "Type": [get_node_type(node) for node in bfs_order],
                "Degree": [graph.degree(node) for node in bfs_order]
            })

            st.dataframe(
                bfs_df,
                width="stretch",
                height=350,
                hide_index=True
            )

            st.download_button(
                "Download BFS Results",
                data=bfs_df.to_csv(index=False).encode("utf-8"),
                file_name="bfs_traversal.csv",
                mime="text/csv",
                key="download_bfs"
            )

        with col2:
            st.subheader("DFS Results")
            st.metric("Vertices Visited", len(dfs_order))

            dfs_df = pd.DataFrame({
                "Visit Order": range(1, len(dfs_order) + 1),
                "Entity": dfs_order,
                "Type": [get_node_type(node) for node in dfs_order],
                "Degree": [graph.degree(node) for node in dfs_order]
            })

            st.dataframe(
                dfs_df,
                width="stretch",
                height=350,
                hide_index=True
            )

            st.download_button(
                "Download DFS Results",
                data=dfs_df.to_csv(index=False).encode("utf-8"),
                file_name="dfs_traversal.csv",
                mime="text/csv",
                key="download_dfs"
            )

        st.success(
            "BFS and DFS completed. Both results start from "
            f"{start_node}."
        )

        st.caption(
            f"Traversal is limited to {traversal_limit} vertices per "
            "algorithm for responsive performance. Results may not "
            "include every vertex in the connected component."
        )


# ==================================================
# 14. GRAPH THEORY INSIGHTS
# ==================================================

st.divider()
st.header("8. Graph Theory Insights")

st.markdown(
    """
    **Vertex:** A Buyer, Seller or Product represented as a node.

    **Edge:** A relationship between two nodes.

    **Degree:** The number of neighboring vertices connected to a vertex.

    **Connected Component:** A group of vertices connected by paths.

    **BFS:** Breadth-First Search explores vertices level by level.

    **DFS:** Depth-First Search explores a path before backtracking.
    """
)

degree_sum = sum(dict(graph.degree()).values())

st.subheader("Handshaking Theorem")
st.latex(r"\sum_{v \in V}\deg(v)=2|E|")

st.write(f"Sum of degrees: **{degree_sum:,}**")
st.write(f"Twice the number of edges: **{2 * total_edges:,}**")

if degree_sum == 2 * total_edges:
    st.success("Handshaking Theorem verified successfully.")
else:
    st.warning("Please check the graph construction.")


# ==================================================
# 15. FOOTER
# ==================================================

st.divider()

st.caption(
    "TradeGraph - Market Network Analyzer | "
    "Python | NetworkX | Streamlit | Graph Theory"
)

# ==================================================
# 16. ADJACENCY MATRIX
# ==================================================

st.divider()
st.header("9. Adjacency Matrix")

st.write(
    "An adjacency matrix represents graph connections using 0 and 1. "
    "A value of 1 means two vertices are connected; 0 means they are not."
)

st.latex(r"A[i,j] = \begin{cases}1 & \text{if an edge exists}\\0 & \text{otherwise}\end{cases}")

matrix_entity_type = st.selectbox(
    "Select starting entity type",
    ["Buyer", "Seller", "Product"],
    key="matrix_entity_type"
)

matrix_entity_id = st.text_input(
    "Enter entity ID",
    placeholder="Paste ID without Buyer_, Seller_ or Product_",
    key="matrix_entity_id"
).strip()

matrix_limit = st.slider(
    "Maximum vertices in matrix",
    min_value=5,
    max_value=20,
    value=10,
    key="matrix_limit"
)

if st.button("Generate Adjacency Matrix"):
    start_node = f"{matrix_entity_type}_{matrix_entity_id}"

    if not matrix_entity_id:
        st.warning("Please enter an entity ID.")

    elif start_node not in graph:
        st.error(
            f"{start_node} not found. Please check the entity ID."
        )

    else:
        # Start with the selected entity and its direct neighbors
        neighbors = sorted(graph.neighbors(start_node))

        selected_nodes = [start_node]
        selected_nodes.extend(
            neighbors[:matrix_limit - 1]
        )

        # Build adjacency matrix for the selected vertices
        adjacency_matrix = nx.to_pandas_adjacency(
            graph,
            nodelist=selected_nodes,
            dtype=int
        )

        st.success("Adjacency Matrix generated successfully!")

        st.write(f"**Number of vertices:** {len(selected_nodes)}")

        st.dataframe(
            adjacency_matrix,
            width="stretch"
        )

        st.download_button(
            label="Download Adjacency Matrix CSV",
            data=adjacency_matrix.to_csv().encode("utf-8"),
            file_name="adjacency_matrix.csv",
            mime="text/csv"
        )

        st.subheader("Matrix Interpretation")

        st.write(
            "Rows and columns represent the same vertices. "
            "A value of 1 indicates a direct connection between "
            "the corresponding vertices. A value of 0 indicates "
            "no direct connection. Diagonal values are 0 because "
            "the graph does not contain self-loops."
        )

        st.caption(
            "This is a limited adjacency matrix containing the "
            "selected entity and some of its direct neighbors, "
            "not the entire market network."
        )
else:
    st.info(
        "Enter an entity ID and click Generate Adjacency Matrix."
    )
