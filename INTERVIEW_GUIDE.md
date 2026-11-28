# Interview Guide: Customer Segmentation & Retention Analytics

## 1. 30-second introduction
"I built an end-to-end customer analytics project for a fictional business with 650 customers. I cleaned messy order data with Python, loaded it into MySQL, built RFM segments, cohort retention and a CLV estimate in SQL, replicated them in pandas and Excel formulas, and built a Power BI project and web dashboard. Champions are 42% of customers but 72% of revenue, and 93 at-risk customers hold $57,322 of past revenue, so I recommend a targeted win-back programme."

## 2. Detailed explanation (2 minutes)
1. **Problem:** all customers are treated alike; no view of best, at-risk or retention.
2. **Data:** 4,623 synthetic orders from 650 customers (2024-2025); raw version with injected defects.
3. **Cleaning:** Python with logged steps and assertions.
4. **SQL:** RFM view with NTILE, segments, repeat rate, retention, cohort matrix (recursive CTE), CLV with a backtest.
5. **Excel:** RFM scores and segments as live formulas (650/650 match SQL), cohort matrix, CLV sheet with an Assumptions panel.
6. **Power BI:** star-like model with an inactive date relationship, 23 measures, 5 pages.
7. **Web dashboard:** filters, cohort heatmap, win-back lists.
8. **Result:** repeat rate 77.38%, retention 71.89%, segments, CLV, recommendations.

## 3. Technologies used
MySQL (CTEs, window functions, recursive CTE), Python (pandas, NumPy, Matplotlib, Seaborn), Jupyter, Excel, Power BI (Power Query, DAX, PBIP/TMDL), HTML/JavaScript, Git/GitHub.

## 4. Dataset explanation
One row per order: `order_id`, `customer_id`, `order_date`, `region`, `order_value`. Customer-level RFM fields are derived. Synthetic data; see `documentation/DATA_DICTIONARY.md` and `documentation/METHODOLOGY.md`.

## 5. SQL questions
**Q1. What is RFM and how did you calculate it in SQL?**

Recency (days since last order), Frequency (number of orders), Monetary (total revenue). A view `vw_customer_rfm` groups orders by customer and uses `NTILE(5) OVER (ORDER BY ...)` to give 1-5 scores.

**Q2. What does `NTILE(5)` do?**

Splits the ordered rows into 5 equal groups and numbers them 1-5. I add `customer_id` to the ORDER BY so ties are broken the same way every time.

**Q3. How did you build cohorts?**

Cohort = month of first order (`MIN(order_date)` per customer). A recursive CTE creates month numbers 0-23, and a LEFT JOIN fills zero activity so the matrix is complete.

**Q4. What is a recursive CTE?**

A CTE that refers to itself: `SELECT 0 UNION ALL SELECT n+1 FROM idx WHERE n < 23` generates a number sequence without a numbers table.

**Q5. How do you get the average days between orders?**

`LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date)` and `DATEDIFF`. The result is 42.7 days; I also proved it equals total (last - first) / (orders - customers).

**Q6. Explain the CLV query.**

It backtests: segment customers as of 2025-01-01 using only earlier orders, then measures what share ordered in 2025. That share (p) feeds `AOV x annual orders x (p + p^2 + p^3)`.

**Q7. What bug did you find in your CLV first version?**

I used 'ordered in the last 180 days' as the survival proxy, but the segment rules already depend on recency, so p was 1.000 by construction - circular. I replaced it with the out-of-time backtest.

**Q8. Show a window function on customers.**

`RANK() OVER (ORDER BY monetary DESC)` for the top customers; `SUM(revenue) OVER ()` for revenue share per segment; `NTILE(10)` for revenue concentration deciles.

**Q9. How do you count new vs returning customers per month?**

A CTE gets each customer's first month; join to orders by month; `SUM(cohort = month)` counts new customers and `SUM(cohort <> month)` returning.

**Q10. How did you validate?**

Checks for duplicate order IDs, one region per customer, positive values, dates in range, and that the RFM view has all 650 customers. All 0 failures.

