"""Step 4 - Customer analytics: RFM, segmentation, CLV estimate, retention and cohorts.

Input : data/cleaned/customer_orders_clean.csv
Output: outputs/python_results/*.csv and outputs/charts/*.png

Snapshot date = 2026-01-01 (day after the last order). RFM scores use quintiles (5 = best).
Segment rules (checked in this order): Champions -> At risk -> One-time -> Loyal -> Occasional.
CLV assumptions are documented in documentation/METHODOLOGY.md.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data" / "cleaned" / "customer_orders_clean.csv"
RES = BASE / "outputs" / "python_results"
CHARTS = BASE / "outputs" / "charts"
RES.mkdir(parents=True, exist_ok=True)
CHARTS.mkdir(parents=True, exist_ok=True)
SNAPSHOT = pd.Timestamp("2026-01-01")
NAVY, TEAL, ORANGE, RED, GREY = "#16394a", "#118a7e", "#e08a2e", "#c0392b", "#8a9ba5"
SEG_COLORS = {"Champions": TEAL, "Loyal": NAVY, "Occasional": ORANGE, "At risk": RED, "One-time": GREY}
sns.set_theme(style="whitegrid", font="DejaVu Sans")
plt.rcParams.update({"axes.titleweight": "bold", "axes.titlesize": 13, "figure.dpi": 110})
usd = mtick.FuncFormatter(lambda v, _: f"${v:,.0f}")


def ntile(sorted_index_series, k=5):
    """SQL-style NTILE for an already sorted order (first n % k buckets get one extra row)."""
    n = len(sorted_index_series)
    base, extra = divmod(n, k)
    out, pos = [], 0
    for bucket in range(1, k + 1):
        size = base + (1 if bucket <= extra else 0)
        out += [bucket] * size
    return pd.Series(out, index=sorted_index_series)


def segment_of(rec, freq, mon):
    if rec <= 90 and freq >= 5 and mon >= 500:
        return "Champions"
    if rec > 180 and freq >= 2:
        return "At risk"
    if freq == 1:
        return "One-time"
    if rec <= 90 and freq >= 2:
        return "Loyal"
    return "Occasional"


def customer_table(orders, snapshot):
    g = orders.groupby("customer_id").agg(region=("region", "min"), first_order=("order_date", "min"),
                                          last_order=("order_date", "max"), frequency=("order_id", "count"),
                                          monetary=("order_value", "sum")).reset_index()
    g["monetary"] = g["monetary"].round(2)
    g["recency_days"] = (snapshot - g["last_order"]).dt.days
    g["segment"] = [segment_of(r, f, m) for r, f, m in zip(g.recency_days, g.frequency, g.monetary)]
    return g


def main():
    orders = pd.read_csv(DATA, parse_dates=["order_date"])
    cust = customer_table(orders, SNAPSHOT)

    # ---- RFM quintile scores (same ordering as the SQL view: ties broken by customer_id) ----
    for col, asc, name in [("recency_days", False, "r_score"), ("frequency", True, "f_score"), ("monetary", True, "m_score")]:
        order = cust.sort_values([col, "customer_id"], ascending=[asc, True]).index
        cust[name] = ntile(order).reindex(cust.index)
    cust["rfm_code"] = cust.r_score.astype(str) + cust.f_score.astype(str) + cust.m_score.astype(str)
    cust.sort_values("customer_id").to_csv(RES / "customer_rfm.csv", index=False)

    # ---- KPIs ----
    per_cust = orders.groupby("customer_id").size()
    kpis = pd.DataFrame([{"orders": len(orders), "customers": len(per_cust),
                          "repeat_customers": int((per_cust >= 2).sum()),
                          "repeat_rate_pct": round(100 * (per_cust >= 2).mean(), 2),
                          "revenue": round(orders.order_value.sum(), 2), "aov": round(orders.order_value.mean(), 2),
                          "orders_per_customer": round(per_cust.mean(), 2)}])
    kpis.to_csv(RES / "kpi_summary.csv", index=False)

    # ---- segment summary ----
    seg = cust.groupby("segment").agg(customers=("customer_id", "count"), revenue=("monetary", "sum"),
                                      avg_recency_days=("recency_days", "mean"), avg_orders=("frequency", "mean"),
                                      avg_revenue_per_customer=("monetary", "mean")).reset_index()
    seg["customer_share_pct"] = (100 * seg.customers / seg.customers.sum()).round(2)
    seg["revenue_share_pct"] = (100 * seg.revenue / seg.revenue.sum()).round(2)
    seg = seg.round({"revenue": 2, "avg_recency_days": 1, "avg_orders": 2, "avg_revenue_per_customer": 2})
    seg = seg.sort_values("revenue", ascending=False)
    seg.to_csv(RES / "segment_summary.csv", index=False)

    # ---- CLV estimate with out-of-time backtest ----
    snap = pd.Timestamp("2025-01-01")
    before = orders[orders.order_date < snap]
    bt = customer_table(before, snap)
    active_2025 = set(orders[orders.order_date >= snap].customer_id)
    bt["ordered_2025"] = bt.customer_id.isin(active_2025)
    backtest = bt.groupby("segment").agg(backtest_customers=("customer_id", "count"),
                                         survival_probability=("ordered_2025", "mean")).reset_index()
    cust["tenure_years"] = np.maximum((SNAPSHOT - cust.first_order).dt.days / 365, 1)
    cust["annual_orders"] = cust.frequency / cust.tenure_years
    g = cust.groupby("segment").agg(customers=("customer_id", "count"), revenue=("monetary", "sum"),
                                    orders=("frequency", "sum"), annual_orders=("annual_orders", "mean"),
                                    historical_value_per_customer=("monetary", "mean")).reset_index()
    g["aov"] = g.revenue / g.orders
    clv = g.merge(backtest, on="segment")
    p = clv.survival_probability
    clv["est_3yr_future_clv"] = clv.aov * clv.annual_orders * (p + p ** 2 + p ** 3)
    clv = clv[["segment", "customers", "historical_value_per_customer", "aov", "annual_orders",
               "backtest_customers", "survival_probability", "est_3yr_future_clv"]]
    clv.round({"historical_value_per_customer": 2, "aov": 2, "annual_orders": 2, "survival_probability": 3,
               "est_3yr_future_clv": 2}).sort_values("est_3yr_future_clv", ascending=False) \
        .to_csv(RES / "clv_estimate_by_segment.csv", index=False)

    # ---- cohort retention (complete matrix, zeros included) ----
    orders["cohort"] = orders.groupby("customer_id").order_date.transform("min").dt.to_period("M")
    orders["period"] = orders.order_date.dt.to_period("M")
    orders["month_index"] = (orders.period - orders.cohort).apply(lambda x: x.n)
    sizes = orders.groupby("cohort").customer_id.nunique()
    act = orders.groupby(["cohort", "month_index"]).customer_id.nunique()
    rows = []
    for cohort, size in sizes.items():
        for idx in range((pd.Period("2025-12", "M") - cohort).n + 1):
            a = int(act.get((cohort, idx), 0))
            rows.append({"cohort": str(cohort), "month_index": idx, "active_customers": a,
                         "cohort_size": int(size), "retention_pct": round(100 * a / size, 2)})
    cohort = pd.DataFrame(rows)
    cohort.to_csv(RES / "cohort_retention_matrix.csv", index=False)
    avg = cohort[cohort.month_index.isin([0, 1, 2, 3, 6, 9, 12, 18])].groupby("month_index").agg(
        customers_observable=("cohort_size", "sum"), active_customers=("active_customers", "sum")).reset_index()
    avg["weighted_retention_pct"] = (100 * avg.active_customers / avg.customers_observable).round(2)
    avg.to_csv(RES / "average_retention_by_month_index.csv", index=False)

    # ---- engagement, loyalty, yearly retention ----
    first = orders.groupby("customer_id").period.min().rename("cohort_month")
    m = orders.merge(first, on="customer_id")
    monthly = m.groupby("period").agg(active_customers=("customer_id", "nunique"), orders=("order_id", "count"),
                                      revenue=("order_value", "sum")).reset_index()
    monthly["new_customers"] = monthly.period.map(first.value_counts())
    monthly["new_customers"] = monthly.new_customers.fillna(0).astype(int)
    monthly["returning_customers"] = monthly.active_customers - monthly.new_customers
    monthly["orders_per_active_customer"] = (monthly.orders / monthly.active_customers).round(2)
    monthly["month"] = monthly.period.astype(str)
    monthly["revenue"] = monthly.revenue.round(2)
    monthly[["month", "active_customers", "new_customers", "returning_customers", "orders", "revenue",
             "orders_per_active_customer"]].to_csv(RES / "monthly_engagement_trend.csv", index=False)

    bands = pd.cut(cust.frequency, [0, 1, 3, 6, 999], labels=["1 order", "2-3 orders", "4-6 orders", "7+ orders"])
    loyalty = cust.groupby(bands, observed=True).agg(customers=("customer_id", "count"), revenue=("monetary", "sum"),
                                                    avg_revenue_per_customer=("monetary", "mean"),
                                                    active_last_90d_pct=("recency_days", lambda s: 100 * (s <= 90).mean()))
    loyalty.round(2).reset_index(names="loyalty_band").to_csv(RES / "loyalty_by_order_count.csv", index=False)

    y24 = set(orders[orders.order_date < "2025-01-01"].customer_id)
    y25 = set(orders[orders.order_date >= "2025-01-01"].customer_id)
    pd.DataFrame([{"customers_2024": len(y24), "also_active_2025": len(y24 & y25),
                   "retention_pct": round(100 * len(y24 & y25) / len(y24), 2)}]).to_csv(
        RES / "yearly_retention_2024_to_2025.csv", index=False)
    cust[cust.segment == "At risk"].sort_values("monetary", ascending=False).head(20)[
        ["customer_id", "region", "frequency", "monetary", "recency_days", "last_order"]
    ].to_csv(RES / "at_risk_high_value_customers.csv", index=False)

    # ---------- charts ----------
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    s = seg.sort_values("customers", ascending=False)
    axes[0].bar(s.segment, s.customers, color=[SEG_COLORS[x] for x in s.segment]); axes[0].set_title("Customers by segment")
    axes[1].bar(s.segment, s.revenue_share_pct, color=[SEG_COLORS[x] for x in s.segment]); axes[1].set_title("Revenue share by segment (%)")
    for a in axes:
        a.set_xlabel("")
    fig.tight_layout(); fig.savefig(CHARTS / "segments_customers_revenue.png"); plt.close(fig)

    piv = cohort.pivot(index="cohort", columns="month_index", values="retention_pct")
    fig, ax = plt.subplots(figsize=(11, 6.5))
    sns.heatmap(piv, cmap="YlGnBu", ax=ax, vmin=0, vmax=60, cbar_kws={"label": "Retention %"})
    ax.set_title("Monthly cohort retention (% of cohort ordering in month N)"); ax.set_xlabel("Months since first order"); ax.set_ylabel("")
    fig.tight_layout(); fig.savefig(CHARTS / "cohort_retention_heatmap.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.5, 4))
    ax.plot(avg.month_index, avg.weighted_retention_pct, marker="o", color=TEAL)
    ax.set_title("Average retention curve (weighted by cohort size)"); ax.set_xlabel("Months since first order"); ax.set_ylabel("%")
    fig.tight_layout(); fig.savefig(CHARTS / "retention_curve.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar(monthly.month, monthly.new_customers, color=ORANGE, label="New")
    ax.bar(monthly.month, monthly.returning_customers, bottom=monthly.new_customers, color=TEAL, label="Returning")
    ax.set_xticks(range(0, len(monthly), 3)); ax.set_xticklabels(monthly.month[::3], rotation=45, ha="right")
    ax.set_title("Monthly active customers: new vs returning"); ax.legend()
    fig.tight_layout(); fig.savefig(CHARTS / "monthly_active_customers.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.5, 5))
    for sname, sub in cust.groupby("segment"):
        ax.scatter(sub.frequency, sub.monetary, s=14, alpha=.7, label=sname, color=SEG_COLORS[sname])
    ax.yaxis.set_major_formatter(usd); ax.set_xlabel("Orders (frequency)"); ax.set_ylabel("Revenue (monetary)")
    ax.set_title("Customers by frequency and monetary value"); ax.legend()
    fig.tight_layout(); fig.savefig(CHARTS / "rfm_scatter.png"); plt.close(fig)

    print(kpis.T.to_string(header=False)); print(seg.to_string(index=False)); print(clv.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
