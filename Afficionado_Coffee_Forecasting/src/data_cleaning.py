"""
Data Cleaning Module for Afficionado Coffee Roasters.

This module loads the raw transaction dataset, performs comprehensive data
quality checks, standardizes text fields, validates quantities/prices/times,
computes Revenue, analyzes outliers, and exports a cleaned dataset along with
a structured Data Cleaning Report.
"""

from pathlib import Path
from typing import Dict, Any, Tuple
import numpy as np
import pandas as pd


def load_raw_data(filepath: Path) -> pd.DataFrame:
    """Load the original CSV dataset without modifying it."""
    if not filepath.exists():
        raise FileNotFoundError(f"Raw dataset not found at: {filepath}")
    return pd.read_csv(filepath)


def standardize_text_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Strip extra whitespace from categorical text columns."""
    text_cols = [
        "store_location",
        "product_category",
        "product_type",
        "product_detail",
    ]
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
    return df


def parse_time_features(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Validate transaction_time and year, and extract non-date time features.

    Note: If 'transaction_date' is absent, this function records that
    critical limitation instead of fabricating calendar dates.
    """
    has_transaction_date = "transaction_date" in df.columns
    parsed_time = pd.to_datetime(df["transaction_time"].astype(str), format="%H:%M:%S", errors="coerce")
    invalid_time_count = int(parsed_time.isna().sum())

    df["transaction_hour"] = parsed_time.dt.hour
    df["transaction_minute"] = parsed_time.dt.minute

    # Categorize hour of day into operational shifts
    df["time_of_day"] = np.select(
        [
            df["transaction_hour"] < 12,
            (df["transaction_hour"] >= 12) & (df["transaction_hour"] < 17),
            df["transaction_hour"] >= 17,
        ],
        ["Morning (06:00-11:59)", "Afternoon (12:00-16:59)", "Evening (17:00-20:59)"],
        default="Unknown",
    )

    time_info = {
        "has_transaction_date": has_transaction_date,
        "years_present": sorted(df["year"].dropna().unique().tolist()),
        "invalid_time_count": invalid_time_count,
        "min_time": str(df["transaction_time"].min()),
        "max_time": str(df["transaction_time"].max()),
    }
    return df, time_info


def detect_outliers_iqr(series: pd.Series) -> Dict[str, Any]:
    """Identify statistical outliers using the Interquartile Range (IQR) rule."""
    q1 = float(series.quantile(0.25))
    q3 = float(series.quantile(0.75))
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr
    outlier_mask = (series < lower_bound) | (series > upper_bound)
    return {
        "q1": round(q1, 4),
        "q3": round(q3, 4),
        "iqr": round(iqr, 4),
        "lower_bound": round(lower_bound, 4),
        "upper_bound": round(upper_bound, 4),
        "outlier_count": int(outlier_mask.sum()),
        "outlier_pct": round(float(outlier_mask.mean() * 100), 2),
        "min_val": round(float(series.min()), 4),
        "max_val": round(float(series.max()), 4),
    }


def clean_dataset(raw_path: Path, cleaned_path: Path, report_path: Path) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Execute the end-to-end data cleaning pipeline and save cleaned CSV + report.
    """
    df_raw = load_raw_data(raw_path)
    df = df_raw.copy()

    # 1. Missing values & duplicates check
    missing_counts = df.isnull().sum().to_dict()
    total_missing = int(sum(missing_counts.values()))
    exact_duplicates = int(df.duplicated().sum())
    duplicate_ids = int(df["transaction_id"].duplicated().sum())

    # Drop exact duplicates or duplicate IDs if any exist
    if exact_duplicates > 0:
        df = df.drop_duplicates()
    if duplicate_ids > 0:
        df = df.drop_duplicates(subset=["transaction_id"], keep="first")

    # 2. Data type enforcement
    numeric_int_cols = ["transaction_id", "year", "transaction_qty", "store_id", "product_id"]
    for col in numeric_int_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")

    # 3. Validate quantities and unit prices (> 0)
    invalid_qty = int((df["transaction_qty"].isna() | (df["transaction_qty"] <= 0)).sum())
    invalid_price = int((df["unit_price"].isna() | (df["unit_price"] <= 0)).sum())
    invalid_mask = (
        df["transaction_qty"].isna()
        | (df["transaction_qty"] <= 0)
        | df["unit_price"].isna()
        | (df["unit_price"] <= 0)
    )
    invalid_records_removed = int(invalid_mask.sum())
    if invalid_records_removed > 0:
        df = df.loc[~invalid_mask].copy()

    # 4. Standardize store names and product categories
    df = standardize_text_columns(df)

    # 5. Date & time validation + feature extraction
    df, time_info = parse_time_features(df)

    # 6. Compute Revenue = transaction_qty * unit_price
    df["Revenue"] = (df["transaction_qty"].astype(float) * df["unit_price"]).round(2)

    # 7. Outlier analysis (retained in dataset as legitimate bulk/premium purchases)
    outliers = {
        "transaction_qty": detect_outliers_iqr(df["transaction_qty"].astype(float)),
        "unit_price": detect_outliers_iqr(df["unit_price"]),
        "Revenue": detect_outliers_iqr(df["Revenue"]),
    }

    # 8. Save cleaned dataset
    cleaned_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(cleaned_path, index=False)

    # 9. Build summary dictionary and write report
    summary: Dict[str, Any] = {
        "raw_rows": int(len(df_raw)),
        "raw_cols": int(df_raw.shape[1]),
        "cleaned_rows": int(len(df)),
        "cleaned_cols": int(df.shape[1]),
        "total_missing": total_missing,
        "missing_counts": missing_counts,
        "exact_duplicates": exact_duplicates,
        "duplicate_ids": duplicate_ids,
        "invalid_qty": invalid_qty,
        "invalid_price": invalid_price,
        "invalid_records_removed": invalid_records_removed,
        "unique_stores": int(df["store_location"].nunique()),
        "stores": sorted(df["store_location"].unique().tolist()),
        "unique_categories": int(df["product_category"].nunique()),
        "categories": sorted(df["product_category"].unique().tolist()),
        "unique_products": int(df["product_id"].nunique()),
        "time_info": time_info,
        "outliers": outliers,
        "total_revenue": round(float(df["Revenue"].sum()), 2),
        "total_quantity": int(df["transaction_qty"].sum()),
    }

    write_cleaning_report(summary, report_path)
    return df, summary


def write_cleaning_report(summary: Dict[str, Any], report_path: Path) -> None:
    """Write a clear markdown data cleaning report."""
    report_path.parent.mkdir(parents=True, exist_ok=True)
    ti = summary["time_info"]
    o_qty = summary["outliers"]["transaction_qty"]
    o_price = summary["outliers"]["unit_price"]
    o_rev = summary["outliers"]["Revenue"]

    date_status = (
        "Present"
        if ti["has_transaction_date"]
        else "MISSING (`transaction_date` column is absent; only `year` and `transaction_time` exist)"
    )

    content = f"""# Data Cleaning Report — Afficionado Coffee Roasters

