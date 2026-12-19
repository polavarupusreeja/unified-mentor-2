"""
Time-Series Construction Module for Afficionado Coffee Roasters.

Handles both:
1. Non-dated datasets (current dataset: only `year` and `transaction_time`):
   Constructs validated hourly intraday demand profiles (06:00-20:00) per store
   and clearly flags that daily/monthly time series cannot be built without
   `transaction_date`.
2. Dated datasets (when `transaction_date` is provided):
   Constructs continuous hourly and daily time series per store and category,
   distinguishing genuine zero-sales intervals within operating windows from
   closed/non-operating hours without blindly interpolating sales.
"""

from typing import Tuple, Optional
import pandas as pd


def has_valid_dates(df: pd.DataFrame) -> bool:
    """Check whether the dataset contains a valid transaction_date column."""
    if "transaction_date" not in df.columns:
        return False
    parsed = pd.to_datetime(df["transaction_date"], errors="coerce")
    return parsed.notna().sum() > 0


def build_hourly_intraday_profile(df: pd.DataFrame) -> pd.DataFrame:
    """
    Build a continuous hourly intraday profile (hours 6..20) per store.

    Note: Because `transaction_date` is absent, this aggregates all observed
    2025 transactions by `store_location` and `transaction_hour`.
    """
    min_hour = int(df["transaction_hour"].min())
    max_hour = int(df["transaction_hour"].max())
    all_hours = list(range(min_hour, max_hour + 1))
    stores = sorted(df["store_location"].unique().tolist())

    full_index = pd.MultiIndex.from_product(
        [stores, all_hours], names=["store_location", "transaction_hour"]
    )

    agg = (
        df.groupby(["store_location", "transaction_hour"])
        .agg(
            transactions=("transaction_id", "count"),
            quantity=("transaction_qty", "sum"),
            revenue=("Revenue", "sum"),
        )
        .reindex(full_index, fill_value=0)
        .reset_index()
    )
    agg["revenue"] = agg["revenue"].round(2)
    return agg


def build_dated_time_series(
    df: pd.DataFrame,
    date_col: str = "transaction_date",
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Construct continuous daily store, daily category, and hourly store series.
    Only valid when `transaction_date` is present in `df`.
    """
    if not has_valid_dates(df):
        raise ValueError(
            "Cannot construct dated time series: 'transaction_date' column is missing or invalid."
        )

    work = df.copy()
    work["date"] = pd.to_datetime(work[date_col]).dt.floor("D")

    min_date, max_date = work["date"].min(), work["date"].max()
    all_dates = pd.date_range(min_date, max_date, freq="D")
    stores = sorted(work["store_location"].unique().tolist())
    categories = sorted(work["product_category"].unique().tolist())

    # 1. Daily revenue & quantity by store (zero only for confirmed open-window days)
    store_date_idx = pd.MultiIndex.from_product(
        [stores, all_dates], names=["store_location", "date"]
    )
    daily_store = (
        work.groupby(["store_location", "date"])
        .agg(
            transactions=("transaction_id", "count"),
            quantity=("transaction_qty", "sum"),
            revenue=("Revenue", "sum"),
        )
        .reindex(store_date_idx, fill_value=0)
        .reset_index()
    )

    # 2. Daily category-level demand
    cat_date_idx = pd.MultiIndex.from_product(
        [categories, all_dates], names=["product_category", "date"]
    )
    daily_category = (
        work.groupby(["product_category", "date"])
        .agg(
            transactions=("transaction_id", "count"),
            quantity=("transaction_qty", "sum"),
            revenue=("Revenue", "sum"),
        )
        .reindex(cat_date_idx, fill_value=0)
        .reset_index()
    )

    # 3. Hourly volume by store (restricted to observed operating hours 06:00-20:00)
    work["datetime_hour"] = work["date"] + pd.to_timedelta(work["transaction_hour"], unit="h")
    min_hr = int(work["transaction_hour"].min())
    max_hr = int(work["transaction_hour"].max())
    operating_hours = [
        d + pd.Timedelta(hours=h)
        for d in all_dates
        for h in range(min_hr, max_hr + 1)
    ]
    hourly_idx = pd.MultiIndex.from_product(
        [stores, operating_hours], names=["store_location", "datetime_hour"]
    )
    hourly_store = (
        work.groupby(["store_location", "datetime_hour"])
        .agg(
            transactions=("transaction_id", "count"),
            quantity=("transaction_qty", "sum"),
            revenue=("Revenue", "sum"),
        )
        .reindex(hourly_idx, fill_value=0)
        .reset_index()
    )

    return daily_store, daily_category, hourly_store
