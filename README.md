# Customer Segmentation & Retention Analytics

> End-to-end analytics project: **SQL (MySQL) + Python + Excel + Power BI (PBIP) + interactive web dashboard**.
> Data are **synthetic** (650 fictional customers, USD). Built as a fresher Data Analyst / Business Analyst portfolio project.

## Project overview
Segments customers with RFM, measures repeat purchase, retention and cohorts, estimates customer lifetime value (with documented assumptions) and identifies high-value and at-risk customers.

## Business problem
A business with 650 customers and $697,116 revenue treats all customers alike. See [`documentation/BUSINESS_ANALYSIS.md`](documentation/BUSINESS_ANALYSIS.md).

## Objectives
Understand buying behaviour; segment customers; measure repeat purchase and retention; build cohort analysis; estimate CLV; give retention recommendations.

## Technology stack
| Layer | Tools |
| --- | --- |
| SQL | MySQL 8 (tested on MariaDB 10.11): view with NTILE, recursive CTE cohorts, CLV backtest |
| Python | pandas, NumPy, Matplotlib, Seaborn, Jupyter |
| Excel | RFM/segments/CLV/cohorts as formulas, Assumptions panel, PivotTables, validation |
| Power BI | Power Query, DAX, TMDL model, PBIR report (`.pbip`) |
| Web | Single-file HTML/CSS/JavaScript dashboard |

## Dataset
Synthetic (`python/01_generate_data.py`, seed 701): 650 customers, 4,623 orders, 2024-01 to 2025-12. Raw file (4,663 rows, messy) and cleaned file (4,623). [`documentation/DATA_DICTIONARY.md`](documentation/DATA_DICTIONARY.md). CC0 1.0 (data), MIT (code). Not real data.

## Architecture
```
raw CSV --02_clean_data.py--> cleaned CSV --+--> MySQL (sql/ incl. RFM view) --> outputs/sql_results/
                                            +--> pandas ----------------------> outputs/python_results/ + charts
                                            +--> Excel (formulas, pivots)
                                            +--> Power BI project (powerbi/)
                                            +--> index.html web dashboard
          05_cross_validate.py: SQL vs pandas (9/9 tables, all 650 customers and 294 cohort cells)
```

## Data cleaning methodology
Trim text, parse mixed dates, convert `$` text, rebuild month, fill region from the customer's other orders, drop 40 duplicates, assert quality rules. [`documentation/DATA_CLEANING.md`](documentation/DATA_CLEANING.md).

## SQL analysis
[`sql/`](sql/): schema + `vw_customer_rfm`, import, validation, KPI queries (engagement, distribution, retention, concentration), advanced queries (segments, CLV backtest, cohort matrix, win-back lists). Outputs in [`outputs/sql_results/`](outputs/sql_results/).

## Excel analysis
[`excel/customer_retention_analysis.xlsx`](excel/customer_retention_analysis.xlsx): Assumptions, KPI Summary (reconciled), Segment Analysis, CLV Estimate, Cohort Retention, Monthly Engagement, Loyalty, Customers (650 rows of RFM formulas), Lookup Tool, Pivot Tables, Dashboard. 35,708 formulas, 0 errors; 650/650 customers match SQL.

## Python analysis
[`python/`](python/) scripts and executed notebook [`notebooks/customer_analysis.ipynb`](notebooks/customer_analysis.ipynb).

![Segments](outputs/charts/segments_customers_revenue.png)
![Cohort retention](outputs/charts/cohort_retention_heatmap.png)

## Power BI dashboard
Native **Power BI Project** in [`powerbi/`](powerbi/): Orders, Customers, Segments, Cohort, Calendar; 23 DAX measures; 5 pages. See [`powerbi/README.md`](powerbi/README.md).

**Honest status:** schema-validated and statically checked, but generated without Power BI Desktop (Windows only). It has **not** been opened, refreshed or rendered there; no `.pbix` or Power BI screenshots exist yet. Follow [`powerbi/VALIDATION_CHECKLIST.md`](powerbi/VALIDATION_CHECKLIST.md) and add your own screenshots.

## Web dashboard (screenshots)
Real screenshots of `index.html` (**not** Power BI):

![Overview](screenshots/web_dashboard_1_overview.png)
![Segments](screenshots/web_dashboard_2_segments_rfm.png)

## Business KPIs
| KPI | Value |
| --- | --- |
| Customers | 650 |
| Orders | 4,623 |
| Revenue | $697,116 |
| Average order value | $150.79 |
| Orders per customer | 7.11 |
| Repeat purchase rate | 77.38% |
| Yearly retention 2024 to 2025 | 71.89% |

## Key findings
- Champions: 42.0% of customers, 72.0% of revenue.
- 93 at-risk customers hold $57,322 of past revenue.
- 147 one-time customers; only 43% of them ordered again the next year (backtest).
- Cohorts: about 35% return in month 1, then retention levels off.
- Estimated 3-year forward CLV per customer (assumption-based): Champions $3,765 vs At risk $77.

## Business recommendations
1. Reward and protect Champions. 2. Win back at-risk customers, highest value first. 3. Improve second-purchase onboarding. 4. Focus on the first 90 days. 5. Put retention budget where survival probability is high. Details: [`documentation/BUSINESS_ANALYSIS.md`](documentation/BUSINESS_ANALYSIS.md).

