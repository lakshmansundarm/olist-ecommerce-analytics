# %%
import pandas as pd

raw = "../data/raw/"
orders = pd.read_csv(raw + "olist_orders_dataset.csv")
reviews = pd.read_csv(raw + "olist_order_reviews_dataset.csv")
geo = pd.read_csv(raw + "olist_geolocation_dataset.csv")

# %%
date_cols = ["order_purchase_timestamp", "order_approved_at",
             "order_delivered_carrier_date", "order_delivered_customer_date",
             "order_estimated_delivery_date"]
for c in date_cols:
    orders[c] = pd.to_datetime(orders[c])

print(orders.dtypes)

# %%
valid = (orders["order_status"] == "delivered") & orders["order_delivered_customer_date"].notna()

orders["is_valid_delivery"] = valid
orders["delivery_days"] = ((orders["order_delivered_customer_date"]
                            - orders["order_purchase_timestamp"]).dt.total_seconds() / 86400).where(valid)
orders["promised_days"] = (orders["order_estimated_delivery_date"]
                           - orders["order_purchase_timestamp"]).dt.total_seconds() / 86400
orders["is_late"] = (orders["order_delivered_customer_date"]
                     > orders["order_estimated_delivery_date"]) & valid

print(orders["is_valid_delivery"].sum())
print(orders[valid][["delivery_days", "promised_days"]].mean())
print(orders["is_late"].mean() * 100)

# %%
print("Before:", reviews.shape[0], "rows,", reviews["order_id"].nunique(), "unique orders")

reviews["review_answer_timestamp"] = pd.to_datetime(reviews["review_answer_timestamp"])
reviews_clean = (reviews.sort_values("review_answer_timestamp")
                        .drop_duplicates("order_id", keep="last"))

print("After: ", reviews_clean.shape[0], "rows")

# %%
geo_clean = (geo.groupby("geolocation_zip_code_prefix")
                .agg(lat=("geolocation_lat", "mean"),
                     lng=("geolocation_lng", "mean"),
                     city=("geolocation_city", "first"),
                     state=("geolocation_state", "first"))
                .reset_index())
print(geo.shape[0], "->", geo_clean.shape[0])

# %%
import os
os.makedirs("../data/clean", exist_ok=True)

orders.to_csv("../data/clean/orders_clean.csv", index=False)
reviews_clean.to_csv("../data/clean/reviews_clean.csv", index=False)
geo_clean.to_csv("../data/clean/geo_clean.csv", index=False)

print(os.listdir("../data/clean"))


# %%
customers = pd.read_csv(raw + "olist_customers_dataset.csv")
sellers = pd.read_csv(raw + "olist_sellers_dataset.csv")

zips = geo_clean["geolocation_zip_code_prefix"]
print("Customers with zip not in geo:", (~customers["customer_zip_code_prefix"].isin(zips)).sum())
print("Sellers with zip not in geo:  ", (~sellers["seller_zip_code_prefix"].isin(zips)).sum())

# %%
products = pd.read_csv(raw + "olist_products_dataset.csv")
cat = pd.read_csv(raw + "product_category_name_translation.csv")

products = products.merge(cat, on="product_category_name", how="left")
products["category"] = (products["product_category_name_english"]
                        .fillna(products["product_category_name"])
                        .fillna("unknown"))

print(products["category"].isna().sum(), "missing categories")
print(products["category"].nunique(), "categories")

# %%
payments = pd.read_csv(raw + "olist_order_payments_dataset.csv")

payments_order = (payments.groupby("order_id")
                          .agg(payment_value=("payment_value", "sum"),
                               n_payments=("payment_sequential", "count"))
                          .reset_index())
print(payments.shape[0], "->", payments_order.shape[0])

# %%
items = pd.read_csv(raw + "olist_order_items_dataset.csv")

products.to_csv("../data/clean/products_clean.csv", index=False)
payments_order.to_csv("../data/clean/payments_order.csv", index=False)
payments.to_csv("../data/clean/payments_clean.csv", index=False)
customers.to_csv("../data/clean/customers_clean.csv", index=False)
sellers.to_csv("../data/clean/sellers_clean.csv", index=False)
items.to_csv("../data/clean/items_clean.csv", index=False)

import os
print(sorted(os.listdir("../data/clean")))

# %%
print("Products in 'unknown':", (products["category"] == "unknown").sum())

untranslated = products[products["product_category_name_english"].isna()
                        & products["product_category_name"].notna()]
print(untranslated["product_category_name"].value_counts())

# %%
