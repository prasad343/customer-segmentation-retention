"""Step 5 - Cross-validate SQL (MySQL) results against the independent pandas results.

Reads outputs/sql_results/<table>.csv and outputs/python_results/<table>.csv, compares every shared column
(numbers within a 0.011 tolerance, text exactly) and writes outputs/crosscheck_sql_vs_python.csv.
Exit code 1 if anything differs.
"""
from pathlib import Path
import sys
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
SQL, PY = BASE / "outputs" / "sql_results", BASE / "outputs" / "python_results"
# table name -> key columns used to align rows (empty list = single-row table)
TABLES = {'kpi_summary': [], 'segment_summary': ['segment'], 'clv_estimate_by_segment': ['segment'], 'customer_rfm': ['customer_id'], 'cohort_retention_matrix': ['cohort', 'month_index'], 'average_retention_by_month_index': ['month_index'], 'monthly_engagement_trend': ['month'], 'loyalty_by_order_count': ['loyalty_band'], 'yearly_retention_2024_to_2025': []}
TOL = 0.011


def compare(name, keys):
    a, b = pd.read_csv(SQL / f"{name}.csv"), pd.read_csv(PY / f"{name}.csv")
    cols = [c for c in a.columns if c in b.columns]
    if keys:
        a, b = a.sort_values(keys).reset_index(drop=True), b.sort_values(keys).reset_index(drop=True)
    if len(a) != len(b):
        return "FAIL", f"row count SQL={len(a)} Python={len(b)}", len(a)
    bad = []
    for c in cols:
        if pd.api.types.is_numeric_dtype(a[c]) and pd.api.types.is_numeric_dtype(b[c]):
            diff = (a[c].astype(float) - b[c].astype(float)).abs().max()
            if diff > TOL:
                bad.append(f"{c} (max diff {diff:.4f})")
        elif not a[c].astype(str).str.strip().equals(b[c].astype(str).str.strip()):
            bad.append(c)
    return ("PASS", f"{len(cols)} columns compared", len(a)) if not bad else ("FAIL", "; ".join(bad), len(a))


def main():
    rows = []
    for name, keys in TABLES.items():
        status, detail, n = compare(name, keys)
        rows.append({"table": name, "rows": n, "status": status, "detail": detail})
        print(f"{status}  {name:40s} {n:4d} rows  {detail}")
    pd.DataFrame(rows).to_csv(BASE / "outputs" / "crosscheck_sql_vs_python.csv", index=False)
    sys.exit(0 if all(r["status"] == "PASS" for r in rows) else 1)


if __name__ == "__main__":
    main()
