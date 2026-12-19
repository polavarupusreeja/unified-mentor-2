"""
Exploratory Data Analysis & Visualization Module for Afficionado Coffee Roasters.

Generates publication-quality Matplotlib/Seaborn charts in outputs/charts/
and computes verified EDA summary statistics in outputs/reports/eda_summary.md.
"""

from pathlib import Path
from typing import Dict, Any
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams["figure.dpi"] = 140
plt.rcParams["axes.titlesize"] = 13
plt.rcParams["axes.titleweight"] = "bold"


def compute_eda_metrics(df: pd.DataFrame) -> Dict[str, Any]:
    """Compute all non-date-dependent EDA metrics from the cleaned dataset."""
    general = {
        "total_transactions": int(len(df)),
        "total_revenue": round(float(df["Revenue"].sum()), 2),
        "total_quantity": int(df["transaction_qty"].sum()),
        "avg_transaction_value": round(float(df["Revenue"].mean()), 2),
        "num_stores": int(df["store_location"].nunique()),
        "num_categories": int(df["product_category"].nunique()),
        "num_unique_products": int(df["product_detail"].nunique()),
    }

    hourly = (
        df.groupby("transaction_hour")
        .agg(
            transactions=("transaction_id", "count"),
            quantity=("transaction_qty", "sum"),
            revenue=("Revenue", "sum"),
        )
        .reset_index()
    )

    time_of_day = (
        df.groupby("time_of_day")
        .agg(
            transactions=("transaction_id", "count"),
            quantity=("transaction_qty", "sum"),
            revenue=("Revenue", "sum"),
        )
        .sort_values("revenue", ascending=False)
        .reset_index()
    )

    stores = (
        df.groupby(["store_id", "store_location"])
        .agg(
            transactions=("transaction_id", "count"),
            quantity=("transaction_qty", "sum"),
            revenue=("Revenue", "sum"),
            avg_transaction_value=("Revenue", "mean"),
        )
        .reset_index()
        .sort_values("revenue", ascending=False)
    )

    # Peak hour per store (by transactions and by revenue)
    store_hour = (
        df.groupby(["store_location", "transaction_hour"])
        .agg(transactions=("transaction_id", "count"), revenue=("Revenue", "sum"))
        .reset_index()
    )
    peak_by_store = {}
    for store_name, grp in store_hour.groupby("store_location"):
        peak_tx_row = grp.loc[grp["transactions"].idxmax()]
        peak_rev_row = grp.loc[grp["revenue"].idxmax()]
        peak_by_store[store_name] = {
            "peak_tx_hour": int(peak_tx_row["transaction_hour"]),
            "peak_tx_count": int(peak_tx_row["transactions"]),
            "peak_rev_hour": int(peak_rev_row["transaction_hour"]),
            "peak_rev_amount": round(float(peak_rev_row["revenue"]), 2),
        }

    categories = (
        df.groupby("product_category")
        .agg(
            transactions=("transaction_id", "count"),
            quantity=("transaction_qty", "sum"),
            revenue=("Revenue", "sum"),
        )
        .reset_index()
        .sort_values("revenue", ascending=False)
    )

    products = (
        df.groupby(["product_detail", "product_category"])
        .agg(
            transactions=("transaction_id", "count"),
            quantity=("transaction_qty", "sum"),
            revenue=("Revenue", "sum"),
        )
        .reset_index()
        .sort_values("revenue", ascending=False)
    )

    return {
        "general": general,
        "hourly": hourly,
        "time_of_day": time_of_day,
        "stores": stores,
        "store_hour": store_hour,
        "peak_by_store": peak_by_store,
        "categories": categories,
        "top_10_products": products.head(10),
        "bottom_10_products": products.tail(10).sort_values("revenue", ascending=True),
    }


