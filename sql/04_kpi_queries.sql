USE customer_portfolio;

-- name: kpi_summary
WITH per_customer AS (
    SELECT customer_id, COUNT(*) AS orders FROM customer_orders GROUP BY customer_id
)
SELECT (SELECT COUNT(*) FROM customer_orders)                              AS orders,
       COUNT(*)                                                            AS customers,
       SUM(orders >= 2)                                                    AS repeat_customers,
       ROUND(100 * SUM(orders >= 2) / COUNT(*), 2)                         AS repeat_rate_pct,
       (SELECT ROUND(SUM(order_value), 2) FROM customer_orders)            AS revenue,
       (SELECT ROUND(AVG(order_value), 2) FROM customer_orders)            AS aov,
       ROUND(AVG(orders), 2)                                               AS orders_per_customer
FROM per_customer;

-- name: region_performance
SELECT region, COUNT(DISTINCT customer_id) AS customers, COUNT(*) AS orders,
       ROUND(SUM(order_value), 2) AS revenue,
       ROUND(SUM(order_value) / COUNT(DISTINCT customer_id), 2) AS revenue_per_customer
FROM customer_orders
GROUP BY region
ORDER BY revenue DESC;

-- name: monthly_engagement_trend
-- Active customers, orders and revenue per month, plus new vs returning customers.
WITH first_month AS (
    SELECT customer_id, MIN(month) AS cohort FROM customer_orders GROUP BY customer_id
), monthly AS (
    SELECT o.month, o.customer_id, f.cohort, COUNT(*) AS orders, SUM(o.order_value) AS revenue
    FROM customer_orders o JOIN first_month f ON f.customer_id = o.customer_id
    GROUP BY o.month, o.customer_id, f.cohort
)
SELECT month,
       COUNT(*)                          AS active_customers,
       SUM(cohort = month)               AS new_customers,
       SUM(cohort <> month)              AS returning_customers,
       SUM(orders)                       AS orders,
       ROUND(SUM(revenue), 2)            AS revenue,
       ROUND(SUM(orders) / COUNT(*), 2)  AS orders_per_active_customer
FROM monthly
GROUP BY month
ORDER BY month;

-- name: orders_per_customer_distribution
WITH per_customer AS (SELECT customer_id, COUNT(*) AS orders FROM customer_orders GROUP BY customer_id)
SELECT CASE WHEN orders = 1 THEN '1 order' WHEN orders <= 3 THEN '2-3 orders'
            WHEN orders <= 6 THEN '4-6 orders' ELSE '7+ orders' END AS order_band,
       COUNT(*) AS customers,
       ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS customer_share_pct
FROM per_customer
GROUP BY order_band
ORDER BY MIN(orders);

-- name: average_days_between_orders
WITH gaps AS (
    SELECT customer_id,
           DATEDIFF(order_date, LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date)) AS gap_days
    FROM customer_orders
)
SELECT ROUND(AVG(gap_days), 1) AS avg_days_between_orders,
       COUNT(gap_days) AS repeat_purchase_intervals
FROM gaps;

-- name: yearly_retention_2024_to_2025
-- Of customers who ordered in 2024, what share ordered again in 2025?
WITH a AS (SELECT DISTINCT customer_id FROM customer_orders WHERE order_date < '2025-01-01'),
     b AS (SELECT DISTINCT customer_id FROM customer_orders WHERE order_date >= '2025-01-01')
SELECT COUNT(*) AS customers_2024,
       SUM(b.customer_id IS NOT NULL) AS also_active_2025,
       ROUND(100 * SUM(b.customer_id IS NOT NULL) / COUNT(*), 2) AS retention_pct
FROM a LEFT JOIN b ON a.customer_id = b.customer_id;

-- name: revenue_concentration
-- Share of revenue produced by the top 10% of customers.
WITH ranked AS (
    SELECT customer_id, SUM(order_value) AS revenue,
           NTILE(10) OVER (ORDER BY SUM(order_value) DESC) AS decile
    FROM customer_orders GROUP BY customer_id
)
SELECT decile, COUNT(*) AS customers, ROUND(SUM(revenue), 2) AS revenue,
       ROUND(100 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 2) AS revenue_share_pct
FROM ranked
GROUP BY decile
ORDER BY decile;
