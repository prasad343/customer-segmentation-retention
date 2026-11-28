# Data Dictionary

## Source and license
**Synthetic** data from `python/01_generate_data.py` (seed 701): 650 fictional customers placing 4,623 orders between 2024-01 and 2025-12. Customers follow four hidden behaviour groups (regular, occasional, one-time, inactive) so that segmentation has something real to find. Not real customer data. License: CC0 1.0 (data), MIT (code).

Files: `data/raw/customer_orders_raw.csv` (4,663 rows, messy) and `data/cleaned/customer_orders_clean.csv` (4,623 rows).

## Order table columns
| Column | Type | Meaning | Example |
| --- | --- | --- | --- |
| order_id | text | Unique order key (primary key). | O00123 |
| customer_id | text | Fictional customer identifier (650 customers). | C0042 |
| order_date | date | Order date (2024-01-01 to 2025-12-31). | 2025-03-14 |
| month | text | Year-month of order_date. Derived. | 2025-03 |
| region | text | Customer region: Central, East, South, West (one per customer). | West |
| order_value | decimal (USD) | Order revenue. | 142.50 |

## Customer-level fields (SQL view `vw_customer_rfm`, `outputs/*/customer_rfm.csv`)
| Customer-level field | Definition |
| --- | --- |
| recency_days | Days from last order to the snapshot date 2026-01-01 |
| frequency | Number of orders |
| monetary | Total revenue of the customer |
| r_score, f_score, m_score | Quintile scores 1-5 (5 best; recency: most recent = 5). SQL NTILE(5), ties broken by customer_id |
| rfm_code | Three-digit string of the scores, e.g. 545 |
| segment | Champions, Loyal, Occasional, At risk, One-time (rules in METHODOLOGY.md) |

## Defects injected into the raw file
Mixed case and spaces in `region`, dates in two formats, `order_value` as text (`$142.50`), blank `month`, blank `region` (recoverable because each customer has one region), 40 exact duplicate rows. All recoverable: cleaned data equals generated data.