## 6. Excel questions
**Q1. How can RFM scores be computed with formulas?**

Rank each customer with `COUNTIF(range, ">"&value) + COUNTIF($G$2:G2, G2)` (ties broken by row order, which is customer_id order), then `ROUNDDOWN((rank-1)*5/COUNT,0)+1` gives the quintile. All 650 customers match SQL.

**Q2. Which functions power the Customers sheet?**

`COUNTIFS`, `SUMIFS`, `MINIFS`, `MAXIFS` per customer, `INDEX/MATCH`, `IF` for the segment rules, `ROUND`.

**Q3. What is the Assumptions sheet?**

A control panel (blue input cells) with the snapshot date and segment thresholds. Changing them recalculates every sheet; defaults reproduce SQL.

**Q4. How did you build the cohort matrix?**

A helper column marks one row per customer per month; `SUMIFS` counts active customers by cohort and month index; a heat-map colour scale shows retention.

**Q5. How do you check Excel vs SQL?**

KPI Summary and Segment/CLV/Cohort sheets show the SQL value and a Status column; the Customers sheet has a `matches_sql` flag for every customer.

**Q6. What is `INDEX/MATCH` vs `VLOOKUP`?**

Both lookup values; INDEX/MATCH can look left and is more robust to column changes. Lookup Tool uses both.

**Q7. Why avoid XLOOKUP here?**

It needs Excel 365/2021 and I could not test it, so I used functions I could verify.

**Q8. Performance?**

About 35,000 formulas with O(n^2) counting helpers. It recalculates in seconds to a minute; for real data I would do heavy steps in SQL/Python and load results.

## 7. Python questions
**Q1. How did you reproduce NTILE in pandas?**

A function assigns buckets in sorted order, giving the first `n % k` buckets one extra row, exactly like SQL. Ties are broken by `customer_id`.

**Q2. How did you do the cohort analysis in pandas?**

Cohort = per-customer minimum order month; month index = difference in months; `groupby(['cohort','month_index']).customer_id.nunique()`; a loop fills zeros for observable cells.

**Q3. How did you prove SQL and pandas agree?**

`05_cross_validate.py` compares 9 result tables including all 650 RFM rows and all 294 cohort cells.

**Q4. Explain the backtest in code.**

Filter orders before 2025-01-01, rebuild segments with the same function, check who ordered on/after that date, and average the flag per segment.

**Q5. A bug from rounding?**

Pandas rounded the average recency to 2 decimals then 1 (double rounding) and differed from SQL by 0.1. I rounded once, from the raw mean.

**Q6. What charts did you create?**

Segment size and revenue share, cohort heatmap, retention curve, monthly new vs returning customers, frequency-vs-monetary scatter.

**Q7. What is `pd.qcut` vs `NTILE`?**

`qcut` builds quantile bins on values and can fail with ties; ranking first (`rank(method='first')`) gives equal-sized groups like NTILE.

**Q8. Pandas efficiency tip?**

Vectorise; avoid row loops except for small loops such as building the cohort table.

## 8. Power BI and DAX questions
**Q1. Describe the data model.**

Orders fact, Customers table (one row per customer), Segments (CLV per segment), Calendar, plus a disconnected Cohort table. One relationship is inactive and used with USERELATIONSHIP.

**Q2. Why an inactive relationship?**

Two date relationships to the same Calendar would be ambiguous. The active one is order date; the inactive one (first order) is switched on only inside the `New Customers` measure.

**Q3. Explain `Yearly Retention`.**

Two variables hold the sets of customers active in 2024 and 2025 (ignoring the date slicer with `ALL(Calendar)`); `INTERSECT` keeps those in both; divide by the 2024 count.

**Q4. How do you make a cohort heatmap?**

A matrix with cohort on rows, month index on columns and the `Retention %` measure as values; conditional formatting by colour scale.

**Q5. Why is the Cohort table disconnected?**

It is a pre-computed matrix; linking it to Orders would add no value and could produce misleading filters.

**Q6. What does `Repeat Customers` do?**

