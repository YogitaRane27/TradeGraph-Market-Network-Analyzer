
import pandas as pd
from pathlib import Path

DATASET = Path("dataset")

# Load original source files and existing transaction file
items = pd.read_csv(DATASET / "olist_order_items_dataset.csv")
orders = pd.read_csv(DATASET / "olist_orders_dataset.csv")
transactions = pd.read_csv(DATASET / "transactions.csv")

print("=" * 60)
print("TRADEGRAPH - DUPLICATE VERIFICATION")
print("=" * 60)

# 1. Check original order-item identifiers
print("\n1. ORIGINAL ORDER ITEMS")
print("Total original order-item rows:", len(items))

# Corrected check: order_item_id repeats across different orders
print(
    "Unique order-item pairs:",
    items[["order_id", "order_item_id"]]
    .drop_duplicates()
    .shape[0]
)

print(
    "Duplicate (order_id, order_item_id) pairs:",
    items.duplicated(["order_id", "order_item_id"]).sum()
)

# 2. Find exact duplicate rows in current transactions
duplicate_mask = transactions.duplicated(keep=False)
duplicate_rows = transactions[duplicate_mask]

print("\n2. CURRENT TRANSACTION FILE")
print("Total transaction rows:", len(transactions))
print("Rows belonging to duplicate groups:", len(duplicate_rows))
print("Extra duplicate rows:", transactions.duplicated().sum())

# 3. Rebuild source records for delivered orders
delivered_orders = orders.loc[
    orders["order_status"] == "delivered",
    ["order_id", "customer_id", "order_purchase_timestamp"]
].copy()

source = items.merge(
    delivered_orders,
    on="order_id",
    how="inner",
    validate="many_to_one"
)

# Recreate the fields used in transactions.csv
source["Transaction_ID"] = source["order_id"]
source["Seller_ID"] = source["seller_id"]
source["Product_ID"] = source["product_id"]
source["Buyer_ID"] = source["customer_id"]
source["Quantity"] = 1
source["Transaction_Date"] = source["order_purchase_timestamp"]

columns = [
    "Transaction_ID",
    "Seller_ID",
    "Product_ID",
    "Buyer_ID",
    "Quantity",
    "Transaction_Date"
]

source_view = source[columns].copy()

# Normalize text representations for a fair comparison
for col in columns:
    source_view[col] = source_view[col].fillna("").astype(str)
    transactions[col] = transactions[col].fillna("").astype(str)

print("\n3. REBUILT SOURCE COMPARISON")
print("Delivered source order-item rows:", len(source_view))
print("Rows in existing transaction file:", len(transactions))

# Compare repeated signatures with original order-item identifiers
source["signature"] = source_view.apply(
    lambda row: tuple(row),
    axis=1
)

duplicate_signatures = set(
    source.loc[
        source["signature"].duplicated(keep=False),
        "signature"
    ]
)

print(
    "Source rows in repeated signatures:",
    source["signature"].isin(duplicate_signatures).sum()
)

repeated_source = source[
    source["signature"].isin(duplicate_signatures)
]

print(
    "Distinct order-item IDs among repeated signatures:",
    repeated_source["order_item_id"].nunique()
)

print("\n4. SAMPLE REPEATED SOURCE RECORDS")
if not repeated_source.empty:
    print(
        repeated_source[
            [
                "order_id",
                "order_item_id",
                "product_id",
                "seller_id",
                "price",
                "freight_value"
            ]
        ].head(20).to_string(index=False)
    )
else:
    print("No repeated source signatures found.")

print("\n" + "=" * 60)
print("VERIFICATION COMPLETE - NO FILES WERE MODIFIED")
print("=" * 60)
