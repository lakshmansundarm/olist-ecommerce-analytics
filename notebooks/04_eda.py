# %%
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
clean = "../data/clean/"
os.makedirs("../reports", exist_ok=True)

date_cols = ["order_purchase_timestamp", "order_delivered_customer_date",
             "order_estimated_delivery_date"]
orders = pd.read_csv(clean + "orders_clean.csv", parse_dates=date_cols)
items = pd.read_csv(clean + "items_clean.csv")
products = pd.read_csv(clean + "products_clean.csv")
reviews = pd.read_csv(clean + "reviews_clean.csv")

delivered = orders[orders["order_status"] == "delivered"]
print(orders.shape, items.shape, products.shape, reviews.shape)

# %%
monthly = (items.merge(delivered[["order_id", "order_purchase_timestamp"]], on="order_id")
                .assign(month=lambda d: d["order_purchase_timestamp"].dt.to_period("M").dt.to_timestamp())
                .groupby("month")["price"].sum())
monthly = monthly["2017-01":"2018-08"]   # drop the thin edge months

fig, ax = plt.subplots(figsize=(11, 4.5))
ax.plot(monthly.index, monthly.values / 1000, marker="o", color="#1f77b4")
ax.set_title("Monthly revenue (delivered orders), Jan 2017 to Aug 2018")
ax.set_ylabel("Revenue (thousands)")
ax.set_xlabel("")
peak = monthly.idxmax()
ax.annotate("Black Friday peak\n(Nov 2017)", xy=(pd.Timestamp("2017-11-01"), monthly["2017-11-01"] / 1000),
            xytext=(pd.Timestamp("2017-06-01"), 900), arrowprops=dict(arrowstyle="->"))
plt.tight_layout()
plt.savefig("../reports/01_monthly_revenue.png", dpi=150)
plt.show()

# %%
cat_rev = (items.merge(delivered[["order_id"]], on="order_id")
                .merge(products[["product_id", "category"]], on="product_id")
                .groupby("category")["price"].sum()
                .sort_values(ascending=False).head(10))

fig, ax = plt.subplots(figsize=(9, 5))
sns.barplot(x=cat_rev.values / 1000, y=cat_rev.index, color="#2a9d8f", ax=ax)
ax.set_title("Top 10 categories by revenue")
ax.set_xlabel("Revenue (thousands)")
ax.set_ylabel("")
plt.tight_layout()
plt.savefig("../reports/02_top_categories.png", dpi=150)
plt.show()

# %%
valid = orders[orders["is_valid_delivery"]]

fig, ax = plt.subplots(figsize=(10, 4.5))
sns.histplot(valid["delivery_days"].clip(upper=60), bins=60, color="#e76f51",
             label="Actual", alpha=0.7, ax=ax)
sns.histplot(valid["promised_days"].clip(upper=60), bins=60, color="#264653",
             label="Promised", alpha=0.5, ax=ax)
ax.set_title("Actual vs. promised delivery time (days, capped at 60)")
ax.set_xlabel("Days from purchase")
ax.legend()
plt.tight_layout()
plt.savefig("../reports/03_delivery_vs_promised.png", dpi=150)
plt.show()

# %%
rv = valid.merge(reviews[["order_id", "review_score"]], on="order_id")
rv["delivery"] = rv["is_late"].map({True: "Late", False: "On time"})

dist = (rv.groupby("delivery")["review_score"]
          .value_counts(normalize=True).mul(100)
          .rename("pct").reset_index())

fig, ax = plt.subplots(figsize=(8, 4.5))
sns.barplot(data=dist, x="review_score", y="pct", hue="delivery",
            palette={"On time": "#2a9d8f", "Late": "#e76f51"}, ax=ax)
ax.set_title("Review score distribution: late vs. on-time orders")
ax.set_xlabel("Review score")
ax.set_ylabel("% of orders in group")
plt.tight_layout()
plt.savefig("../reports/04_reviews_late_vs_ontime.png", dpi=150)
plt.show()

print(rv.groupby("delivery")["review_score"].agg(["count", "mean"]).round(2))

# %%
