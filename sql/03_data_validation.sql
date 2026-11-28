USE customer_portfolio;

-- name: validation_checks
-- Every check should return failed_rows = 0.
SELECT 'row_count_is_4623' AS check_name, ABS(COUNT(*) - 4623) AS failed_rows FROM customer_orders
UNION ALL SELECT 'duplicate_order_id', COUNT(*) - COUNT(DISTINCT order_id) FROM customer_orders
UNION ALL SELECT 'customer_count_is_650', ABS(COUNT(DISTINCT customer_id) - 650) FROM customer_orders
UNION ALL SELECT 'month_not_matching_date', SUM(month <> DATE_FORMAT(order_date, '%Y-%m')) FROM customer_orders
UNION ALL SELECT 'customers_with_multiple_regions', COUNT(*) FROM (
       SELECT customer_id FROM customer_orders GROUP BY customer_id HAVING COUNT(DISTINCT region) > 1) x
UNION ALL SELECT 'non_positive_order_value', SUM(order_value <= 0) FROM customer_orders
UNION ALL SELECT 'dates_outside_2024_2025', SUM(order_date < '2024-01-01' OR order_date > '2025-12-31') FROM customer_orders
UNION ALL SELECT 'customers_missing_from_rfm_view', 650 - COUNT(*) FROM vw_customer_rfm;

-- name: row_profile
SELECT COUNT(*) AS orders, COUNT(DISTINCT customer_id) AS customers,
       MIN(order_date) AS first_date, MAX(order_date) AS last_date FROM customer_orders;
