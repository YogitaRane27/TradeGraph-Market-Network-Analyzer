import pandas as pd
import networkx as nx
from pathlib import Path
from flask import Flask, jsonify, request
from flask_cors import CORS
from collections import deque

from market_graph import MarketGraph


# ---------------------------------
# 1. Flask Configuration
# ---------------------------------

app = Flask(__name__)
CORS(app)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "dataset"

TRANSACTIONS_FILE = DATA_DIR / "transactions.csv"
ORDERS_FILE = DATA_DIR / "olist_orders_dataset.csv"
ITEMS_FILE = DATA_DIR / "olist_order_items_dataset.csv"
PRODUCTS_FILE = DATA_DIR / "olist_products_dataset.csv"

CLEANED_PRODUCTS_FILE = DATA_DIR / "products_cleaned_english.csv"


# ---------------------------------
# 2. Create Transaction Dataset
# ---------------------------------

def create_transaction_dataset():

    orders = pd.read_csv(ORDERS_FILE)
    items = pd.read_csv(ITEMS_FILE)

    orders = orders[
        orders["order_status"] == "delivered"
    ].copy()

    transactions = items.merge(
        orders[
            [
                "order_id",
                "customer_id",
                "order_purchase_timestamp"
            ]
        ],
        on="order_id",
        how="inner",
        validate="many_to_one"
    )

    transactions = transactions.rename(columns={
        "order_id": "Transaction_ID",
        "order_item_id": "Order_Item_ID",
        "seller_id": "Seller_ID",
        "product_id": "Product_ID",
        "customer_id": "Buyer_ID",
        "order_purchase_timestamp": "Transaction_Date"
    })

    transactions["Quantity"] = 1

    transactions = transactions[
        [
            "Transaction_ID",
            "Order_Item_ID",
            "Seller_ID",
            "Product_ID",
            "Buyer_ID",
            "Quantity",
            "Transaction_Date"
        ]
    ]

    transactions.to_csv(
        TRANSACTIONS_FILE,
        index=False
    )

    print("TradeGraph transaction dataset created successfully!")
    print("Total records:", len(transactions))


# ---------------------------------
# 3. Initialize Market Graph
# ---------------------------------

if not TRANSACTIONS_FILE.exists():
    create_transaction_dataset()

market = MarketGraph(TRANSACTIONS_FILE)
market.build_graph()

G = market.graph
transactions = market.data


# ---------------------------------
# 4. Short ID Mapping
# ---------------------------------

buyer_reverse = {
    short_id: original_id
    for original_id, short_id in market.buyer_ids.items()
}

seller_reverse = {
    short_id: original_id
    for original_id, short_id in market.seller_ids.items()
}

product_reverse = {
    short_id: original_id
    for original_id, short_id in market.product_ids.items()
}


def get_display_id(node):

    return G.nodes[node].get("display_id", node)


def get_original_entity_id(node_type, entity_id):

    node_type = node_type.strip().capitalize()
    entity_id = str(entity_id).strip()

    reverse_maps = {
        "Buyer": buyer_reverse,
        "Seller": seller_reverse,
        "Product": product_reverse
    }

    if node_type not in reverse_maps:
        return None

    return reverse_maps[node_type].get(
        entity_id,
        entity_id
    )


# ---------------------------------
# 5. Load English Product Category Data
# ---------------------------------

def load_category_data():

    if not CLEANED_PRODUCTS_FILE.exists():
        print("Warning: English product dataset not found.")
        return pd.DataFrame()

    products = pd.read_csv(CLEANED_PRODUCTS_FILE)

    required_columns = [
        "product_id",
        "product_category_name_english"
    ]

    if not all(
        column in products.columns
        for column in required_columns
    ):
        print("Warning: Required English category columns not found.")
        return pd.DataFrame()

    products = products[required_columns].copy()

    products = products.rename(columns={
        "product_id": "Product_ID",
        "product_category_name_english": "Category"
    })

    return products


category_data = load_category_data()


# ---------------------------------
# 6. Helper Functions
# ---------------------------------

def format_node(node):

    return {
        "node_id": node,
        "display_id": get_display_id(node),
        "node_type": G.nodes[node].get(
            "node_type", "Unknown"
        ),
        "degree": int(G.degree(node))
    }


def get_node_id(node_type, entity_id):

    node_type = node_type.strip().capitalize()

    if node_type not in ["Buyer", "Seller", "Product"]:
        return None

    original_id = get_original_entity_id(
        node_type,
        entity_id
    )

    return f"{node_type}_{original_id}"


# ---------------------------------
# 7. Home API
# ---------------------------------

@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "message": "Welcome to TradeGraph Market Network Analyzer",
        "status": "Backend is running",
        "available_apis": [
            "/api/statistics",
            "/api/product-demand",
            "/api/category-demand",
            "/api/product-search",
            "/api/entity-search",
            "/api/entity-list",
            "/api/search-node",
            "/api/traversal"
        ]
    })


# ---------------------------------
# 8. Graph Statistics API
# ---------------------------------

