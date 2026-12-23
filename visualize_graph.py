
import networkx as nx
import matplotlib.pyplot as plt

from market_graph import MarketGraph


def visualize_market_graph():
    # Load existing market data and build the graph
    market = MarketGraph("dataset/transactions.csv")
    market.build_graph()

    graph = market.graph

    # Select connected vertices for a meaningful visualization
    selected_edge = next(iter(graph.edges()), None)

    if selected_edge is None:
        print("No edges found in the market graph.")
        return

    # Start with one edge and include its neighbouring vertices
    sample_nodes = set(selected_edge)

    for node in list(sample_nodes):
        sample_nodes.update(graph.neighbors(node))

    sample_graph = graph.subgraph(sample_nodes).copy()

    # Separate nodes by type
    buyers = [
        node for node, data in sample_graph.nodes(data=True)
        if data.get("node_type") == "Buyer"
    ]

    sellers = [
        node for node, data in sample_graph.nodes(data=True)
        if data.get("node_type") == "Seller"
    ]

    products = [
        node for node, data in sample_graph.nodes(data=True)
        if data.get("node_type") == "Product"
    ]

    # Calculate node positions
    pos = nx.spring_layout(sample_graph, seed=42)

    # Create the visualization
    plt.figure(figsize=(12, 8))

    # Draw edges first so nodes appear clearly on top
    nx.draw_networkx_edges(
        sample_graph,
        pos,
        edge_color="gray",
        width=1.5,
        alpha=0.8
    )

    nx.draw_networkx_nodes(
        sample_graph,
        pos,
        nodelist=buyers,
        node_color="skyblue",
        node_size=700,
        label="Buyers"
    )

    nx.draw_networkx_nodes(
        sample_graph,
        pos,
        nodelist=sellers,
        node_color="orange",
        node_size=700,
        label="Sellers"
    )

    nx.draw_networkx_nodes(
        sample_graph,
        pos,
        nodelist=products,
        node_color="lightgreen",
        node_size=700,
        label="Products"
    )

    plt.title("TradeGraph - Connected Market Network")
    plt.legend()
    plt.axis("off")
    plt.tight_layout()
    plt.show()

    print("Graph visualization completed.")
    print("Sample vertices:", sample_graph.number_of_nodes())
    print("Sample edges:", sample_graph.number_of_edges())


if __name__ == "__main__":
    visualize_market_graph()