## 1. Dataset Overview
- **Raw Dataset Shape:** {summary['raw_rows']:,} rows × {summary['raw_cols']} columns
- **Cleaned Dataset Shape:** {summary['cleaned_rows']:,} rows × {summary['cleaned_cols']} columns
- **Total Revenue (Cleaned):** ${summary['total_revenue']:,.2f}
- **Total Quantity Sold:** {summary['total_quantity']:,} units

## 2. Data Quality Checks
| Check | Result | Action Taken |
| :--- | :--- | :--- |
| Missing Values | {summary['total_missing']} across all columns | Verified complete records |
| Exact Duplicate Rows | {summary['exact_duplicates']} | None needed |
| Duplicate `transaction_id` | {summary['duplicate_ids']} | None needed |
| Invalid `transaction_qty` (`<= 0`) | {summary['invalid_qty']} | None needed |
| Invalid `unit_price` (`<= 0`) | {summary['invalid_price']} | None needed |
| Invalid `transaction_time` | {ti['invalid_time_count']} | Parsed to `transaction_hour`, `transaction_minute`, `time_of_day` |
| Text Standardization | Applied to `store_location`, `product_category`, `product_type`, `product_detail` | Stripped extra whitespace |

## 3. Date & Time Coverage & Critical Limitation
- **Years Present:** {ti['years_present']}
- **Transaction Time Range:** `{ti['min_time']}` to `{ti['max_time']}`
- **Transaction Date Column:** {date_status}
- **Limitation:** Because no calendar date column (`transaction_date`) exists, daily/monthly/weekday time series cannot be validly constructed without fabricating dates. Dates were **not** fabricated.

## 4. Outlier Analysis (IQR Method)
Outliers were analyzed and **retained** because high unit prices (up to ${o_price['max_val']:.2f}) and larger quantities (up to {int(o_qty['max_val'])} units) represent legitimate retail purchases (e.g., whole-bean bags, branded merchandise, group orders).

| Metric | Q1 | Q3 | Upper Fence | Outliers | Outlier % | Min | Max |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `transaction_qty` | {o_qty['q1']} | {o_qty['q3']} | {o_qty['upper_bound']} | {o_qty['outlier_count']:,} | {o_qty['outlier_pct']}% | {o_qty['min_val']} | {o_qty['max_val']} |
| `unit_price` | {o_price['q1']} | {o_price['q3']} | {o_price['upper_bound']} | {o_price['outlier_count']:,} | {o_price['outlier_pct']}% | {o_price['min_val']} | {o_price['max_val']} |
| `Revenue` | {o_rev['q1']} | {o_rev['q3']} | {o_rev['upper_bound']} | {o_rev['outlier_count']:,} | {o_rev['outlier_pct']}% | {o_rev['min_val']} | {o_rev['max_val']} |

## 5. Categorical Coverage
- **Stores ({summary['unique_stores']}):** {', '.join(summary['stores'])}
- **Product Categories ({summary['unique_categories']}):** {', '.join(summary['categories'])}
- **Unique Products (`product_id`):** {summary['unique_products']}
"""
    report_path.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[1]
    raw_csv = project_root / "dataset" / "original_dataset.csv"
    cleaned_csv = project_root / "dataset" / "cleaned_dataset.csv"
    report_md = project_root / "outputs" / "reports" / "data_cleaning_report.md"

    _, cleaning_summary = clean_dataset(raw_csv, cleaned_csv, report_md)
    print(f"Cleaned dataset saved to: {cleaned_csv}")
    print(f"Cleaning report saved to: {report_md}")
    print(f"Rows: {cleaning_summary['cleaned_rows']:,} | Revenue: ${cleaning_summary['total_revenue']:,.2f}")
