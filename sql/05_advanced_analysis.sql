USE customer_portfolio;
-- RFM, segmentation, CLV and cohort analysis. Requires MySQL 8.0+ (window functions, CTEs).

-- name: customer_rfm
SELECT customer_id, region, first_order, last_order, recency_days, frequency, monetary,
       r_score, f_score, m_score, CONCAT(r_score, f_score, m_score) AS rfm_code, segment
FROM vw_customer_rfm
ORDER BY customer_id;

-- name: segment_summary
SELECT segment, COUNT(*) AS customers,
       ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS customer_share_pct,
       ROUND(SUM(monetary), 2) AS revenue,
       ROUND(100 * SUM(monetary) / SUM(SUM(monetary)) OVER (), 2) AS revenue_share_pct,
       ROUND(AVG(recency_days), 1) AS avg_recency_days,
       ROUND(AVG(frequency), 2) AS avg_orders,
       ROUND(AVG(monetary), 2) AS avg_revenue_per_customer
FROM vw_customer_rfm
GROUP BY segment
ORDER BY revenue DESC;

-- name: clv_estimate_by_segment
-- ESTIMATED 3-YEAR FORWARD CLV (revenue based, undiscounted). Assumptions (documentation/METHODOLOGY.md):
--   1. AOV and purchase rate stay constant; no margin, no discounting, no acquisition cost.
--   2. Annual orders = orders / observed tenure in years; tenure is floored at 1 year so new customers are not inflated.
--   3. p = yearly survival probability, measured by a BACKTEST: customers are segmented with the same rules as of
--      2025-01-01 (orders before that date only) and p = share of each segment that ordered again during 2025.
--   4. CLV3 = AOV x annual_orders x (p + p^2 + p^3).
WITH snap AS (
    SELECT customer_id, DATEDIFF('2025-01-01', MAX(order_date)) AS rec, COUNT(*) AS f, SUM(order_value) AS m
    FROM customer_orders WHERE order_date < '2025-01-01' GROUP BY customer_id
), snap_seg AS (
    SELECT customer_id,
           CASE WHEN rec <= 90  AND f >= 5 AND m >= 500 THEN 'Champions'
                WHEN rec > 180  AND f >= 2              THEN 'At risk'
                WHEN f = 1                              THEN 'One-time'
                WHEN rec <= 90  AND f >= 2              THEN 'Loyal'
                ELSE 'Occasional' END AS segment
    FROM snap
), active_2025 AS (
    SELECT DISTINCT customer_id FROM customer_orders WHERE order_date >= '2025-01-01'
), backtest AS (
    SELECT s.segment, COUNT(*) AS customers_at_snapshot,
           SUM(a.customer_id IS NOT NULL) AS ordered_in_2025,
           SUM(a.customer_id IS NOT NULL) / (COUNT(*) * 1e0) AS p
    FROM snap_seg s LEFT JOIN active_2025 a ON a.customer_id = s.customer_id
    GROUP BY s.segment
), cust AS (
    SELECT customer_id, segment, frequency, monetary,
           GREATEST(DATEDIFF('2026-01-01', first_order) / 365e0, 1) AS tenure_years
    FROM vw_customer_rfm
), seg AS (
    SELECT segment, COUNT(*) AS customers, SUM(monetary) / (SUM(frequency) * 1e0) AS aov,
           AVG(frequency / tenure_years) AS annual_orders, AVG(monetary) AS historical_clv
    FROM cust GROUP BY segment
)
SELECT g.segment, g.customers, ROUND(g.historical_clv, 2) AS historical_value_per_customer,
       ROUND(g.aov, 2) AS aov, ROUND(g.annual_orders, 2) AS annual_orders,
       b.customers_at_snapshot AS backtest_customers, ROUND(b.p, 3) AS survival_probability,
       ROUND(g.aov * g.annual_orders * (b.p + POW(b.p, 2) + POW(b.p, 3)), 2) AS est_3yr_future_clv
FROM seg g JOIN backtest b ON b.segment = g.segment
ORDER BY est_3yr_future_clv DESC;

