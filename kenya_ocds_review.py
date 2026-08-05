"""
Kenya OCDS Procurement Review
=============================
Downloads one year (2024) of Kenya's public procurement data, published to the
Open Contracting Data Standard (OCDS) by the Public Procurement Regulatory
Authority (PPRA) via the Open Contracting Partnership registry, and produces a
short red-flag / data-quality review with three charts.

Data source: https://data.open-contracting.org/en/publication/147  (CC-BY)
Author: Brian Kisala
Run:    pip install -r requirements.txt  &&  python kenya_ocds_review.py
"""
import os, gzip, json
import requests
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA_URL  = "https://data.open-contracting.org/en/publication/147/download?name=2024.jsonl.gz"
DATA_FILE = "2024.jsonl.gz"
ACCENT    = "#1f2a44"


def download():
    """Fetch the 2024 OCDS release once; skip if already present."""
    if os.path.exists(DATA_FILE):
        print("data already present:", DATA_FILE)
        return
    print("downloading Kenya 2024 OCDS data ...")
    r = requests.get(DATA_URL, stream=True, timeout=180)
    r.raise_for_status()
    with open(DATA_FILE, "wb") as f:
        for chunk in r.iter_content(1 << 16):
            f.write(chunk)
    print("saved", DATA_FILE, os.path.getsize(DATA_FILE), "bytes")


def load():
    """Flatten the compiled releases to one row per award, and track data-quality gaps."""
    rows = []
    dq = {"records": 0, "no_award": 0, "bad_dates": 0}
    with gzip.open(DATA_FILE, "rt", encoding="utf-8") as f:
        for line in f:
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            dq["records"] += 1
            tender = r.get("tender") or {}
            tp = tender.get("tenderPeriod") or {}
            # data-quality flag: a tender that starts after it ends
            if tp.get("startDate") and tp.get("endDate") and tp["startDate"] > tp["endDate"]:
                dq["bad_dates"] += 1
            parties = r.get("parties") or []
            n_bidders = sum(1 for p in parties if set(p.get("roles") or []) & {"supplier", "tenderer"})
            awards = r.get("awards") or []
            if not awards:
                dq["no_award"] += 1
            for a in awards:
                val = a.get("value") or {}
                amt = val.get("amount")
                sup = (a.get("suppliers") or [{}])[0].get("name")
                rows.append({
                    "date": r.get("date"),
                    "buyer": (r.get("buyer") or {}).get("name"),
                    "method": tender.get("procurementMethod"),
                    "amount": amt if isinstance(amt, (int, float)) else None,
                    "currency": val.get("currency"),
                    "supplier": sup.strip() if isinstance(sup, str) else None,
                    "n_bidders": n_bidders,
                })
    return pd.DataFrame(rows), dq


def chart(fig, name):
    fig.tight_layout()
    fig.savefig(name, bbox_inches="tight")
    plt.close(fig)


def main():
    download()
    df, dq = load()
    df["dt"] = pd.to_datetime(df["date"], utc=True, errors="coerce")
    kes = df[(df["currency"] == "KES") & (df["amount"] > 0) & (df["amount"] < 1e12)].copy()

    # --- headline numbers ---
    total = kes["amount"].sum()
    sup = kes.groupby("supplier")["amount"].sum().sort_values(ascending=False)
    print(f"records: {dq['records']:,} | awards: {len(df):,} | KES-priced: {len(kes):,}")
    print(f"total awarded value:      KES {total:,.0f}")
    print(f"top-10 supplier share:    {sup.head(10).sum() / total * 100:.1f}%")
    print(f"single bidder or fewer:   {(df['n_bidders'] <= 1).mean() * 100:.1f}%")
    print(f"processes with no award:  {dq['no_award'] / dq['records'] * 100:.1f}%")
    print(f"tender dates reversed:    {dq['bad_dates'] / dq['records'] * 100:.1f}%")

    plt.rcParams.update({"font.size": 10, "axes.grid": True, "grid.color": "#eef1f5", "figure.dpi": 150})

    # 1) procurement method
    m = df["method"].fillna("(not stated)").value_counts().head(8)[::-1]
    fig, ax = plt.subplots(figsize=(6.5, 3.2))
    ax.barh(m.index, m.values, color=ACCENT)
    ax.set_title("Awards by procurement method, Kenya 2024")
    ax.set_xlabel("number of awards")
    chart(fig, "chart1_method.png")

    # 2) value by month
    monthly = kes.groupby(kes["dt"].dt.month)["amount"].sum() / 1e9
    fig, ax = plt.subplots(figsize=(6.5, 3.0))
    ax.bar(monthly.index, monthly.values, color=ACCENT)
    ax.set_title("Awarded value by month, Kenya 2024")
    ax.set_ylabel("KES billions")
    ax.set_xlabel("month")
    chart(fig, "chart2_month.png")

    # 3) top suppliers
    top = sup.head(10)[::-1]
    labels = [(s[:34] + "...") if isinstance(s, str) and len(s) > 36 else str(s) for s in top.index]
    fig, ax = plt.subplots(figsize=(6.5, 3.4))
    ax.barh(labels, top.values / 1e9, color=ACCENT)
    ax.set_title("Top 10 suppliers by awarded value, Kenya 2024")
    ax.set_xlabel("KES billions")
    chart(fig, "chart3_suppliers.png")

    print("charts written: chart1_method.png, chart2_month.png, chart3_suppliers.png")


if __name__ == "__main__":
    main()