def generate_eda_charts(df: pd.DataFrame, metrics: Dict[str, Any], charts_dir: Path) -> None:
    """Create and save all 6 valid EDA charts into outputs/charts/."""
    charts_dir.mkdir(parents=True, exist_ok=True)

    # 1. Revenue Distribution
    fig, ax = plt.subplots(figsize=(9, 5))
    clipped = df["Revenue"].clip(upper=20)
    sns.histplot(clipped, bins=30, kde=True, color="#6F4E37", ax=ax)
    ax.set_title("Transaction Revenue Distribution (Capped at $20 for Readability)")
    ax.set_xlabel("Transaction Revenue ($)")
    ax.set_ylabel("Number of Transactions")
    fig.tight_layout()
    fig.savefig(charts_dir / "01_revenue_distribution.png")
    plt.close(fig)

    # 2. Hourly Demand Trends
    hourly = metrics["hourly"]
    fig, ax1 = plt.subplots(figsize=(10, 5))
    ax1.bar(hourly["transaction_hour"], hourly["transactions"], color="#C4A484", alpha=0.85, label="Transactions")
    ax1.set_xlabel("Hour of Day (24h)")
    ax1.set_ylabel("Transaction Count", color="#5C4033")
    ax1.set_xticks(hourly["transaction_hour"])
    ax2 = ax1.twinx()
    ax2.plot(hourly["transaction_hour"], hourly["revenue"], color="#2E8B57", marker="o", linewidth=2.2, label="Revenue ($)")
    ax2.set_ylabel("Total Revenue ($)", color="#2E8B57")
    ax1.set_title("Hourly Customer Demand & Revenue Trends")
    fig.tight_layout()
    fig.savefig(charts_dir / "02_hourly_demand_trends.png")
    plt.close(fig)

    # 3. Store-wise Revenue Comparison
    stores = metrics["stores"]
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = sns.barplot(data=stores, x="store_location", y="revenue", palette="YlOrBr", ax=ax, hue="store_location", legend=False)
    for p in bars.patches:
        ax.annotate(
            f"${p.get_height():,.0f}",
            (p.get_x() + p.get_width() / 2.0, p.get_height()),
            ha="center", va="bottom", fontsize=10, fontweight="bold",
        )
    ax.set_title("Total Revenue by Store Location")
    ax.set_xlabel("Store Location")
    ax.set_ylabel("Total Revenue ($)")
    fig.tight_layout()
    fig.savefig(charts_dir / "03_store_revenue_comparison.png")
    plt.close(fig)

    # 4. Product Category Performance
    cats = metrics["categories"]
    fig, ax = plt.subplots(figsize=(10, 5.5))
    sns.barplot(data=cats, y="product_category", x="revenue", palette="copper", ax=ax, hue="product_category", legend=False)
    ax.set_title("Revenue by Product Category")
    ax.set_xlabel("Total Revenue ($)")
    ax.set_ylabel("Product Category")
    fig.tight_layout()
    fig.savefig(charts_dir / "04_product_category_performance.png")
    plt.close(fig)

    # 5. Top 10 Products by Revenue
    top10 = metrics["top_10_products"]
    fig, ax = plt.subplots(figsize=(10, 5.5))
    sns.barplot(data=top10, y="product_detail", x="revenue", palette="crest", ax=ax, hue="product_detail", legend=False)
    ax.set_title("Top 10 Products by Total Revenue")
    ax.set_xlabel("Total Revenue ($)")
    ax.set_ylabel("Product")
    fig.tight_layout()
    fig.savefig(charts_dir / "05_top_10_products.png")
    plt.close(fig)

    # 6. Hourly Demand Heatmap (Store x Hour)
    pivot_tx = metrics["store_hour"].pivot(index="store_location", columns="transaction_hour", values="transactions").fillna(0)
    fig, ax = plt.subplots(figsize=(12, 4.2))
    sns.heatmap(pivot_tx, cmap="YlOrRd", annot=True, fmt=".0f", linewidths=0.4, ax=ax, annot_kws={"size": 8})
    ax.set_title("Hourly Transaction Volume Heatmap by Store")
    ax.set_xlabel("Hour of Day")
    ax.set_ylabel("Store Location")
    fig.tight_layout()
    fig.savefig(charts_dir / "06_hourly_demand_heatmap.png")
    plt.close(fig)


