
import pandas as pd
from pathlib import Path

DATASET_DIR = Path("dataset")

products = pd.read_csv(
    DATASET_DIR / "olist_products_dataset.csv"
)

# Check product category null values
print("Total products:", len(products))
print(
    "Missing categories:",
    products["product_category_name"].isna().sum()
)

# Fill missing categories without deleting products
products["product_category_name"] = (
    products["product_category_name"]
    .fillna("Unknown Category")
)

# Save a separate cleaned file
output_file = DATASET_DIR / "products_cleaned.csv"
products.to_csv(output_file, index=False)

print("\nCleaned product file saved:", output_file)
print(
    "Missing categories after cleaning:",
    products["product_category_name"].isna().sum()
)
print("\nSample product data:")
print(
    products[
        ["product_id", "product_category_name"]
    ].head(10).to_string(index=False)
)