@app.route("/api/statistics", methods=["GET"])
def statistics():

    total_vertices = G.number_of_nodes()
    total_edges = G.number_of_edges()

    components = list(
        nx.connected_components(G)
    )

    connected_components = len(components)

    largest_component = (
        max(components, key=len)
        if components else set()
    )

    return jsonify({
        "total_vertices": total_vertices,
        "total_edges": total_edges,
        "connected_components": connected_components,
        "largest_component_vertices": len(largest_component),
        "is_connected": nx.is_connected(G) if total_vertices else False
    })


# ---------------------------------
# 9. Product Demand API
# ---------------------------------

@app.route("/api/product-demand", methods=["GET"])
def product_demand():

    demand = (
        transactions["Product_ID"]
        .value_counts()
        .head(10)
    )

    result = []

    for product_id, count in demand.items():

        short_id = market.product_ids.get(
            product_id,
            "Unknown"
        )

        result.append({
            "product_id": short_id,
            "order_item_entries": int(count)
        })

    return jsonify(result)


# ---------------------------------
# 10. Category Demand API
# ---------------------------------

@app.route("/api/category-demand", methods=["GET"])
def category_demand():

    if category_data.empty:
        return jsonify([])

    merged_data = transactions.merge(
        category_data,
        on="Product_ID",
        how="left"
    )

    merged_data["Category"] = (
        merged_data["Category"]
        .fillna("Unknown")
    )

    demand = (
        merged_data["Category"]
        .value_counts()
        .head(10)
    )

    result = []

    for category, count in demand.items():

        result.append({
            "category": str(category),
            "order_item_entries": int(count)
        })

    return jsonify(result)


# ---------------------------------
# 11. Product Search API
# ---------------------------------

@app.route("/api/product-search", methods=["GET"])
def product_search():

    query = request.args.get("q", "").strip().lower()

    if category_data.empty:
        return jsonify([])

    category_lookup = (
        category_data
        .drop_duplicates(subset=["Product_ID"])
        .set_index("Product_ID")["Category"]
        .to_dict()
    )

    demand_lookup = (
        transactions["Product_ID"]
        .value_counts()
        .to_dict()
    )

    results = []

    for original_id, short_id in market.product_ids.items():

        category = category_lookup.get(
            original_id,
            "Uncategorized / Unknown"
        )

        if query and (
            query not in str(short_id).lower()
            and query not in str(category).lower()
        ):
            continue

        results.append({
            "product_id": short_id,
            "category": str(category),
            "order_item_entries": int(
                demand_lookup.get(original_id, 0)
            )
        })

    results.sort(
        key=lambda item: item["order_item_entries"],
        reverse=True
    )

    return jsonify(results[:25])


# ---------------------------------
# 12. Buyer / Seller Search API
# ---------------------------------

@app.route("/api/entity-search", methods=["GET"])
def entity_search():

    node_type = request.args.get(
        "type", ""
    ).strip().capitalize()

    query = request.args.get(
        "q", ""
    ).strip().lower()

    if node_type not in ["Buyer", "Seller"]:
        return jsonify({
            "error": "Invalid entity type."
        }), 400

    if not query:
        return jsonify([])

    id_maps = {
        "Buyer": market.buyer_ids,
        "Seller": market.seller_ids
    }

    entity_map = id_maps[node_type]
    results = []

    for original_id, short_id in entity_map.items():

        if query not in str(short_id).lower():
            continue

        node_id = f"{node_type}_{original_id}"

        if node_id not in G:
            continue

        results.append({
            "entity_id": str(short_id),
            "node_type": node_type,
            "degree": int(G.degree(node_id))
        })

    results.sort(
        key=lambda item: item["degree"],
        reverse=True
    )

    return jsonify(results[:25])


# ---------------------------------
# 13. Complete Buyer / Seller / Product List API
# ---------------------------------

@app.route("/api/entity-list", methods=["GET"])
def entity_list():

    entity_type = request.args.get(
        "type", ""
    ).strip().capitalize()

    if entity_type not in ["Buyer", "Seller", "Product"]:
        return jsonify({
            "error": "Invalid entity type"
        }), 400

    id_maps = {
        "Buyer": market.buyer_ids,
        "Seller": market.seller_ids,
        "Product": market.product_ids
    }

    results = []

    for original_id, short_id in id_maps[entity_type].items():

        node_id = f"{entity_type}_{original_id}"

        if node_id in G:

            results.append({
                "entity_id": str(short_id),
                "degree": int(G.degree(node_id))
            })

    results.sort(
        key=lambda x: x["entity_id"]
    )

    return jsonify(results)


# ---------------------------------
# 14. Search Buyer / Seller / Product
# ---------------------------------