`COUNTROWS(FILTER(VALUES(Orders[customer_id]), CALCULATE(COUNTROWS(Orders)) >= 2))`: loops over customers in the filter context and counts those with 2+ orders.

**Q7. Context transition?**

Inside an iterator, `CALCULATE` turns the current row into a filter. In `Repeat Customers`, `CALCULATE(COUNTROWS(Orders))` counts orders for the current customer.

**Q8. How is CLV shown?**

A `Segments` table holds the SQL-estimated CLV and survival probability; measures weight it by the number of customers in the current selection.

**Q9. Honest limitation?**

I could not open the project in Desktop. The model passed schema checks and static consistency checks, and I provide expected values to verify.

## 9. Business Analyst questions
**Q1. What is customer segmentation and why do it?**

Grouping customers by behaviour so each group gets the right action: reward Champions, win back At-risk, nurture One-time customers.

**Q2. How did you choose segment thresholds?**

Business judgement: 90 days = recent, 180 days = at risk, 5 orders and $500 = champion. They are inputs in Excel and documented; I would validate them with the business.

**Q3. Explain CLV simply.**

How much revenue we can expect from a customer in the next 3 years: order value x orders per year x the chance they stay active. It is an estimate with stated assumptions, not a forecast.

**Q4. What would you do with at-risk customers?**

Contact the highest-value ones first with personal offers; measure response against a control group.

**Q5. Retention vs repeat purchase rate?**

Repeat rate: share of customers with 2+ orders ever (77.4%). Retention: share of one year's customers who come back the next (71.9%).

**Q6. What did the cohort chart tell you?**

Most loss happens right after the first order (about 35% return in month 1), then retention flattens, so the first 90 days matter most.

**Q7. What are the risks of this analysis?**

Synthetic data, revenue not profit, small backtest groups, simple CLV assumptions.

**Q8. What next?**

Add margin, product and channel data, build a churn model, A/B test the win-back campaign.

## 10. Project challenges
1. **A circular CLV assumption.** My first survival proxy depended on the same recency rule as the segments (p = 1.000). I replaced it with an out-of-time backtest.
2. **Making SQL, pandas and Excel agree exactly on NTILE scores.** Ties made them differ; breaking ties by customer_id in all three fixed it (650/650 match).
3. **A complete cohort matrix.** Observed-only SQL results hide zero-retention cells; a recursive CTE generates the full grid.
4. **Data with recoverable defects.** My first generator blanked the region for customers with one order (unrecoverable). The cleaning assertion caught it; I changed the generator to blank only recoverable rows.
5. **Power BI without Desktop.** Schema validation, static checks and a checklist of expected values; I state what I could not verify.

## 11. Business insights to quote
- Champions: 42.0% of customers, 72.0% of revenue.
- 93 at-risk customers hold $57,322 of past revenue.
- Repeat purchase rate 77.38%, yearly retention 71.89%.
- About 35% of a cohort orders again in month 1.
- Backtest survival: Champions 95%, One-time 43%, At risk 15%.

## 12. Common technical follow-ups
**Q1. Is the data real?**

No, it is synthetic and labelled so. Customer groups were generated to make segmentation meaningful.

**Q2. Why RFM and not machine learning?**

RFM is simple, explainable and widely used for CRM; ML is a good next step once the basics are in place.

**Q3. How do you explain RFM to a manager?**

Who bought recently, how often, and how much - the three best clues to who is valuable.

**Q4. What if a customer has two regions?**

My validation asserts one region per customer; with real data I would choose the latest or most frequent and document it.

**Q5. What does a retention of 71.9% mean?**

Of customers who ordered in 2024, 71.9% ordered again in 2025.

**Q6. How would you automate the pipeline?**

Schedule cleaning and SQL jobs, refresh Power BI from the database, monitor data-quality checks.

## 13. Reproduce
```
pip install -r requirements.txt
python python/01_generate_data.py && python python/02_clean_data.py
python python/03_run_sql_mysql.py      # needs MySQL
python python/04_analysis.py && python python/05_cross_validate.py
```
