
import pandas as pd
import os

# Dataset folder location
data_folder = "data/raw"

# Dataset files
files = [
    "orders.csv",
    "customers.csv",
    "stores.csv",
    "riders.csv",
    "experiment_assignment.csv",
    "cost_rider_by_hour.csv"
]

print("================================")
print("       ZIPPTO DATA CHECK")
print("================================")

for file in files:

    path = os.path.join(data_folder, file)

    if os.path.exists(path):

        df = pd.read_csv(path)

        print("\nFile:", file)
        print("Number of rows:", len(df))
        print("Number of columns:", len(df.columns))
        print("Column names:", list(df.columns))

    else:
        print("\nFile not found:", file)

print("\n================================")
print("       DATA CHECK COMPLETED")
print("================================")

# Inspect the main orders dataset

orders = pd.read_csv("data/raw/orders.csv")

print("\n========== ORDERS DATASET ==========")

print("\nFirst 5 records:")
print(orders.head())

print("\nDataset information:")
print(orders.info())

print("\nMissing values:")
print(orders.isnull().sum())

print("\nDuplicate order IDs:")
print(orders["order_id"].duplicated().sum())

print("\n===================================")

# Further data quality investigation

print("\n========== DATA QUALITY INVESTIGATION ==========")

# 1. Check order status
print("\nOrder status counts:")
print(orders["status"].value_counts(dropna=False))

# 2. Check city spellings
print("\nCity names:")
print(orders["city"].value_counts(dropna=False))

# 3. Check timestamp examples
print("\nTimestamp examples:")
print(orders["created_at"].head(10))

# 4. Count UTC timestamps
utc_count = orders["created_at"].astype(str).str.endswith("Z").sum()

print("\nUTC timestamp rows:", utc_count)

# 5. Check duplicate order examples
print("\nDuplicate order examples:")
duplicates = orders[
    orders["order_id"].duplicated(keep=False)
]

print(duplicates[["order_id", "city", "created_at", "status"]].head(10))

print("\n========== INVESTIGATION COMPLETED ==========")

print("\n===== DUPLICATE ORDER INVESTIGATION =====")

duplicate_ids = (
    orders.loc[
        orders["order_id"].duplicated(keep=False),
        "order_id"
    ]
    .unique()
)

for order_id in duplicate_ids[:3]:

    print("\nOrder ID:", order_id)

    print(
        orders[orders["order_id"] == order_id].to_string(index=False)
    )

print("\n===== STATUS SUMMARY =====")
print(orders["status"].value_counts(dropna=False))

print("\n===== CITY SUMMARY =====")
print(orders["city"].value_counts(dropna=False))
