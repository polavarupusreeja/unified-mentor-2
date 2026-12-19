"""
Feature Engineering Module for Afficionado Coffee Roasters.

All lag and rolling features strictly use past observations (.shift(1) before
rolling calculations) to prevent data leakage.
"""

import numpy as np
import pandas as pd


def add_hourly_profile_features(df_hourly: pd.DataFrame) -> pd.DataFrame:
    """
    Create leakage-free features for hourly store-level demand data.
    Works on both intraday profiles and dated hourly series.
    """
    df = df_hourly.sort_values(["store_location", "transaction_hour"]).copy()

    # Cyclical hour encoding preserves proximity between hours
    df["hour_sin"] = np.sin(2 * np.pi * df["transaction_hour"] / 24.0)
    df["hour_cos"] = np.cos(2 * np.pi * df["transaction_hour"] / 24.0)

    # Encode store_location deterministically
    store_map = {name: idx for idx, name in enumerate(sorted(df["store_location"].unique()))}
    df["store_encoded"] = df["store_location"].map(store_map)

    # Lag 1 and Rolling Mean 3 within each store (strictly past values)
    grp = df.groupby("store_location")["transactions"]
    df["lag_1"] = grp.shift(1)
    df["rolling_mean_3"] = grp.transform(lambda s: s.shift(1).rolling(window=3, min_periods=1).mean())
    df["rolling_std_3"] = grp.transform(lambda s: s.shift(1).rolling(window=3, min_periods=1).std()).fillna(0.0)

    return df


def add_dated_time_series_features(
    df: pd.DataFrame,
    group_col: str,
    time_col: str,
    target_col: str,
    freq: str = "D",
) -> pd.DataFrame:
    """
    Create full calendar, lag, and rolling features for dated time series.
    Strictly prevents data leakage by shifting before rolling.

    Parameters
    ----------
    freq : 'D' for daily series (adds lag_1, lag_7, rolling_mean_3/7, rolling_std_7)
           'H' for hourly series (adds lag_1, lag_24, lag_168, rolling_mean_3/7, rolling_std_7)
    """
    out = df.sort_values([group_col, time_col]).copy()
    dt = pd.to_datetime(out[time_col])

    out["day_of_week"] = dt.dt.dayofweek
    out["day_of_month"] = dt.dt.day
    out["month"] = dt.dt.month
    out["is_weekend"] = (out["day_of_week"] >= 5).astype(int)

    if freq.upper() == "H":
        out["hour_of_day"] = dt.dt.hour

    # Encode group column
    grp_map = {name: idx for idx, name in enumerate(sorted(out[group_col].unique()))}
    out[f"{group_col}_encoded"] = out[group_col].map(grp_map)

    series_grp = out.groupby(group_col)[target_col]
    out["lag_1"] = series_grp.shift(1)

    if freq.upper() == "H":
        out["lag_24"] = series_grp.shift(24)
        out["lag_168"] = series_grp.shift(168)
    else:
        out["lag_7"] = series_grp.shift(7)

    out["rolling_mean_3"] = series_grp.transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean())
    out["rolling_mean_7"] = series_grp.transform(lambda s: s.shift(1).rolling(7, min_periods=1).mean())
    out["rolling_std_7"] = series_grp.transform(lambda s: s.shift(1).rolling(7, min_periods=2).std()).fillna(0.0)

    return out
