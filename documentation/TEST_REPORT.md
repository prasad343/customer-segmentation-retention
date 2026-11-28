# Test and Validation Report

Everything below was actually executed while building this project. Items that could **not** be verified are listed separately and are **not** marked as passed.

## 1. Summary

| Area | Result | Evidence |
| --- | --- | --- |
| Datasets (raw -> cleaned) | PASS | `outputs/cleaning_log.csv`; cleaning script asserts uniqueness, no nulls, valid ranges |
| SQL (schema, import, 17 queries) | PASS on MariaDB 10.11.14 | `outputs/sql_results/` (8 validation checks, all 0 failures) |
| Python scripts (01 to 05) | PASS | executed end to end; see section 4 |
| Jupyter notebook | PASS | 12 code cells executed, 0 errors |
| SQL vs Python cross-check | PASS (9/9 tables) | `outputs/crosscheck_sql_vs_python.csv` |
| Excel workbook | PASS | 35,708 formulas recalculated, 0 errors; 650/650 RFM codes and segments equal SQL; 294/294 cohort cells equal SQL |
| Web dashboard (`index.html`) | PASS (9/9 checks) | real Chromium via Playwright; `outputs/web_dashboard_tests.csv`; screenshots in `screenshots/` |
| Power BI project (PBIP) - JSON schema validity | PASS | 56 JSON files validated against Microsoft's official schemas |
| Power BI project - static consistency | PASS (9/9) | `outputs/pbip_static_checks.csv` |
| Power BI project - opened/refreshed/rendered in Power BI Desktop | **NOT VERIFIED** | Desktop is Windows-only; see section 8 |
| DAX measures executed | **NOT VERIFIED** | expected values to compare are in `powerbi/VALIDATION_CHECKLIST.md` |
| `.pbix` file | **NOT PRODUCED** | cannot be generated without Power BI Desktop |

## 2. Data cleaning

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

Validation assertions in `python/02_clean_data.py` (the script fails loudly if any is violated) and the cleaned file was compared to the originally generated data: **identical** (so all verified metrics are unchanged).

## 3. SQL validation (MariaDB 10.11.14, run through `python/03_run_sql_mysql.py`)

`failed_rows` must be 0 for every check.

| check_name | failed_rows |
| --- | --- |
| row_count_is_4623 | 0 |
| duplicate_order_id | 0 |
| customer_count_is_650 | 0 |
| month_not_matching_date | 0 |
| customers_with_multiple_regions | 0 |
| non_positive_order_value | 0 |
| dates_outside_2024_2025 | 0 |
| customers_missing_from_rfm_view | 0 |

## 4. Python and notebook

Executed in order: `01_generate_data.py`, `02_clean_data.py`, `03_run_sql_mysql.py`, `04_analysis.py`, `05_cross_validate.py`. The notebook was executed with `jupyter nbconvert --execute`; it contains 12 code cells and 0 error outputs.

## 5. SQL vs Python cross-check

Each table below was computed twice, independently (MySQL query vs pandas), and compared (numbers within 0.011, text exactly).

| table | rows | status | detail |
| --- | --- | --- | --- |
| kpi_summary | 1 | PASS | 7 columns compared |
| segment_summary | 5 | PASS | 8 columns compared |
| clv_estimate_by_segment | 5 | PASS | 8 columns compared |
| customer_rfm | 650 | PASS | 12 columns compared |
| cohort_retention_matrix | 294 | PASS | 5 columns compared |
| average_retention_by_month_index | 8 | PASS | 4 columns compared |
| monthly_engagement_trend | 24 | PASS | 7 columns compared |
| loyalty_by_order_count | 4 | PASS | 5 columns compared |
| yearly_retention_2024_to_2025 | 1 | PASS | 3 columns compared |

## 6. Excel

`excel/customer_retention_analysis.xlsx` (15 sheets) recalculated with LibreOffice: **35,708 formulas, 0 errors**. Verified by script:
- KPI Summary: all 12 reconciled KPIs show Status = OK (including average days between orders and yearly retention).
- `Customers` sheet: RFM scores, codes and segments computed by formulas equal the SQL view for **all 650 customers**.
- Segment Analysis and CLV Estimate (backtest survival probability, est. CLV) equal SQL (Status OK).
- Cohort Retention matrix: **294 of 294** observable cells equal the SQL matrix; weighted retention curve equals SQL.
- Assumption cells (thresholds, snapshot dates) drive every sheet; 4 PivotTables on `Customers` and `Cleaned Data`; data validation, conditional formatting and 6 native charts present.
Not verified: opening in desktop Microsoft Excel (pivots were generated through LibreOffice and refresh on open), pivot *charts* (not created), XLOOKUP (not used because it cannot be tested here). The workbook is large (about 35k formulas); recalculation takes a few seconds to a minute.

