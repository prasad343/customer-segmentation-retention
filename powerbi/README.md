# Native Power BI project (PBIP)

`CustomerSegmentationRetention.pbip` + `.Report` + `.SemanticModel` form a **Power BI Project** (PBIR report + TMDL model).

## How to open
1. Install **Power BI Desktop** (Windows, free); enable the *Power BI Project (.pbip)* and *TMDL* preview options if asked.
2. Open `CustomerSegmentationRetention.pbip` and click **Refresh**. Data is embedded (no path setup).
3. Optional: File > Save as `.pbix`. Add your own screenshots to `../screenshots/` (e.g. `powerbi_01_overview.png`).

> **Status honesty:** generated and checked **without** Power BI Desktop. It passes Microsoft's JSON schemas and static consistency checks; it has **not** been opened, refreshed or rendered in Desktop and the DAX has not been executed. Use `VALIDATION_CHECKLIST.md`.

## Data model
| Table | Role | Source |
| --- | --- | --- |
| `Orders` | Fact: one row per order | Shared query `Src_Orders` (embedded cleaned CSV) |
| `Customers` | One row per customer: RFM values, scores, segment | `Src_Customers` (embedded export of SQL view `vw_customer_rfm`) |
| `Segments` | One row per segment: backtest survival probability, estimated CLV | `Src_Segments` (SQL CLV query output) |
| `Cohort` | Cohort x months-since-first-order matrix | `Src_Cohort` (SQL cohort query output) |
| `Calendar` | Date dimension (2024-2025) | Power Query `List.Dates` |

Relationships: `Orders[order_date]` -> `Calendar[Date]`; `Orders[customer_id]` -> `Customers[customer_id]`; `Customers[segment]` -> `Segments[segment]`; **inactive** `Customers[first_order]` -> `Calendar[Date]` (used with `USERELATIONSHIP` to count new customers by month). `Cohort` is intentionally disconnected.

## DAX measures (23)
Core: Revenue, Order Count, Active Customers, Avg Order Value, Orders per Customer. Retention: Repeat Customers, Repeat Purchase Rate, New Customers, Returning Customers, Yearly Retention 2024 to 2025, Avg Days Between Orders. Segments: Customers in Selection, Customer Share %, Revenue Share %, Champions Revenue Share, At-risk Customers. RFM: Avg Recency (days), Avg Frequency (orders), Avg Monetary. CLV: Est 3-Yr CLV Total, Est 3-Yr CLV per Customer, Segment Survival Probability. Cohort: Retention %.

```
New Customers = CALCULATE(COUNTROWS(Customers), USERELATIONSHIP(Customers[first_order], Calendar[Date]))
Yearly Retention 2024 to 2025 =
    VAR C24 = CALCULATETABLE(VALUES(Orders[customer_id]), ALL(Calendar), Calendar[Year] = 2024)
    VAR C25 = CALCULATETABLE(VALUES(Orders[customer_id]), ALL(Calendar), Calendar[Year] = 2025)
    RETURN DIVIDE(COUNTROWS(INTERSECT(C24, C25)), COUNTROWS(C24))
```

## Report pages
1. **Overview**: Year/Region/Segment slicers, 6 KPI cards, monthly revenue, new vs returning customers, revenue by region, orders per active customer.
2. **Segments & RFM**: customers by segment (donut), revenue share, frequency-vs-monetary scatter, segment scorecard with CLV.
3. **Retention & Cohorts**: retention cards, average retention curve, cohort matrix, monthly active customers.
4. **Customer Value**: CLV by segment, backtest survival, top customers table, at-risk (win-back) table with a visual filter on `segment = At risk`, CLV matrix.
5. **Findings & Recommendations**: text summary.

Visual interactions: the region bar does not filter the monthly revenue line. Theme: `CorporateAnalytics`.

## Known design notes
`Avg Days Between Orders` is valid for the full period (no date slicer). `Yearly Retention` ignores the Year slicer on purpose.
