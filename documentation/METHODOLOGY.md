# Methodology and Assumptions

## Snapshot date
Recency is measured at **2026-01-01**, the day after the last order.

## RFM
- **Recency** = days since last order; **Frequency** = number of orders; **Monetary** = total revenue.
- **Scores:** customers are ranked and cut into five equal groups (`NTILE(5)`), 5 = best (for recency, the most recent). Ties are broken by customer_id so SQL, pandas and Excel agree exactly (650 customers divide evenly into 5 groups of 130).

## Segments (rules checked in this order)
| Segment | Rule |
| --- | --- |
| Champions | last order <= 90 days ago AND 5+ orders AND $500+ revenue |
| At risk | last order > 180 days ago AND 2+ orders |
| One-time | exactly 1 order |
| Loyal | last order <= 90 days ago AND 2+ orders |
| Occasional | everyone else (repeat customers 91-180 days since last order) |

Thresholds are inputs on the Excel `Assumptions` sheet. They are business judgement, not statistical optima.

## Repeat purchase rate
Customers with 2+ orders / customers = 77.38% (503 of 650).

## Yearly retention
Customers who ordered in 2024 and also ordered in 2025 / customers who ordered in 2024 = 71.89% (289 of 402).

## Cohort analysis
Cohort = month of a customer's first order. Cell (cohort, N) = distinct cohort customers with an order N months later. Only observable cells are shown (months after 2025-12 do not exist). The average retention curve weights each cohort by its size and only uses cohorts old enough to be observed at month N.

## Customer lifetime value (CLV) estimate - assumptions
This is an **estimate** with deliberately simple assumptions:
1. **Revenue based**: no gross margin, no servicing or acquisition cost, no discounting.
2. **Constant behaviour**: average order value (AOV) and purchase rate stay constant.
3. **Annual orders** = orders / observed tenure in years; tenure is floored at 1 year so new customers are not inflated.
4. **Survival probability p**: measured by a **backtest**. Customers are re-segmented as of 2025-01-01 using only earlier orders; p = the share of each segment that ordered again in 2025. (This avoids the circular shortcut of defining p from the same rules that define the segments.)
5. **3-year horizon**: `CLV3 = AOV x annual orders x (p + p^2 + p^3)`; p, p^2, p^3 represent the chance the customer is still active in years 1, 2, 3.
6. **Small samples**: some backtest groups are small (At risk: 13 customers; Occasional: 33), so treat CLV as a **ranking aid, not a financial forecast**.

Result:

| segment | customers | aov | annual_orders | backtest_customers | survival_probability | est_3yr_CLV |
| --- | --- | --- | --- | --- | --- | --- |
| Champions | 273 | $158.64 | 8.75 | 101 | 0.950 | $3,764.58 |
| Occasional | 75 | $154.70 | 5.72 | 33 | 0.636 | $1,150.20 |
| Loyal | 62 | $116.90 | 3.20 | 118 | 0.941 | $995.58 |
| At risk | 93 | $125.71 | 3.38 | 13 | 0.154 | $77.06 |
| One-time | 147 | $92.46 | 0.84 | 137 | 0.431 | $53.91 |

## Other definitions
- **Average days between orders** = sum over customers of (last order - first order) / (orders - customers). The gaps between consecutive orders add up to last minus first, so this is the mean gap (42.7 days).
- **Loyalty bands** by number of orders: 1, 2-3, 4-6, 7+.
- **New vs returning customers** in a month: new = customers whose first order falls in that month.
