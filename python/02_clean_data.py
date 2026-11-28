"""Step 2 - Clean the raw customer-order extract.

Input : data/raw/customer_orders_raw.csv
Output: data/cleaned/customer_orders_clean.csv, outputs/cleaning_log.csv

Rules: trim/standardise region text; parse mixed date formats; convert order_value text to numbers;
rebuild blank month from order_date; fill blank region from the same customer's other orders
(each customer has exactly one region); drop exact duplicate rows; validate.
"""
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw" / "customer_orders_raw.csv"
CLEAN = BASE / "data" / "cleaned" / "customer_orders_clean.csv"
LOG = BASE / "outputs" / "cleaning_log.csv"


def main():
    df = pd.read_csv(RAW, dtype=str, keep_default_na=False)
    log = [("raw rows loaded", len(df))]

    before = df["region"].copy()
    df["region"] = df["region"].str.strip().str.title()
    log.append(("region text standardised", int(((before != df["region"]) & (df["region"] != "")).sum())))

    iso = pd.to_datetime(df["order_date"], format="%Y-%m-%d", errors="coerce")
    parsed = iso.fillna(pd.to_datetime(df["order_date"], format="%d-%b-%Y", errors="coerce"))
    assert parsed.notna().all(), "Unparseable dates found"
    log.append(("dates converted from DD-Mon-YYYY", int(iso.isna().sum())))
    df["order_date"] = parsed.dt.strftime("%Y-%m-%d")

    log.append(("order value text converted", int(df["order_value"].str.contains(r"[$,]").sum())))
    df["order_value"] = pd.to_numeric(df["order_value"].str.replace(r"[$,\s]", "", regex=True))

    log.append(("missing month rebuilt", int((df["month"].str.strip() == "").sum())))
    df["month"] = parsed.dt.strftime("%Y-%m")

    miss = df["region"] == ""
    log.append(("missing region filled from customer's other orders", int(miss.sum())))
    known = df[~miss].drop_duplicates("customer_id").set_index("customer_id")["region"]
    df.loc[miss, "region"] = df.loc[miss, "customer_id"].map(known)

    before = len(df)
    df = df.drop_duplicates()
    log.append(("exact duplicate rows removed", before - len(df)))

    assert df["order_id"].is_unique
    assert df.notna().all().all() and (df["region"] != "").all()
    assert (df["order_value"] > 0).all()
    assert df.groupby("customer_id")["region"].nunique().max() == 1
    assert df["order_date"].max() <= "2025-12-31"

    df = df.sort_values(["order_date", "order_id"]).reset_index(drop=True)
    CLEAN.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN, index=False)
    log.append(("clean rows written", len(df)))
    pd.DataFrame(log, columns=["step", "rows_affected"]).to_csv(LOG, index=False)
    print(pd.DataFrame(log, columns=["step", "rows_affected"]).to_string(index=False))


if __name__ == "__main__":
    main()
