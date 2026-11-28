# Data Cleaning Methodology

Script `python/02_clean_data.py`: `data/raw/customer_orders_raw.csv` -> `data/cleaned/customer_orders_clean.csv`; log in `outputs/cleaning_log.csv`.

| step | rows_affected |
| --- | --- |
| raw rows loaded | 4663 |
| region text standardised | 70 |
| dates converted from DD-Mon-YYYY | 90 |
| order value text converted | 80 |
| missing month rebuilt | 62 |
| missing region filled from customer's other orders | 52 |
| exact duplicate rows removed | 40 |
| clean rows written | 4623 |

## Rules
1. Trim and title-case `region`.
2. Parse dates from two formats to ISO.
3. Convert `order_value` text to numbers.
4. Rebuild blank `month` from the date.
5. Fill blank `region` from the same customer's other orders (a customer has one region); only customers with another order were blanked.
6. Drop exact duplicates.
7. Assert: unique `order_id`, no nulls, positive order values, one region per customer, no dates after 2025-12-31.
