# %%
import numpy as np
import pandas as pd
from scipy import stats

clean = "../data/clean/"
orders = pd.read_csv(clean + "orders_clean.csv")
reviews = pd.read_csv(clean + "reviews_clean.csv")
customers = pd.read_csv(clean + "customers_clean.csv")

valid = orders[orders["is_valid_delivery"]]
df = (valid.merge(reviews[["order_id", "review_score"]], on="order_id")
           .merge(customers[["customer_id", "customer_state"]], on="customer_id"))

late = df.loc[df["is_late"], "review_score"]
ontime = df.loc[~df["is_late"], "review_score"]
print("Late:", len(late), " On time:", len(ontime))

# %%
t, p_t = stats.ttest_ind(late, ontime, equal_var=False)               # Welch t-test
u, p_u = stats.mannwhitneyu(late, ontime, alternative="two-sided")    # rank-based test

diff = late.mean() - ontime.mean()
se = np.sqrt(late.var() / len(late) + ontime.var() / len(ontime))
pooled_sd = np.sqrt(((len(late) - 1) * late.var() + (len(ontime) - 1) * ontime.var())
                    / (len(late) + len(ontime) - 2))

print(f"Mean difference: {diff:.2f} points")
print(f"95% CI: {diff - 1.96 * se:.2f} to {diff + 1.96 * se:.2f}")
print(f"Welch t-test p-value: {p_t:.3g}")
print(f"Mann-Whitney p-value: {p_u:.3g}")
print(f"Cohen's d (effect size): {diff / pooled_sd:.2f}")

# %%
top = df[df["customer_state"].isin(["SP", "RJ", "MG", "RS", "PR"])]
by_state = (top.groupby(["customer_state", "is_late"])["review_score"]
               .mean().unstack().round(2))
by_state["gap"] = by_state[True] - by_state[False]
print(by_state)

# %%
