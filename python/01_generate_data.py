"""Step 1 - Generate the synthetic customer-order dataset and a deliberately "dirty" raw extract.

Output: data/raw/customer_orders_raw.csv

Synthetic data (fixed seed): 650 fictional customers placing 4,623 orders from 2024-01 to 2025-12.
Customers follow four hidden behaviour groups (regular, occasional, one-time, inactive).
Injected defects (all recoverable): duplicates, whitespace/case in region, text-formatted order value,
mixed date formats, blank month, blank region (recovered from the customer's other orders).
"""
from pathlib import Path
import csv
import random
from datetime import date, timedelta

BASE = Path(__file__).resolve().parents[1]
COLUMNS = ["order_id", "customer_id", "order_date", "month", "region", "order_value"]


def generate_clean_rows():
    r = random.Random(701)
    rows = []
    start, end = date(2024, 1, 1), date(2025, 12, 31)
    order = 0
    for i in range(1, 651):
        first = start + timedelta(days=r.randrange(610))
        region = r.choice(["East", "West", "Central", "South"])
        group = r.choices(["regular", "occasional", "one-time", "inactive"], [.28, .35, .23, .14])[0]
        dates = [first]
        gap = {"regular": 30, "occasional": 95, "one-time": 10000, "inactive": 55}[group]
        limit = min(end, first + timedelta(days=170)) if group == "inactive" else end
        while True:
            d = dates[-1] + timedelta(days=max(7, int(r.expovariate(1 / gap))))
            if d > limit or len(dates) >= 24:
                break
            dates.append(d)
        for d in dates:
            order += 1
            amount = round(r.uniform(25, 220) * {"regular": 1.4, "occasional": 1, "one-time": .7, "inactive": 1}[group], 2)
            rows.append(dict(order_id=f"O{order:05d}", customer_id=f"C{i:04d}", order_date=d.isoformat(),
                             month=d.strftime("%Y-%m"), region=region, order_value=amount))
    return sorted(rows, key=lambda x: (x["order_date"], x["order_id"]))


def make_dirty(rows, seed=13):
    rnd = random.Random(seed)
    raw = [dict(r) for r in rows]
    order = list(range(len(raw)))
    rnd.shuffle(order)

    def take(n):
        return [order.pop() for _ in range(n)]

    for i in take(70):                      # region case / whitespace
        raw[i]["region"] = rnd.choice([str.upper, str.lower, lambda s: f"  {s} "])(raw[i]["region"])
    for i in take(90):                      # mixed date format
        y, m, d = raw[i]["order_date"].split("-")
        raw[i]["order_date"] = date(int(y), int(m), int(d)).strftime("%d-%b-%Y")
    for i in take(80):                      # order value as text
        raw[i]["order_value"] = f"${raw[i]['order_value']:,.2f}"
    for i in take(60):                      # missing month
        raw[i]["month"] = ""
    by_customer = {}                        # missing region, only for customers with 2+ orders
    for i, r in enumerate(raw):             # and at most one blanked order per customer, so the
        by_customer.setdefault(r["customer_id"], []).append(i)   # region stays recoverable
    repeat_customers = [ix for ix in by_customer.values() if len(ix) > 1]
    rnd.shuffle(repeat_customers)
    for ix in repeat_customers[:50]:
        raw[ix[0]]["region"] = ""
    raw.extend(dict(raw[rnd.randrange(len(raw))]) for _ in range(40))   # exact duplicates
    rnd.shuffle(raw)
    return raw


def main():
    clean = generate_clean_rows()
    raw = make_dirty(clean)
    out = BASE / "data" / "raw" / "customer_orders_raw.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(raw)
    print(f"Wrote {len(raw)} raw rows -> {out.relative_to(BASE)} (clean source rows: {len(clean)})")


if __name__ == "__main__":
    main()
