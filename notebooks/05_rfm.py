# %%
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
clean = "../data/clean/"

orders = pd.read_csv(clean + "orders_clean.csv", parse_dates=["order_purchase_timestamp"])
customers = pd.read_csv(clean + "customers_clean.csv")
items = pd.read_csv(clean + "items_clean.csv")

# one value per order = sum of item prices (same revenue definition as before)
order_value = items.groupby("order_id")["price"].sum().rename("order_value")

df = (orders[orders["order_status"] == "delivered"]
      .merge(customers[["customer_id", "customer_unique_id"]], on="customer_id")
      .merge(order_value, on="order_id"))

print(df.shape)
print("Unique customers:", df["customer_unique_id"].nunique())

# %%
snapshot = df["order_purchase_timestamp"].max() + pd.Timedelta(days=1)

rfm = (df.groupby("customer_unique_id")
         .agg(last_purchase=("order_purchase_timestamp", "max"),
              frequency=("order_id", "nunique"),
              monetary=("order_value", "sum"))
         .reset_index())
rfm["recency"] = (snapshot - rfm["last_purchase"]).dt.days

print("Snapshot date:", snapshot.date())
print(rfm["frequency"].value_counts().sort_index())
print()
print(f"Exact repeat-customer rate: {(rfm['frequency'] > 1).mean() * 100:.2f}%")
print(rfm[["recency", "monetary"]].describe().round(1))

# %%
rfm["R"] = pd.qcut(rfm["recency"], 5, labels=[5, 4, 3, 2, 1]).astype(int)   # 5 = most recent
rfm["M"] = pd.qcut(rfm["monetary"], 5, labels=[1, 2, 3, 4, 5]).astype(int)  # 5 = biggest spender
rfm["F"] = rfm["frequency"].clip(upper=3)                                   # 1, 2, or 3+

conditions = [
    (rfm["F"] >= 2) & (rfm["M"] >= 4),
    (rfm["F"] >= 2),
    (rfm["R"] >= 4) & (rfm["M"] >= 4),
    (rfm["R"] >= 4),
    (rfm["R"] <= 2) & (rfm["M"] >= 4),
    (rfm["R"] <= 2),
]
labels = ["Champions (repeat, high spend)",
          "Repeat customers",
          "Recent big spenders",
          "Recent one-time buyers",
          "Lapsed big spenders",
          "Lapsed low-value"]
rfm["segment"] = np.select(conditions, labels, default="Mid-cycle one-time")

summary = (rfm.groupby("segment")
              .agg(customers=("customer_unique_id", "count"),
                   avg_spend=("monetary", "mean"),
                   revenue=("monetary", "sum"))
              .assign(pct_customers=lambda d: 100 * d["customers"] / d["customers"].sum(),
                      pct_revenue=lambda d: 100 * d["revenue"] / d["revenue"].sum())
              .round(1)
              .sort_values("revenue", ascending=False))
display(summary)

# %%
plot = summary[["pct_customers", "pct_revenue"]].reset_index().melt(
    id_vars="segment", var_name="measure", value_name="pct")
plot["measure"] = plot["measure"].map({"pct_customers": "% of customers",
                                       "pct_revenue": "% of revenue"})

os.makedirs("../reports", exist_ok=True)
fig, ax = plt.subplots(figsize=(10, 5))
sns.barplot(data=plot, y="segment", x="pct", hue="measure",
            palette=["#264653", "#e9c46a"], ax=ax)
ax.set_title("Customer segments: share of customers vs. share of revenue")
ax.set_xlabel("%")
ax.set_ylabel("")
plt.tight_layout()
plt.savefig("../reports/05_rfm_segments.png", dpi=150)
plt.show()

# %%
rfm.to_csv("../data/clean/rfm_customers.csv", index=False)
print(rfm.shape)