def write_eda_summary(metrics: Dict[str, Any], report_path: Path) -> None:
    """Write verified EDA findings to outputs/reports/eda_summary.md."""
    report_path.parent.mkdir(parents=True, exist_ok=True)
    g = metrics["general"]

    store_lines = "\n".join(
        f"| {r['store_location']} (ID {r['store_id']}) | {int(r['transactions']):,} | {int(r['quantity']):,} | ${r['revenue']:,.2f} | ${r['avg_transaction_value']:.2f} |"
        for _, r in metrics["stores"].iterrows()
    )

    peak_lines = "\n".join(
        f"- **{s}:** Peak transactions at **{v['peak_tx_hour']:02d}:00** ({v['peak_tx_count']:,} tx); Peak revenue at **{v['peak_rev_hour']:02d}:00** (${v['peak_rev_amount']:,.2f})"
        for s, v in metrics["peak_by_store"].items()
    )

    tod_lines = "\n".join(
        f"| {r['time_of_day']} | {int(r['transactions']):,} | {int(r['quantity']):,} | ${r['revenue']:,.2f} |"
        for _, r in metrics["time_of_day"].iterrows()
    )

    cat_lines = "\n".join(
        f"| {r['product_category']} | {int(r['transactions']):,} | {int(r['quantity']):,} | ${r['revenue']:,.2f} |"
        for _, r in metrics["categories"].iterrows()
    )

    top10_lines = "\n".join(
        f"| {r['product_detail']} | {r['product_category']} | {int(r['quantity']):,} | ${r['revenue']:,.2f} |"
        for _, r in metrics["top_10_products"].iterrows()
    )

    bot10_lines = "\n".join(
        f"| {r['product_detail']} | {r['product_category']} | {int(r['quantity']):,} | ${r['revenue']:,.2f} |"
        for _, r in metrics["bottom_10_products"].iterrows()
    )

    md = f"""# Exploratory Data Analysis (EDA) Summary

## A. General Metrics
- **Total Transactions:** {g['total_transactions']:,}
- **Total Revenue:** ${g['total_revenue']:,.2f}
- **Total Quantity Sold:** {g['total_quantity']:,}
- **Average Transaction Value:** ${g['avg_transaction_value']:.2f}
- **Stores:** {g['num_stores']}
- **Product Categories:** {g['num_categories']}
- **Unique Products (`product_detail`):** {g['num_unique_products']}

## B. Time-of-Day Analysis
*(Note: Day-of-week and monthly trends are omitted because `transaction_date` is absent in the source dataset.)*

| Shift | Transactions | Quantity | Revenue |
| :--- | ---: | ---: | ---: |
{tod_lines}

## C. Store Performance
| Store | Transactions | Quantity | Revenue | Avg Tx Value |
| :--- | ---: | ---: | ---: | ---: |
{store_lines}

### Peak Demand Hours by Store
{peak_lines}

## D. Product Category Performance
| Category | Transactions | Quantity | Revenue |
| :--- | ---: | ---: | ---: |
{cat_lines}

### Top 10 Products by Revenue
| Product | Category | Quantity | Revenue |
| :--- | :--- | ---: | ---: |
{top10_lines}

### Lowest 10 Products by Revenue
| Product | Category | Quantity | Revenue |
| :--- | :--- | ---: | ---: |
{bot10_lines}
"""
    report_path.write_text(md, encoding="utf-8")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    cleaned_csv = root / "dataset" / "cleaned_dataset.csv"
    df_clean = pd.read_csv(cleaned_csv)
    eda_metrics = compute_eda_metrics(df_clean)
    generate_eda_charts(df_clean, eda_metrics, root / "outputs" / "charts")
    write_eda_summary(eda_metrics, root / "outputs" / "reports" / "eda_summary.md")
    print("EDA charts and summary generated successfully.")
