-- 1. Monthly revenue and orders (delivered orders only, revenue = item price excluding freight)
SELECT strftime('%Y-%m', o.order_purchase_timestamp) AS month,
       COUNT(DISTINCT o.order_id) AS orders,
       ROUND(SUM(i.price), 2) AS revenue
FROM orders o
JOIN items i ON o.order_id = i.order_id
WHERE o.order_status = 'delivered'
GROUP BY month
ORDER BY month;

-- 2. Top 10 categories with revenue share and cumulative share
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
LIMIT 10;

-- 3. Top 10 states by revenue with ranking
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
LIMIT 10;