@app.route("/api/search-node", methods=["GET"])
def search_node():

    node_type = request.args.get("type", "")
    entity_id = request.args.get("id", "")

    if not node_type or not entity_id:

        return jsonify({
            "error": "Please provide node type and ID."
        }), 400

    node_id = get_node_id(
        node_type,
        entity_id
    )

    if node_id is None:

        return jsonify({
            "error": "Invalid node type."
        }), 400

    if node_id not in G:

        return jsonify({
            "error": "Node not found."
        }), 404

    neighbors = []

    for neighbor in G.neighbors(node_id):

        edge_data = G.get_edge_data(
            node_id,
            neighbor
        )

        neighbors.append({
            "node_id": neighbor,
            "display_id": get_display_id(neighbor),
            "node_type": G.nodes[neighbor].get(
                "node_type", "Unknown"
            ),
            "degree": int(G.degree(neighbor)),
            "relation": edge_data.get(
                "relation", "connected"
            )
        })

    response_data = {
        "node_id": node_id,
        "display_id": get_display_id(node_id),
        "node_type": G.nodes[node_id].get("node_type"),
        "degree": int(G.degree(node_id)),
        "total_neighbors": len(neighbors),
        "neighbors": neighbors
    }

    # Product-specific details
    if node_type.strip().capitalize() == "Product":

        original_product_id = get_original_entity_id(
            "Product",
            entity_id
        )

        category_lookup = (
            category_data
            .drop_duplicates(subset=["Product_ID"])
            .set_index("Product_ID")["Category"]
            .to_dict()
            if not category_data.empty else {}
        )

        product_transactions = transactions[
            transactions["Product_ID"] == original_product_id
        ]

        response_data.update({
            "category": str(
                category_lookup.get(
                    original_product_id,
                    "Uncategorized / Unknown"
                )
            ),
            "product_demand": int(len(product_transactions)),
            "connected_buyers": int(
                product_transactions["Buyer_ID"].nunique()
            ),
            "connected_sellers": int(
                product_transactions["Seller_ID"].nunique()
            )
        })

    return jsonify(response_data)


# ---------------------------------
# 15. BFS / DFS Traversal API
# ---------------------------------

@app.route("/api/traversal", methods=["GET"])
def traversal():

    requested_node = request.args.get("node", "")

    algorithm = request.args.get(
        "algorithm", "BFS"
    ).upper()

    try:
        max_nodes = int(
            request.args.get("max_nodes", 30)
        )

        max_depth = int(
            request.args.get("max_depth", 3)
        )

    except ValueError:

        return jsonify({
            "error": "max_nodes and max_depth must be integers."
        }), 400

    if algorithm not in ["BFS", "DFS"]:

        return jsonify({
            "error": "Algorithm must be BFS or DFS."
        }), 400

    if max_nodes < 1 or max_depth < 0:

        return jsonify({
            "error": "Invalid traversal limits."
        }), 400

    # Accept both short ID and internal graph ID
    node_id = requested_node

    if node_id not in G:

        if "_" in requested_node:
            node_type, entity_id = requested_node.split("_", 1)
            node_id = get_node_id(node_type, entity_id)

    if node_id not in G:

        return jsonify({
            "error": "Starting node not found."
        }), 404

    visited = []
    visited_set = set()

    # BFS Traversal
    if algorithm == "BFS":

        queue = deque([(node_id, 0)])
        visited_set.add(node_id)

        while queue and len(visited) < max_nodes:

            current, depth = queue.popleft()
            visited.append(current)

            if depth >= max_depth:
                continue

            for neighbor in G.neighbors(current):

                if neighbor not in visited_set:

                    visited_set.add(neighbor)

                    queue.append((
                        neighbor,
                        depth + 1
                    ))

                    if len(visited_set) >= max_nodes:
                        break

    # DFS Traversal
    else:

        stack = [(node_id, 0)]
        visited_set.add(node_id)

        while stack and len(visited) < max_nodes:

            current, depth = stack.pop()
            visited.append(current)

            if depth >= max_depth:
                continue

            neighbors = list(
                G.neighbors(current)
            )

            for neighbor in reversed(neighbors):

                if neighbor not in visited_set:

                    visited_set.add(neighbor)

                    stack.append((
                        neighbor,
                        depth + 1
                    ))

                    if len(visited_set) >= max_nodes:
                        break

    # Convert visited nodes into frontend format
    result_nodes = [
        format_node(node)
        for node in visited
    ]

    # Get actual connections between visited nodes
    subgraph = G.subgraph(visited)

    result_edges = []

    for source, target, edge_data in subgraph.edges(data=True):

        result_edges.append({
            "source": source,
            "target": target,
            "source_display_id": get_display_id(source),
            "target_display_id": get_display_id(target),
            "relation": edge_data.get(
                "relation", "connected"
            )
        })

    return jsonify({
        "algorithm": algorithm,
        "start_node": node_id,
        "start_display_id": get_display_id(node_id),
        "total_visited": len(result_nodes),
        "nodes": result_nodes,
        "traversal_order": result_nodes,
        "edges": result_edges
    })


# ---------------------------------
# 16. Run Flask Server
# ---------------------------------

if __name__ == "__main__":

    print("\n----------------------------------")
    print("TradeGraph Flask Backend Started")
    print("----------------------------------")

    print("Total Vertices:", G.number_of_nodes())
    print("Total Edges:", G.number_of_edges())

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )