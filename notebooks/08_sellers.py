# %%
import pandas as pd

clean = "../data/clean/"
orders = pd.read_csv(clean + "orders_clean.csv")
items = pd.read_csv(clean + "items_clean.csv")
reviews = pd.read_csv(clean + "reviews_clean.csv")
sellers = pd.read_csv(clean + "sellers_clean.csv")

valid = orders[orders["is_valid_delivery"]][["order_id", "is_late", "delivery_days"]]

# one row per (order, seller) so multi-item orders aren't double counted
os_ = (items.groupby(["order_id", "seller_id"])["price"].sum().rename("revenue").reset_index()
            .merge(valid, on="order_id")
            .merge(reviews[["order_id", "review_score"]], on="order_id", how="left"))

score = (os_.groupby("seller_id")
            .agg(orders=("order_id", "nunique"),
                 revenue=("revenue", "sum"),
                 avg_review=("review_score", "mean"),
                 late_rate=("is_late", "mean"),
                 avg_delivery_days=("delivery_days", "mean"))
            .reset_index()
            .merge(sellers[["seller_id", "seller_state"]], on="seller_id"))

print(score.shape)
print(score.describe().round(2))
print("Sellers with 30+ orders:", (score["orders"] >= 30).sum())

# %%
score = score.sort_values("revenue", ascending=False).reset_index(drop=True)
score["cum_rev_pct"] = 100 * score["revenue"].cumsum() / score["revenue"].sum()

for n in [10, 30, 100, 300]:
    print(f"Top {n:>3} sellers = {score.loc[n - 1, 'cum_rev_pct']:.1f}% of revenue")

big = score["orders"] >= 30
print(f"\nSellers with 30+ orders: {big.sum()} ({100 * big.mean():.1f}% of sellers), "
      f"{100 * score.loc[big, 'revenue'].sum() / score['revenue'].sum():.1f}% of revenue")
print("Sellers with 1-2 orders:", (score["orders"] <= 2).sum())

# %%
big_df = score[score["orders"] >= 30].copy()
cols = ["seller_id", "seller_state", "orders", "revenue",
        "avg_review", "late_rate", "avg_delivery_days"]

print("Top 10 by revenue")
display(big_df.nlargest(10, "revenue")[cols].round(2))

print("Lowest 10 by average review")
display(big_df.nsmallest(10, "avg_review")[cols].round(2))

print("Correlation, late_rate vs avg_review:",
      round(big_df["late_rate"].corr(big_df["avg_review"]), 2))

# %%
import os
import matplotlib.pyplot as plt
import seaborn as sns
sns.set_theme(style="whitegrid")

big_df["late_pct"] = big_df["late_rate"] * 100
os.makedirs("../reports", exist_ok=True)

fig, ax = plt.subplots(figsize=(9, 6))
sns.scatterplot(data=big_df, x="late_pct", y="avg_review", size="revenue",
                sizes=(20, 400), alpha=0.5, color="#264653", legend=False, ax=ax)
ax.set_title("Sellers with 30+ orders: late rate vs. average review (bubble = revenue)")
ax.set_xlabel("% of orders delivered late")
ax.set_ylabel("Average review score")
plt.tight_layout()
plt.savefig("../reports/07_seller_scorecard.png", dpi=150)
plt.show()

# %%
score["reliable_sample"] = score["orders"] >= 30
score.to_csv("../data/clean/seller_scorecard.csv", index=False)
print(score.shape, score["reliable_sample"].sum())


