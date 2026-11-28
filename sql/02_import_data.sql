-- Loads the CLEANED csv. Run from the repository root so the relative path resolves.
USE customer_portfolio;
TRUNCATE TABLE customer_orders;

LOAD DATA LOCAL INFILE 'data/cleaned/customer_orders_clean.csv'
INTO TABLE customer_orders
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(order_id, customer_id, order_date, month, region, order_value);
