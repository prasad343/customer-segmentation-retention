# Business Analysis: Customer Segmentation & Retention

## 1. Business problem
A (fictional) online business has 650 customers and $697,116 of revenue but treats every customer the same. It does not know who its best customers are, who is drifting away, or how long customers stay.

## 2. Business objectives
1. Understand purchasing behaviour (frequency, order value, timing).
2. Segment customers with RFM so each group gets the right treatment.
3. Measure repeat purchase, retention and cohort behaviour.
4. Estimate customer lifetime value with clear assumptions.
5. Identify high-value and at-risk customers and recommend retention actions.

## 3. Stakeholders
| Stakeholder | Need |
| --- | --- |
| Head of CRM / retention | Segments, win-back lists, retention curve |
| Marketing manager | Who to target, cohort quality |
| Finance | CLV estimate and assumptions |
| Executive team | Overall health: customers, revenue, repeat rate, retention |

## 4. Functional requirements
FR1 Customer KPIs with Year/Region/Segment filters. FR2 RFM scores and named segments. FR3 Segment scorecard with revenue share and estimated CLV. FR4 Monthly cohort retention matrix and curve. FR5 Top customers and at-risk (win-back) lists. FR6 CLV assumptions visible. FR7 All numbers identical in SQL, pandas, Excel, Power BI, web dashboard.

## 5. KPI definitions
| KPI | Definition |
| --- | --- |
| Customers / orders / revenue | Distinct customers, order rows, sum of order value |
| Average order value | Revenue / orders |
| Orders per customer | Orders / customers |
| Repeat purchase rate | Customers with 2+ orders / customers |
| Yearly retention | 2024 customers who also ordered in 2025 / 2024 customers |
| Recency, Frequency, Monetary | See METHODOLOGY.md |
| Segment share | Customers (or revenue) in a segment / total |
| Estimated CLV | See METHODOLOGY.md (assumption-based) |
| Cohort retention | Cohort customers ordering N months after first order / cohort size |

## 6. Business questions
1. How often and how much do customers buy? 2. Who are Champions and who is at risk? 3. What share of customers come back? 4. How quickly does retention fall after the first order? 5. How much is a customer worth by segment?

## 7. Methodology
See [`METHODOLOGY.md`](METHODOLOGY.md). Cleaned data -> MySQL view with RFM -> pandas replication -> Excel formulas (RFM scores, segments, CLV, cohorts as live formulas; 650 of 650 customers match SQL) -> Power BI model -> web dashboard.

## 8. Key findings (synthetic data)
- 650 customers, 4,623 orders, $697,116 revenue, AOV $150.79, 7.11 orders per customer; average gap between orders 42.7 days.
- **Repeat purchase rate 77.38%**; **yearly retention 2024 to 2025 71.89%**.
- **Champions**: 273 customers (42.0%) produce **72.0%** of revenue.
- **At risk**: 93 customers hold $57,322 of past revenue (top win-back target: C0267, $3,988, silent 225 days).
- **One-time customers**: 147 (22.6%); in the backtest only 43% of one-time customers ordered again the following year.
- **Cohorts**: about 35% of a cohort orders again in month 1, then retention stays around 33% at month 3 and 25% at month 12.
- **Revenue concentration**: the top 10% of customers generate 35.1% of revenue.
- **Estimated 3-year forward CLV per customer**: Champions $3,765, Occasional $1,150, Loyal $996, At risk $77, One-time $54 (assumption-based).
- Regional revenue: East $187,026, Central $182,288, West $177,558, South $150,244.

## 9. Recommendations (supported by the analysis)
1. **Protect Champions**: loyalty rewards and early access; they drive 72% of revenue.
2. **Win back at-risk customers** with personal offers, highest-value first (list in `outputs/python_results/at_risk_high_value_customers.csv`).
3. **Improve second-purchase onboarding**: 147 customers bought once and few return.
4. **Focus on the first 90 days**: most cohort loss happens after the first order.
5. **Spend retention budget where survival probability is high** (Champions 95%, Loyal 94%); avoid broad discounts on At-risk/One-time groups without testing.

## 10. Data limitations
Synthetic data; two years only; revenue (not profit); no product, channel or demographic data; CLV assumptions are simple and some backtest groups are small; thresholds are business judgement.

## 11. Future improvements
Add margin to CLV; predictive churn model (e.g. BG/NBD or classification); test win-back offers with a control group; add product and channel data; automate refresh.
