# TradeGraph – Market Network Analyzer

## 1. Project Objective
To analyze relationships between sellers, buyers, and products using Graph Theory.

## 2. Technology Stack
- Python
- OOP
- Pandas
- NetworkX
- Matplotlib
- Streamlit

## 3. Dataset
Source: Olist Brazilian E-Commerce Public Dataset.

## 4. Development Progress
## 4. Development Progress

- [x] VS Code project setup
- [x] Python virtual environment created
- [x] Python libraries installed
- [x] Dataset CSV files downloaded
- [x] Dataset loading tested
- [x] Create merged transactions.csv
- [x] Implement OOP classes
- [x] Create market network graph
- [x] Calculate vertex degree and sample adjacency matrix
- [x] Implement product demand analysis
- [x] Visualize sample market network
- [x] Implement graph connectivity analysis
- [x] Develop Flask backend API
- [x] Test API home endpoint
- [x] Test graph statistics endpoint
- [x] Test product demand endpoint
- [ ] Build React frontend dashboard
- [ ] Integrate React frontend with Flask API
- [ ] Test complete application

## 5. Learning Notes
### Step 2: Dataset Merging

**File:** `app.py`

**Purpose:** Combine Olist order items with order details to create a unified transaction dataset for TradeGraph.

**Libraries used:**
- Pandas: To load, filter, merge and save CSV data.
- pathlib: To specify the dataset folder path.

**Working:**
1. Load orders and order-items CSV files.
2. Filter orders to include only delivered orders.
3. Merge order items with customer IDs and purchase dates using `order_id`.
4. Rename columns to meaningful project names.
5. Save the processed data as `dataset/transactions.csv`.

**Output:** A combined transaction dataset containing transaction ID, seller ID, product ID, buyer ID, quantity-entry count and transaction date.

**Important note:** `Quantity = 1` represents one order-item row, not the actual purchased quantity. The original Olist order-item dataset does not provide a quantity column.

**Discrete Mathematics connection:** The merged data provides the relationships needed to construct a graph with buyer, seller and product vertices.

**Status:** Mark complete only after `transactions.csv` is successfully generated.

### Step 2: Transaction Dataset Creation

- Used Pandas to load and merge CSV files.
- Filtered orders to include delivered orders only.
- Combined order items with buyer and transaction-date information.
- Generated dataset/transactions.csv.
- Total records generated: 110197.
- Total columns: 6.
- Quantity = 1 represents one order-item row, not actual purchased quantity.

### Discrete Mathematics Connection

Each transaction connects a buyer, a seller, and a product.
These relationships will be represented using vertices and edges in a graph.
Vertex degree will help identify highly connected entities.

### Step 3: MarketGraph Class

- Created market_graph.py.
- Implemented the MarketGraph class using Python OOP.
- Used Pandas to read transactions.csv.
- Used NetworkX to represent buyers, sellers and products as vertices.
- Added edges to represent buyer-seller, buyer-product and seller-product relationships.
- Calculated total vertices, total edges and vertex degrees.

**Graph type:** Simple undirected graph.

**Important:** Degree counts unique neighbours, not the number of transactions.

### Step 3: Market Graph Creation

- Created market_graph.py.
- Implemented the MarketGraph class using Python OOP.
- Used NetworkX to create a simple undirected graph.
- Represented buyers, sellers and products as vertices.
- Added edges for buyer-seller, buyer-product and seller-product relationships.
- Total vertices: 131664.
- Total edges: 231674.
- Displayed the top 5 entities by vertex degree.

### Graph Theory Concepts

- Vertex: A buyer, seller or product.
- Edge: A relationship between two vertices.
- Degree: Number of unique neighbours of a vertex.
- A simple graph does not count duplicate edges separately.

### Important Observation

The vertex degree indicates the number of unique neighbouring entities.
It does not directly indicate total sales or transaction quantity.

### Step 4: Adjacency Matrix

- Generated an adjacency matrix for a sample of 5 vertices.
- Used NetworkX to convert the sample graph into a matrix.
- 1 indicates an edge between two vertices.
- 0 indicates no edge between two vertices.

Note: The complete graph is too large for a dense adjacency matrix, so a small sample is used to demonstrate the concept.

### Step 5: Product Demand Analysis

- Used Pandas value_counts() to count order-item entries for each product.
- Displayed the top 10 products by order-item entry count.
- This gives an estimate of product popularity in the delivered-order dataset.

Note: The count represents order-item rows, not actual quantity or revenue.

### Step 6: Graph Visualization

- Created visualize_graph.py.
- Used NetworkX to select a connected subgraph.
- Used Matplotlib to display graph vertices and edges.
- Blue nodes represent Buyers.
- Orange nodes represent Sellers.
- Green nodes represent Products.
- Gray lines represent relationships between entities.
- Successfully displayed the connected market network.

### Step 7: Graph Connectivity Analysis

- Used NetworkX connected_components() to identify connected groups.
- Used is_connected() to check complete graph connectivity.
- Number of connected components: 1809.
- Largest connected component size: 102534 vertices.
- Complete graph connected: False.

### Graph Theory Concepts

- A connected component is a maximal connected group of vertices.
- A connected graph has a path between every pair of vertices.
- The complete market graph is disconnected because it contains multiple connected components.

### Step 8: Flask Backend API

- Created api.py using Flask.
- Enabled cross-origin requests using Flask-CORS.
- Created the home endpoint to verify API status.
- Created /api/statistics to return graph statistics.
- Created /api/product-demand to return the top 10 products by order-item entries.
- Tested all three endpoints successfully in the browser.

**Result:** The Flask API returns valid JSON responses for the tested endpoints.