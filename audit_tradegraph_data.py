
import pandas as pd
from pathlib import Path

DATASET_DIR = Path("dataset")

transactions_file = DATASET_DIR / "transactions.csv"
products_file = DATASET_DIR / "products_cleaned.csv"

# Check required files
for file in [transactions_file, products_file]:
    if not file.exists():
        raise FileNotFoundError(f"File not found: {file}")

# Load data
transactions = pd.read_csv(transactions_file)
products = pd.read_csv(products_file)

print("=" * 55)
print("TRADEGRAPH - DATA QUALITY AUDIT")
print("=" * 55)

# 1. Basic dataset information
print("\n1. DATASET SIZE")
print("Transaction records:", len(transactions))
print("Product records:", len(products))

# 2. Missing values
print("\n2. MISSING VALUES")
print("\nTransactions:")
print(transactions.isnull().sum().to_string())

print("\nProducts (cleaned):")
print(products.isnull().sum().to_string())

# 3. Unique entities
print("\n3. UNIQUE ENTITIES")
for column in ["Transaction_ID", "Buyer_ID", "Seller_ID", "Product_ID"]:
    if column in transactions.columns:
        print(f"Unique {column}: {transactions[column].nunique()}")

print("Unique product IDs in product file:", products["product_id"].nunique())

# 4. Duplicate checks
print("\n4. DUPLICATE CHECK")
print("Exact duplicate transaction rows:", transactions.duplicated().sum())
print(
    "Duplicate product IDs in product file:",
    products["product_id"].duplicated().sum()
)

# 5. Product ID matching
transaction_product_ids = set(
    transactions["Product_ID"].dropna().astype(str)
)
catalog_product_ids = set(
    products["product_id"].dropna().astype(str)
)

matched_ids = transaction_product_ids & catalog_product_ids
unmatched_ids = transaction_product_ids - catalog_product_ids

print("\n5. PRODUCT ID MATCHING")
print("Unique transaction product IDs:", len(transaction_product_ids))
print("Product IDs matched:", len(matched_ids))
print("Product IDs not found in product file:", len(unmatched_ids))

# 6. Join category without deleting transaction records
product_categories = products[
    ["product_id", "product_category_name"]
].drop_duplicates(subset="product_id")

merged = transactions.merge(
    product_categories,
    left_on="Product_ID",
    right_on="product_id",
    how="left",
    indicator=True
)

print("\n6. CATEGORY JOIN CHECK")
print("Rows before join:", len(transactions))
print("Rows after join:", len(merged))
print("Matched transaction rows:", (merged["_merge"] == "both").sum())
print("Unmatched transaction rows:", (merged["_merge"] == "left_only").sum())
print(
    "Rows with Unknown Category:",
    merged["product_category_name"].isna().sum()
)

# 7. Category summary
merged["product_category_name"] = (
    merged["product_category_name"].fillna("Unknown Category")
)

print("\n7. TOP 10 CATEGORIES BY ORDER-ITEM ENTRIES")
print(
    merged["product_category_name"]
    .value_counts()
    .head(10)
    .to_string()
)

print("\n" + "=" * 55)
print("AUDIT COMPLETE - NO ORIGINAL FILES WERE MODIFIED")
print("=" * 55)
