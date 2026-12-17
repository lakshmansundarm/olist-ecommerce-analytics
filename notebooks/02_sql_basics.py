# %%
import sqlite3
import pandas as pd

conn = sqlite3.connect("../data/olist.db")

def q(sql):
    return pd.read_sql(sql, conn)

# %%
display(q("SELECT * FROM orders LIMIT 5"))

# %%
display(q("""
SELECT COUNT(*) AS delivered_orders
FROM orders
WHERE order_status = 'delivered'
"""))

# %%
display(q("""
SELECT order_status, COUNT(*) AS n
FROM orders
GROUP BY order_status
ORDER BY n DESC
"""))

# %%
display(q("""
SELECT strftime('%Y-%m', order_purchase_timestamp) AS month,
       COUNT(*) AS orders
FROM orders
GROUP BY month
ORDER BY month
"""))

# %%
display(q("""
SELECT strftime('%Y-%m', o.order_purchase_timestamp) AS month,
       COUNT(DISTINCT o.order_id) AS orders,
       ROUND(SUM(i.price), 2) AS revenue
FROM orders o
JOIN items i ON o.order_id = i.order_id
WHERE o.order_status = 'delivered'
GROUP BY month
ORDER BY month
"""))

# %%
display(q("SELECT ROUND(SUM(price), 2) AS correct_revenue FROM items"))

display(q("""
SELECT ROUND(SUM(i.price), 2) AS inflated_revenue
FROM items i
JOIN payments p ON i.order_id = p.order_id
"""))

# %%
display(q("""
WITH cat_rev AS (
    SELECT COALESCE(t.product_category_name_english,
                    p.product_category_name, 'unknown') AS category,
           COUNT(DISTINCT i.order_id) AS orders,
           ROUND(SUM(i.price), 2) AS revenue
    FROM items i
    JOIN orders o   ON i.order_id = o.order_id
    JOIN products p ON i.product_id = p.product_id
    LEFT JOIN category t ON p.product_category_name = t.product_category_name
    WHERE o.order_status = 'delivered'
    GROUP BY category
)
SELECT category, orders, revenue,
       ROUND(100.0 * revenue / SUM(revenue) OVER (), 1) AS pct_of_total,
       ROUND(100.0 * SUM(revenue) OVER (ORDER BY revenue DESC)
             / SUM(revenue) OVER (), 1) AS cumulative_pct
FROM cat_rev
ORDER BY revenue DESC
LIMIT 10
"""))

# %%
display(q("""
SELECT c.customer_state AS state,
       COUNT(DISTINCT o.order_id) AS orders,
       ROUND(SUM(i.price), 2) AS revenue,
       RANK() OVER (ORDER BY SUM(i.price) DESC) AS revenue_rank
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN items i     ON o.order_id = i.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state
ORDER BY revenue DESC
LIMIT 10
"""))

# %%
display(q("""
SELECT
  COUNT(*) AS delivered_orders,
  ROUND(AVG(julianday(order_delivered_customer_date)
          - julianday(order_purchase_timestamp)), 1) AS avg_delivery_days,
  ROUND(100.0 * SUM(order_delivered_customer_date > order_estimated_delivery_date)
          / COUNT(*), 1) AS pct_late
FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
"""))

# %%
display(q("""
SELECT order_status,
       SUM(order_delivered_customer_date IS NULL)     AS no_delivery_date,
       SUM(order_delivered_customer_date IS NOT NULL) AS has_delivery_date
FROM orders
GROUP BY order_status
"""))

# %%
display(q("""
WITH r AS (
    SELECT order_id, AVG(review_score) AS score
    FROM reviews
    GROUP BY order_id
)
SELECT CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
            THEN 'late' ELSE 'on time' END AS delivery,
       COUNT(*) AS orders,
       ROUND(AVG(r.score), 2) AS avg_review_score
FROM orders o
JOIN r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY delivery
"""))

# %%
