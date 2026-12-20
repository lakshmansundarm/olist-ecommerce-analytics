# %%
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="white")
clean = "../data/clean/"

orders = pd.read_csv(clean + "orders_clean.csv", parse_dates=["order_purchase_timestamp"])
customers = pd.read_csv(clean + "customers_clean.csv")

df = (orders[orders["order_status"] == "delivered"]
      .merge(customers[["customer_id", "customer_unique_id"]], on="customer_id"))

df["order_month"] = df["order_purchase_timestamp"].dt.to_period("M")
df["cohort_month"] = df.groupby("customer_unique_id")["order_month"].transform("min")
df["month_index"] = (df["order_month"] - df["cohort_month"]).apply(lambda x: x.n)

cohort = (df.groupby(["cohort_month", "month_index"])["customer_unique_id"]
            .nunique().unstack(fill_value=0))
cohort = cohort.loc["2017-01":"2018-05"]          # drop thin and incomplete months
retention = cohort.div(cohort[0], axis=0) * 100

print(cohort[0])                                   # cohort sizes
print(retention.iloc[:, :7].round(2))              # first 6 months after purchase

# %%
# Months after the last data month can't be observed yet, so we blank them out
last_month = df["order_month"].max()
ret = retention.iloc[:, 1:13].copy()
for cm in ret.index:
    max_idx = (last_month - cm).n
    for m in ret.columns:
        if m > max_idx:
            ret.loc[cm, m] = float("nan")
ret.index = ret.index.astype(str)

os.makedirs("../reports", exist_ok=True)
fig, ax = plt.subplots(figsize=(13, 6))
sns.heatmap(ret, annot=True, fmt=".2f", cmap="Blues", vmin=0, vmax=1.5,
            cbar_kws={"label": "% of cohort who bought again"}, ax=ax)
ax.set_title("Monthly retention by first-purchase cohort (%)")
ax.set_xlabel("Months since first purchase")
ax.set_ylabel("Cohort (first purchase month)")
plt.tight_layout()
plt.savefig("../reports/06_cohort_retention.png", dpi=150)
plt.show()

print(ret.mean().round(2))


