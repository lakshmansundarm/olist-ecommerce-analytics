# %%
import pandas as pd

path = "../data/raw/"

files = {
    "customers": "olist_customers_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "geo": "olist_geolocation_dataset.csv",
    "category": "product_category_name_translation.csv",
}

dfs = {name: pd.read_csv(path + f) for name, f in files.items()}

for name, df in dfs.items():
    print(f"{name:10} rows: {df.shape[0]:>9,}   columns: {df.shape[1]}")

# %%
df = dfs["orders"]
display(df.head())
df.info()
print(df.isnull().sum())


# %%
print("Orders:", dfs["orders"]["order_id"].nunique())
print("Customers (unique people):", dfs["customers"]["customer_unique_id"].nunique())
print("Products:", dfs["products"]["product_id"].nunique())
print("Sellers:", dfs["sellers"]["seller_id"].nunique())
print()
print(dfs["orders"]["order_status"].value_counts())

# %%
orders = dfs["orders"]
print("Earliest purchase:", orders["order_purchase_timestamp"].min())
print("Latest purchase:  ", orders["order_purchase_timestamp"].max())
print()
print("Orders with no payment:", (~orders["order_id"].isin(dfs["payments"]["order_id"])).sum())
print("Orders with no review: ", (~orders["order_id"].isin(dfs["reviews"]["order_id"])).sum())

# %%
import sqlite3

conn = sqlite3.connect("../data/olist.db")
for name, df in dfs.items():
    df.to_sql(name, conn, if_exists="replace", index=False)

# check it worked
print(pd.read_sql("SELECT COUNT(*) AS total_orders FROM orders", conn))
conn.close()

# %%