## Repository structure
```
customer-segmentation-retention/
├── data/
│   ├── cleaned/
│   │   └── customer_orders_clean.csv
│   └── raw/
│       └── customer_orders_raw.csv
├── documentation/
│   ├── BUSINESS_ANALYSIS.md
│   ├── DATA_CLEANING.md
│   ├── DATA_DICTIONARY.md
│   ├── METHODOLOGY.md
│   └── TEST_REPORT.md
├── excel/
│   └── customer_retention_analysis.xlsx
├── notebooks/
│   └── customer_analysis.ipynb
├── outputs/
│   ├── charts/
│   │   ├── cohort_retention_heatmap.png
│   │   ├── monthly_active_customers.png
│   │   ├── retention_curve.png
│   │   ├── rfm_scatter.png
│   │   └── segments_customers_revenue.png
│   ├── python_results/
│   │   ├── at_risk_high_value_customers.csv
│   │   ├── average_retention_by_month_index.csv
│   │   ├── clv_estimate_by_segment.csv
│   │   ├── cohort_retention_matrix.csv
│   │   ├── customer_rfm.csv
│   │   ├── kpi_summary.csv
│   │   ├── loyalty_by_order_count.csv
│   │   ├── monthly_engagement_trend.csv
│   │   ├── segment_summary.csv
│   │   └── yearly_retention_2024_to_2025.csv
│   ├── sql_results/
│   │   ├── at_risk_high_value_customers.csv
│   │   ├── average_days_between_orders.csv
│   │   ├── average_retention_by_month_index.csv
│   │   ├── clv_estimate_by_segment.csv
│   │   ├── cohort_retention_matrix.csv
│   │   ├── customer_rfm.csv
│   │   ├── kpi_summary.csv
│   │   ├── loyalty_by_order_count.csv
│   │   ├── monthly_engagement_trend.csv
│   │   ├── orders_per_customer_distribution.csv
│   │   ├── region_performance.csv
│   │   ├── revenue_concentration.csv
│   │   ├── row_profile.csv
│   │   ├── segment_summary.csv
│   │   ├── top_20_high_value_customers.csv
│   │   ├── validation_checks.csv
│   │   └── yearly_retention_2024_to_2025.csv
│   ├── cleaning_log.csv
│   ├── crosscheck_sql_vs_python.csv
│   ├── pbip_static_checks.csv
│   └── web_dashboard_tests.csv
├── powerbi/
│   ├── CustomerSegmentationRetention.Report/
│   │   ├── definition/ ...
│   │   ├── StaticResources/ ...
│   │   ├── .platform
│   │   └── definition.pbir
│   ├── CustomerSegmentationRetention.SemanticModel/
│   │   ├── definition/
│   │   │   └── ...
│   │   ├── .platform
│   │   └── definition.pbism
│   ├── .gitignore
│   ├── CustomerSegmentationRetention.pbip
│   ├── README.md
│   └── VALIDATION_CHECKLIST.md
├── python/
│   ├── 01_generate_data.py
│   ├── 02_clean_data.py
│   ├── 03_run_sql_mysql.py
│   ├── 04_analysis.py
│   └── 05_cross_validate.py
├── screenshots/
│   ├── web_dashboard_1_overview.png
│   ├── web_dashboard_2_segments_rfm.png
│   ├── web_dashboard_3_retention_cohorts.png
│   ├── web_dashboard_4_customer_value.png
│   └── web_dashboard_5_findings.png
├── sql/
│   ├── 01_create_schema.sql
│   ├── 02_import_data.sql
│   ├── 03_data_validation.sql
│   ├── 04_kpi_queries.sql
│   └── 05_advanced_analysis.sql
├── .gitignore
├── index.html
├── INTERVIEW_GUIDE.md
├── LICENSE
├── README.md
└── requirements.txt
```

## Installation
`pip install -r requirements.txt`. For SQL, install MySQL 8 + the `mysql` client; set `MYSQL_USER`, `MYSQL_PWD`, `MYSQL_HOST` if needed; the server must allow `local_infile`.

## Reproduction
```
python python/01_generate_data.py
python python/02_clean_data.py
python python/03_run_sql_mysql.py
python python/04_analysis.py
python python/05_cross_validate.py
```
Evidence: [`documentation/TEST_REPORT.md`](documentation/TEST_REPORT.md). Methodology and CLV assumptions: [`documentation/METHODOLOGY.md`](documentation/METHODOLOGY.md). Interview prep: [`INTERVIEW_GUIDE.md`](INTERVIEW_GUIDE.md).

## Live dashboard
After uploading to GitHub, enable **Settings > Pages > Deploy from a branch > main / (root)**; the dashboard is served from `index.html` at the address GitHub shows (typically `https://<your-username>.github.io/<repository-name>/`). No link is given because the repository does not exist yet. You can also double-click `index.html` to open it locally.

## Dataset attribution
Synthetic data from this repository's own code; no third-party data. CC0 1.0 (data), MIT (code).

## AI-assisted development disclosure
Built with the help of an AI assistant (Claude by Anthropic), which generated code, workbooks, Power BI project files and documentation. Results were tested as described in [`documentation/TEST_REPORT.md`](documentation/TEST_REPORT.md), which also lists what could not be verified. The author is responsible for reviewing and understanding the work.
