-- Customer Segmentation & Retention | MySQL 8 schema
-- Run from the repository root:  mysql --local-infile=1 -u <user> -p < sql/01_create_schema.sql
DROP DATABASE IF EXISTS customer_portfolio;
CREATE DATABASE customer_portfolio CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE customer_portfolio;

CREATE TABLE customer_orders (
    order_id     VARCHAR(10)   NOT NULL,
    customer_id  VARCHAR(10)   NOT NULL,
    order_date   DATE          NOT NULL,
    month        CHAR(7)       NOT NULL,          -- YYYY-MM
    region       VARCHAR(20)   NOT NULL,
    order_value  DECIMAL(10,2) NOT NULL,          -- order revenue (USD)
    PRIMARY KEY (order_id),
    INDEX idx_customer (customer_id, order_date),
    INDEX idx_month (month),
    CONSTRAINT chk_value CHECK (order_value > 0)
) ENGINE=InnoDB;

-- Customer-level RFM view. Snapshot date = 2026-01-01 (the day after the last order in the data).
-- Scores use NTILE(5): 5 = best. Segment rules are documented in documentation/METHODOLOGY.md.
CREATE VIEW vw_customer_rfm AS
WITH base AS (
    SELECT customer_id, MIN(region) AS region, MIN(order_date) AS first_order, MAX(order_date) AS last_order,
           COUNT(*) AS frequency, ROUND(SUM(order_value), 2) AS monetary
    FROM customer_orders
    GROUP BY customer_id
), scored AS (
    SELECT b.*, DATEDIFF('2026-01-01', last_order) AS recency_days FROM base b
)
SELECT customer_id, region, first_order, last_order, recency_days, frequency, monetary,
       NTILE(5) OVER (ORDER BY recency_days DESC, customer_id) AS r_score,
       NTILE(5) OVER (ORDER BY frequency, customer_id)         AS f_score,
       NTILE(5) OVER (ORDER BY monetary, customer_id)          AS m_score,
       CASE WHEN recency_days <= 90  AND frequency >= 5 AND monetary >= 500 THEN 'Champions'
            WHEN recency_days > 180  AND frequency >= 2                      THEN 'At risk'
            WHEN frequency = 1                                              THEN 'One-time'
            WHEN recency_days <= 90  AND frequency >= 2                      THEN 'Loyal'
            ELSE 'Occasional' END AS segment
FROM scored;
