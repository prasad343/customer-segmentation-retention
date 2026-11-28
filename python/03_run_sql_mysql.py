"""Step 3 - Build the MySQL database, import the cleaned CSV and run every SQL query.

Requires the `mysql` command-line client and a running MySQL 8 server.
Credentials come from environment variables (nothing is hard-coded):
    MYSQL_USER (default: root)   MYSQL_PWD (default: empty)   MYSQL_HOST (default: localhost)

Run from the repository root:   python python/03_run_sql_mysql.py
Query results are saved to outputs/sql_results/<query_name>.csv
"""
import csv
import io
import os
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
SQL = BASE / "sql"
OUT = BASE / "outputs" / "sql_results"
CMD = ["mysql", "--local-infile=1", "-h", os.environ.get("MYSQL_HOST", "localhost"),
       "-u", os.environ.get("MYSQL_USER", "root")]


def run(sql_text, batch=False):
    args = CMD + (["--batch"] if batch else [])
    p = subprocess.run(args, input=sql_text, text=True, capture_output=True, cwd=BASE)
    if p.returncode != 0:
        sys.exit(f"SQL ERROR:\n{p.stderr}\n--- statement ---\n{sql_text[:600]}")
    return p.stdout


def blocks(path):
    text = path.read_text(encoding="utf-8")
    use = next(l for l in text.splitlines() if l.upper().startswith("USE "))
    for part in text.split("-- name:")[1:]:
        name, body = part.split("\n", 1)
        yield name.strip(), use + "\n" + body


def main():
    run((SQL / "01_create_schema.sql").read_text())
    run((SQL / "02_import_data.sql").read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    for f in ["03_data_validation.sql", "04_kpi_queries.sql", "05_advanced_analysis.sql"]:
        for name, sql in blocks(SQL / f):
            rows = list(csv.reader(io.StringIO(run(sql, batch=True)), delimiter="\t"))
            with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as fh:
                csv.writer(fh).writerows(rows)
            print(f"{f:26s} {name:38s} {max(len(rows) - 1, 0):4d} rows")
    bad = list(csv.reader((OUT / "validation_checks.csv").open()))[1:]
    failed = [r for r in bad if r[1] != "0"]
    print("VALIDATION:", "all checks passed" if not failed else f"FAILED {failed}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
