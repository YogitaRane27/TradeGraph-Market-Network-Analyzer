
from flask import Flask, jsonify, request
from flask_cors import CORS
from market_graph import MarketGraph
from pathlib import Path
from collections import deque
import pandas as pd
import networkx as nx

app = Flask(__name__)
CORS(app)

DATA_DIR = Path("dataset")

# Build market graph
market = MarketGraph(DATA_DIR / "transactions.csv")
market.build_graph()

# Load product categories
products_path = DATA_DIR / "products_cleaned.csv"
products = pd.read_csv(products_path)

products = products[["product_id", "product_category_name"]].copy()
products["product_category_name"] = (
    products["product_category_name"].fillna("Unknown Category")
)


# HOME API
@app.route("/")
def home():
    return jsonify({
        "message": "TradeGraph API is running!",
        "status": "success"
    })


# GRAPH STATISTICS
@app.route("/api/statistics")
def statistics():
    graph = market.graph
    components = list(nx.connected_components(graph))

    component_sizes = [len(c) for c in components]

    return jsonify({
        "total_vertices": graph.number_of_nodes(),
        "total_edges": graph.number_of_edges(),
        "connected_components": len(component_sizes),
        "is_connected": nx.is_connected(graph),
        "largest_component_vertices": max(component_sizes, default=0)
    })


# TOP PRODUCT DEMAND
@app.route("/api/product-demand")
def product_demand():
    demand = market.data["Product_ID"].value_counts().head(10)

    result = [
        {
            "product_id": str(product_id),
            "order_item_entries": int(count)
        }
        for product_id, count in demand.items()
    ]

    return jsonify(result)


# CATEGORY DEMAND
@app.route("/api/category-demand")
def category_demand():
    product_counts = market.data["Product_ID"].value_counts()

    demand_data = product_counts.rename_axis(
        "product_id"
    ).reset_index(name="order_item_entries")

    merged = demand_data.merge(
        products,
        on="product_id",
        how="left",
        validate="many_to_one"
    )

    merged["product_category_name"] = (
        merged["product_category_name"].fillna("Unknown Category")
    )

    category_counts = (
        merged.groupby("product_category_name")["order_item_entries"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    result = [
        {
            "category": str(category),
            "order_item_entries": int(count)
        }
        for category, count in category_counts.items()
    ]

    return jsonify(result)


# SEARCH BUYER / SELLER / PRODUCT
@app.route("/api/search-node")
def search_node():
    entity_type = request.args.get("type", "").strip().capitalize()
    entity_id = request.args.get("id", "").strip()

    allowed_types = ["Buyer", "Seller", "Product"]

    if entity_type not in allowed_types or not entity_id:
        return jsonify({
            "error": "Provide valid type (Buyer, Seller, Product) and id."
        }), 400

    prefix = f"{entity_type}_"

    if entity_id.startswith(prefix):
        node_id = entity_id
    else:
        node_id = prefix + entity_id

    graph = market.graph

    if node_id not in graph:
        return jsonify({
            "found": False,
            "message": "Node not found."
        }), 404

    neighbors = list(graph.neighbors(node_id))

    return jsonify({
        "found": True,
        "node_id": node_id,
        "node_type": graph.nodes[node_id].get("node_type"),
        "degree": graph.degree(node_id),
        "total_neighbors": len(neighbors),
        "neighbors": [
            {
                "node_id": neighbor,
                "node_type": graph.nodes[neighbor].get("node_type"),
                "relation": graph.edges[node_id, neighbor].get("relation")
            }
            for neighbor in neighbors[:30]
        ]
    })


# BFS / DFS TRAVERSAL WITH EDGES
@app.route("/api/traversal")
def traversal():
    graph = market.graph

    start_node = request.args.get("node", "").strip()
    algorithm = request.args.get("algorithm", "BFS").upper()

    try:
        max_nodes = int(request.args.get("max_nodes", 50))
        max_depth = int(request.args.get("max_depth", 3))
    except ValueError:
        return jsonify({
            "error": "max_nodes and max_depth must be integers."
        }), 400

    if algorithm not in ["BFS", "DFS"]:
        return jsonify({
            "error": "Algorithm must be BFS or DFS."
        }), 400

    if max_nodes < 1 or max_nodes > 200:
        return jsonify({
            "error": "max_nodes must be between 1 and 200."
        }), 400

    if max_depth < 0 or max_depth > 10:
        return jsonify({
            "error": "max_depth must be between 0 and 10."
        }), 400

    if start_node not in graph:
        return jsonify({
            "error": "Starting node not found. Search for a node first."
        }), 404

    visited = []
    seen = {start_node}

    # BREADTH FIRST SEARCH
    if algorithm == "BFS":

        queue = deque([(start_node, 0)])

        while queue and len(visited) < max_nodes:
            node, depth = queue.popleft()
            visited.append(node)

            if depth < max_depth:
                for neighbor in graph.neighbors(node):

                    if neighbor not in seen and len(seen) < max_nodes:
                        seen.add(neighbor)
                        queue.append((neighbor, depth + 1))

    # DEPTH FIRST SEARCH
    else:

        visited.append(start_node)

        stack = [
            (start_node, 0, iter(graph.neighbors(start_node)))
        ]

        while stack and len(visited) < max_nodes:

            node, depth, neighbors = stack[-1]

            if depth >= max_depth:
                stack.pop()
                continue

            try:
                neighbor = next(neighbors)

            except StopIteration:
                stack.pop()
                continue

            if neighbor not in seen:
                seen.add(neighbor)
                visited.append(neighbor)

                stack.append((
                    neighbor,
                    depth + 1,
                    iter(graph.neighbors(neighbor))
                ))

    # TRAVERSAL NODE DETAILS
    result = [
        {
            "node_id": node,
            "node_type": graph.nodes[node].get("node_type"),
            "degree": graph.degree(node)
        }
        for node in visited
    ]

    # EDGES BETWEEN VISITED NODES
    visited_set = set(visited)
    visited_order = {
        node: index for index, node in enumerate(visited)
    }

    edges = []

    for source in visited:
        for target in graph.neighbors(source):

            if (
                target in visited_set
                and visited_order[source] < visited_order[target]
            ):
                edges.append({
                    "source": source,
                    "target": target,
                    "relation": graph.edges[source, target].get("relation")
                })

    return jsonify({
        "algorithm": algorithm,
        "start_node": start_node,
        "visited_count": len(visited),
        "max_nodes": max_nodes,
        "max_depth": max_depth,
        "traversal_order": result,
        "edge_count": len(edges),
        "edges": edges
    })


if __name__ == "__main__":
    app.run(debug=True)