-- name: cohort_retention_matrix
-- Complete matrix: every cohort month x months-since-first-order that has been observable (zeros included).
WITH RECURSIVE idx AS (
    SELECT 0 AS month_index UNION ALL SELECT month_index + 1 FROM idx WHERE month_index < 23
), first_month AS (
    SELECT customer_id, MIN(order_date) AS first_date FROM customer_orders GROUP BY customer_id
), cohorts AS (
    SELECT DATE_FORMAT(first_date, '%Y-%m') AS cohort, COUNT(*) AS cohort_size FROM first_month GROUP BY 1
), activity AS (
    SELECT DATE_FORMAT(f.first_date, '%Y-%m') AS cohort,
           TIMESTAMPDIFF(MONTH, DATE_FORMAT(f.first_date, '%Y-%m-01'), DATE_FORMAT(o.order_date, '%Y-%m-01')) AS month_index,
           COUNT(DISTINCT o.customer_id) AS active_customers
    FROM customer_orders o JOIN first_month f ON f.customer_id = o.customer_id
    GROUP BY 1, 2
)
SELECT c.cohort, i.month_index, COALESCE(a.active_customers, 0) AS active_customers, c.cohort_size,
       ROUND(100 * COALESCE(a.active_customers, 0) / c.cohort_size, 2) AS retention_pct
FROM cohorts c
JOIN idx i ON i.month_index <= TIMESTAMPDIFF(MONTH, CONCAT(c.cohort, '-01'), '2025-12-01')
LEFT JOIN activity a ON a.cohort = c.cohort AND a.month_index = i.month_index
ORDER BY c.cohort, i.month_index;

-- name: average_retention_by_month_index
WITH RECURSIVE idx AS (
    SELECT 0 AS month_index UNION ALL SELECT month_index + 1 FROM idx WHERE month_index < 23
), first_month AS (
    SELECT customer_id, MIN(order_date) AS first_date FROM customer_orders GROUP BY customer_id
), cohorts AS (
    SELECT DATE_FORMAT(first_date, '%Y-%m') AS cohort, COUNT(*) AS cohort_size FROM first_month GROUP BY 1
), activity AS (
    SELECT DATE_FORMAT(f.first_date, '%Y-%m') AS cohort,
           TIMESTAMPDIFF(MONTH, DATE_FORMAT(f.first_date, '%Y-%m-01'), DATE_FORMAT(o.order_date, '%Y-%m-01')) AS month_index,
           COUNT(DISTINCT o.customer_id) AS active_customers
    FROM customer_orders o JOIN first_month f ON f.customer_id = o.customer_id
    GROUP BY 1, 2
), matrix AS (
    SELECT c.cohort, i.month_index, COALESCE(a.active_customers, 0) AS active_customers, c.cohort_size
    FROM cohorts c
    JOIN idx i ON i.month_index <= TIMESTAMPDIFF(MONTH, CONCAT(c.cohort, '-01'), '2025-12-01')
    LEFT JOIN activity a ON a.cohort = c.cohort AND a.month_index = i.month_index
)
SELECT month_index, SUM(cohort_size) AS customers_observable, SUM(active_customers) AS active_customers,
       ROUND(100 * SUM(active_customers) / SUM(cohort_size), 2) AS weighted_retention_pct
FROM matrix
WHERE month_index IN (0, 1, 2, 3, 6, 9, 12, 18)
GROUP BY month_index
ORDER BY month_index;

-- name: top_20_high_value_customers
SELECT customer_id, region, frequency, monetary, recency_days, segment,
       RANK() OVER (ORDER BY monetary DESC) AS value_rank
FROM vw_customer_rfm
ORDER BY value_rank, customer_id
LIMIT 20;

-- name: at_risk_high_value_customers
-- At-risk customers (2+ orders, no purchase for 180+ days) ordered by past value: win-back priority list.
SELECT customer_id, region, frequency, monetary, recency_days, last_order
FROM vw_customer_rfm
WHERE segment = 'At risk'
ORDER BY monetary DESC
LIMIT 20;

-- name: loyalty_by_order_count
SELECT CASE WHEN frequency = 1 THEN '1 order' WHEN frequency <= 3 THEN '2-3 orders'
            WHEN frequency <= 6 THEN '4-6 orders' ELSE '7+ orders' END AS loyalty_band,
       COUNT(*) AS customers, ROUND(SUM(monetary), 2) AS revenue,
       ROUND(AVG(monetary), 2) AS avg_revenue_per_customer,
       ROUND(100 * AVG(recency_days <= 90), 2) AS active_last_90d_pct
FROM vw_customer_rfm
GROUP BY loyalty_band
ORDER BY MIN(frequency);
