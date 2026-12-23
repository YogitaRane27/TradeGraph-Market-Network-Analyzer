
import pandas as pd
import networkx as nx
from pathlib import Path


class MarketGraph:
    def __init__(self, file_path):
        self.file_path = Path(file_path)
        self.data = pd.read_csv(self.file_path)
        self.graph = nx.Graph()

        # Create short ID mappings
        self.buyer_ids = {
            original_id: f"BUY-{i:03d}"
            for i, original_id in enumerate(
                self.data["Buyer_ID"].dropna().unique(), 1
            )
        }

        self.seller_ids = {
            original_id: f"SELL-{i:03d}"
            for i, original_id in enumerate(
                self.data["Seller_ID"].dropna().unique(), 1
            )
        }

        self.product_ids = {
            original_id: f"PROD-{i:03d}"
            for i, original_id in enumerate(
                self.data["Product_ID"].dropna().unique(), 1
            )
        }

    def build_graph(self):
        for row in self.data.itertuples(index=False):

            buyer = f"Buyer_{row.Buyer_ID}"
            seller = f"Seller_{row.Seller_ID}"
            product = f"Product_{row.Product_ID}"

            self.graph.add_node(
                buyer,
                node_type="Buyer",
                display_id=self.buyer_ids[row.Buyer_ID]
            )

            self.graph.add_node(
                seller,
                node_type="Seller",
                display_id=self.seller_ids[row.Seller_ID]
            )

            self.graph.add_node(
                product,
                node_type="Product",
                display_id=self.product_ids[row.Product_ID]
            )

            self.graph.add_edge(buyer, seller, relation="buys_from")
            self.graph.add_edge(buyer, product, relation="buys")
            self.graph.add_edge(seller, product, relation="sells")

    def get_display_id(self, node):
        return self.graph.nodes[node].get("display_id", node)

    def show_summary(self):
        print("\n--- TradeGraph Network Summary ---")
        print("Total vertices:", self.graph.number_of_nodes())
        print("Total edges:", self.graph.number_of_edges())

    def show_top_connections(self, top_n=5):
        degrees = sorted(
            self.graph.degree(),
            key=lambda item: item[1],
            reverse=True
        )

        print(f"\n--- Top {top_n} Connected Entities ---")

        for node, degree in degrees[:top_n]:
            print(self.get_display_id(node), "| Degree:", degree)

    def show_adjacency_matrix(self, size=5):
        nodes = list(self.graph.nodes())[:size]
        sample_graph = self.graph.subgraph(nodes)

        matrix = nx.to_pandas_adjacency(
            sample_graph,
            nodelist=nodes,
            dtype=int
        )

        short_names = [self.get_display_id(node) for node in nodes]
        matrix.index = short_names
        matrix.columns = short_names

        print("\n--- Sample Adjacency Matrix ---")
        print(matrix)

    def show_product_demand(self, top_n=10):
        demand = (
            self.data["Product_ID"]
            .value_counts()
            .head(top_n)
        )

        print(f"\n--- Top {top_n} Products by Order-Item Entries ---")

        for product_id, count in demand.items():
            short_id = self.product_ids[product_id]
            print(f"Product: {short_id} | Entries: {count}")

    def show_connectivity(self):
        print("\n--- Graph Connectivity Analysis ---")

        components = list(nx.connected_components(self.graph))

        print("Number of connected components:", len(components))
        print(
            "Is the complete graph connected:",
            nx.is_connected(self.graph)
        )

        largest_component = max(components, key=len)

        print(
            "Vertices in largest connected component:",
            len(largest_component)
        )


if __name__ == "__main__":
    market = MarketGraph("dataset/transactions.csv")
    market.build_graph()
    market.show_summary()
    market.show_top_connections()
    market.show_adjacency_matrix()
    market.show_product_demand()
    market.show_connectivity()
