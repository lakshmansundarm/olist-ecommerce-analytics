# Olist E-commerce Analytics

End-to-end analysis of the Brazilian Olist e-commerce dataset (Sep 2016 to Oct 2018)
using SQL, Python and Power BI.

Dataset: Kaggle, "Brazilian E-Commerce Public Dataset by Olist"

## Business questions
1. How have revenue and orders changed over time?
2. Which categories and states earn the most?
3. Who are the best customers, and how many buy again?
4. How often are deliveries late, and does it hurt reviews?
5. Which sellers perform best and worst?

## Definitions
16. Late delivery is associated with a 1.73-point lower review score (95% CI 1.69 to 1.77, p < 0.001, Cohen's d = 1.45).
17. The gap holds in each of the five largest states (1.4 to 2.1 points), so geography does not explain it.
- Valid delivery = status `delivered` with a delivery date (96,470 orders)
- Repeat customer = a `customer_unique_id` with more than one delivered order
- Cohort = customers grouped by the month of their first delivered order
- Month-N retention = share of a cohort that bought again N calendar months after their first purchase month

## Key findings so far
1. Data covers Sep 2016 to Oct 2018. 2016 and late 2018 are incomplete.
2. 99,441 orders came from 96,096 unique customers, so repeat purchasing is rare (orders from returning customers are about 3.4% of all orders).
3. 97% of orders are delivered.
4. Revenue grew about 8x from Jan 2017 to Jan 2018, with a Black Friday peak in Nov 2017, then flattened in 2018.
5. Revenue is spread across categories: the top 7 make up about half, and no category exceeds 9.3%.
6. São Paulo accounts for about 38% of revenue, and the top 3 states for about 63%.
7. Average delivery takes 12.6 days against a promised 23.7 days, and 8.1% of valid deliveries are late.
8. Late orders average a 2.57 review score versus 4.29 for on-time orders.
9. About 46% of late orders get a 1-star review, while about 62% of on-time orders get 5 stars.
10. The exact repeat-customer rate is 3.00% (2,801 of 93,358 customers with a delivered order).
11. Repeat customers account for only about 5.5% of revenue.
12. One-time big spenders (top 40% by spend) are about 30% of customers and about 58% of revenue.
13. Repeat customers spend about 1.9x more per customer than one-time customers.
14. Month-1 retention averages about 0.5%, and later months stay near 0.2% to 0.3%, so there is no habit-forming retention curve.
15. The Black Friday 2017 cohort (7,060 new customers) retained about the same as other cohorts, so the acquisition spike did not bring better loyalty.

## Data cleaning log
1. Converted 5 order timestamp columns from text to datetime.
2. Defined a valid delivery as `delivered` with a delivery date (96,470 orders); 14 inconsistent orders excluded.
3. Created `delivery_days`, `promised_days` and `is_late`.
4. Removed 551 duplicate reviews, keeping the latest per order (98,673 rows).
5. Reduced geolocation from 1,000,163 rows to 19,015 unique zip prefixes.
6. Added English category names; 610 products have no category (`unknown`) and 2 categories are untranslated.
7. Aggregated payments to one row per order (99,440 rows) and kept the per-payment table.
8. Found 278 customers and 7 sellers with zip codes missing from the geo table; they are kept but won't appear on maps.

## Project structure
- `sql/`: core SQL queries
- `notebooks/`: exploration, SQL basics, cleaning, EDA, RFM and cohorts
- `data/clean/`: cleaned tables used for analysis and Power BI
- `reports/`: charts and insight outputs

## Exploratory charts
![Monthly revenue](reports/01_monthly_revenue.png)
![Top categories](reports/02_top_categories.png)
![Actual vs promised delivery](reports/03_delivery_vs_promised.png)
![Review scores late vs on time](reports/04_reviews_late_vs_ontime.png)
![RFM segments](reports/05_rfm_segments.png)
![Cohort retention](reports/06_cohort_retention.png)

## Project status
- [x] Data exploration, SQL and cleaning
- [x] Exploratory charts
- [x] RFM segmentation
- [x] Cohort retention
- [ ] Hypothesis test: late delivery vs. review score
- [ ] Seller scorecard
- [ ] Power BI dashboard