## 7. Web dashboard (HTML)

Tested in headless Chromium (Playwright). KPI values were read from the rendered page and compared with pandas/SQL, unfiltered and under filters.

| check | status | detail |
| --- | --- | --- |
| tab renders: Overview | PASS | nan |
| tab renders: Segments & RFM | PASS | nan |
| tab renders: Retention & Cohorts | PASS | nan |
| tab renders: Customer value | PASS | nan |
| tab renders: Findings | PASS | nan |
| unfiltered KPIs equal pandas/SQL | PASS | {'Active customers': '650', 'Orders': '4,623', 'Revenue': '$697,116', 'Avg order value': '$150.79', 'Repeat purchase rate': '77.38%', 'Yearly retention 2024 to 2025': '71.89%'} |
| Region=West + Segment=Champions KPIs equal pandas | PASS | {'Active customers': '73', 'Orders': '789', 'Revenue': '$125,372', 'Avg order value': '$158.90', 'Repeat purchase rate': '100.00%', 'Yearly retention 2024 to 2025': '100.00%'} expected {'act': 73, 'orders': 789, 'rev': np.float64(125372.2), 'aov': np.float64(158.9001267427123), 'rep': np.float64(100.0), 'ret': 100.0} |
| retention curve equals SQL weighted retention | PASS | web [100, 35.23, 36.62, 32.92, 29.58, 32.46, 24.63, 27.27] vs SQL [100.0, 35.23, 36.62, 32.92, 29.58, 32.46, 24.63, 27.27] |
| no JavaScript console errors | PASS | nan |

## 8. Power BI

**What was verified**

- Every JSON file of the report (`definition.pbir`, `.pbip`, `.pbism`, `report.json`, pages, visuals, `.platform`) validates against Microsoft's published schemas (56 files, 0 problems).
- Static consistency script (`outputs/pbip_static_checks.csv`):

| check | status | detail |
| --- | --- | --- |
| relationship columns exist | PASS | 4 relationships |
| sortByColumn targets exist | PASS | 1 sort columns |
| DAX references resolve to measures/columns | PASS | 23 measures checked |
| visual field bindings exist in model | PASS | 43 visuals |
| visual names unique per page | PASS | [] |
| pages.json lists every page folder | PASS | 5 pages |
| embedded data Src_Orders equals CSV | PASS | 4623 rows x 5 columns |
| embedded data Src_Customers equals CSV | PASS | 650 rows x 12 columns |
| embedded data Src_Cohort equals CSV | PASS | 294 rows x 5 columns |

**What could NOT be verified (honest disclosure)**

- The project was **not opened in Power BI Desktop**. Desktop runs only on Windows, so a refresh, a render check of every visual, slicer/interaction testing and screenshots were **not possible**.
- The TMDL semantic model was written by hand following Microsoft's documented syntax. It was **not loaded by the Tabular Object Model**. (Microsoft's Linux modeling tool exists but requires accepting a license (EULA) that only you should accept, so it was not used.)
- DAX measures were **not executed**. Their expected values (calculated independently in pandas) are in `powerbi/VALIDATION_CHECKLIST.md`.
- No `.pbix` was created. Open the `.pbip` in Power BI Desktop and use File > Save as to create one.
- Expect to possibly fix small things when you first open it. If Desktop reports an error, the message normally names the file and line; the model and report are plain text, so fixes are quick.

## 9. Other things not verified

- SQL was tested on **MariaDB 10.11**, not Oracle MySQL 8. The scripts use only syntax shared by both (CTEs, window functions, recursive CTE, `LOAD DATA LOCAL INFILE`), but run them once on MySQL 8 to be sure.
- The Excel PivotTables have not been opened in desktop Microsoft Excel; pivot charts were not created.
- CLV is a documented estimate; some backtest groups are small (see `documentation/METHODOLOGY.md`).
- GitHub Pages hosting was not tested (the file is a single self-contained `index.html`, and works when opened directly from disk).
- No repository URL or live-dashboard link exists yet, so none appears in the README.
