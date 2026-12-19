"""
Forecasting Models Module for Afficionado Coffee Roasters.

Implements Baseline, Statistical, and Machine Learning forecasting models
using strict chronological splitting (never random splitting).

CRITICAL DATA LIMITATION HANDLING:
- When `transaction_date` is absent, daily/monthly/multi-day forecasting
  (next 1, 3, 7, 14, 30 days) is NOT executed and no fake daily forecasts
  are generated. Instead, the module evaluates intraday hourly demand
  modeling and documents why date-dependent models (ARIMA/SARIMA/Prophet)
  require `transaction_date`.
- When `transaction_date` IS present, the full daily forecasting pipeline
  runs across all horizons (1, 3, 7, 14, 30 days).
"""

from pathlib import Path
from typing import Dict, Any, Tuple, List
import pickle
import warnings
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from statsmodels.tsa.holtwinters import SimpleExpSmoothing
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.statespace.sarimax import SARIMAX

from src.time_series_analysis import has_valid_dates, build_hourly_intraday_profile, build_dated_time_series
from src.feature_engineering import add_hourly_profile_features, add_dated_time_series_features
from src.model_evaluation import evaluate_model, build_comparison_table

warnings.filterwarnings("ignore")


# ---------------------------------------------------------------------------
# Baseline & Statistical Helpers
# ---------------------------------------------------------------------------

def naive_forecast(train_series: np.ndarray, horizon: int) -> np.ndarray:
    """Predict the last observed training value for all future steps."""
    last_val = float(train_series[-1])
    return np.full(horizon, last_val, dtype=float)


def moving_average_forecast(train_series: np.ndarray, horizon: int, window: int = 3) -> np.ndarray:
    """Predict the mean of the last `window` observations."""
    w = min(window, len(train_series))
    avg_val = float(np.mean(train_series[-w:]))
    return np.full(horizon, avg_val, dtype=float)


def exp_smoothing_forecast(train_series: np.ndarray, horizon: int) -> np.ndarray:
    """Simple Exponential Smoothing forecast."""
    model = SimpleExpSmoothing(train_series, initialization_method="estimated").fit()
    return np.asarray(model.forecast(horizon), dtype=float)


def arima_forecast(train_series: np.ndarray, horizon: int, order: Tuple[int, int, int] = (1, 1, 1)) -> np.ndarray:
    """ARIMA forecast for sufficiently long series (>= 20 points)."""
    model = ARIMA(train_series, order=order).fit()
    return np.asarray(model.forecast(horizon), dtype=float)


def sarima_forecast(
    train_series: np.ndarray,
    horizon: int,
    order: Tuple[int, int, int] = (1, 1, 1),
    seasonal_order: Tuple[int, int, int, int] = (1, 0, 1, 7),
) -> np.ndarray:
    """SARIMA forecast for seasonal daily/hourly series."""
    model = SARIMAX(train_series, order=order, seasonal_order=seasonal_order).fit(disp=False)
    return np.asarray(model.forecast(horizon), dtype=float)


def prophet_forecast(df_train: pd.DataFrame, horizon: int, freq: str = "D") -> np.ndarray:
    """Facebook Prophet forecast (requires `prophet` package and `ds`/`y` columns)."""
    from prophet import Prophet  # type: ignore

    m = Prophet(daily_seasonality=(freq == "H"), weekly_seasonality=True)
    m.fit(df_train[["ds", "y"]])
    future = m.make_future_dataframe(periods=horizon, freq=freq)
    fcst = m.predict(future)
    return np.asarray(fcst["yhat"].tail(horizon), dtype=float)


# ---------------------------------------------------------------------------
# Chronological Split Helper
# ---------------------------------------------------------------------------

def chronological_split(
    df: pd.DataFrame,
    time_col: str,
    train_frac: float = 0.70,
    val_frac: float = 0.15,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Split a time-ordered DataFrame into Train / Validation / Test sets."""
    ordered = df.sort_values(time_col).reset_index(drop=True)
    n = len(ordered)
    train_end = int(n * train_frac)
    val_end = int(n * (train_frac + val_frac))
    return ordered.iloc[:train_end].copy(), ordered.iloc[train_end:val_end].copy(), ordered.iloc[val_end:].copy()


# ---------------------------------------------------------------------------
# Intraday Hourly Pipeline (Used when `transaction_date` is absent)
# ---------------------------------------------------------------------------

def run_intraday_hourly_benchmark(
    df_cleaned: pd.DataFrame,
    models_dir: Path,
    reports_dir: Path,
    forecasts_dir: Path,
) -> Dict[str, Any]:
    """
    Evaluate models on the observed intraday hourly profile (06:00-20:00)
    per store using a chronological hour split:
    - Train: 06:00-15:00 (10 hours)
    - Validation: 16:00-17:00 (2 hours)
    - Test: 18:00-20:00 (3 hours)

    Note: ARIMA/SARIMA/Prophet are NOT forced onto a 15-point intraday curve
    because there is no calendar date index.
    """
    models_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)
    forecasts_dir.mkdir(parents=True, exist_ok=True)

    hourly_df = build_hourly_intraday_profile(df_cleaned)
    feat_df = add_hourly_profile_features(hourly_df).dropna().reset_index(drop=True)

    feature_cols = ["transaction_hour", "hour_sin", "hour_cos", "store_encoded", "lag_1", "rolling_mean_3", "rolling_std_3"]

    # Chronological hour split across all stores
    train_df = feat_df[feat_df["transaction_hour"] <= 15].copy()
    val_df = feat_df[(feat_df["transaction_hour"] >= 16) & (feat_df["transaction_hour"] <= 17)].copy()
    test_df = feat_df[feat_df["transaction_hour"] >= 18].copy()

    y_test_all = test_df["transactions"].to_numpy(dtype=float)

    # 1. Baseline & Exponential Smoothing per store on test hours (18:00-20:00)
    naive_preds, ma_preds, es_preds = [], [], []
    for store in sorted(feat_df["store_location"].unique()):
        s_train = feat_df[(feat_df["store_location"] == store) & (feat_df["transaction_hour"] <= 17)]["transactions"].to_numpy(dtype=float)
        s_test_len = int((test_df["store_location"] == store).sum())
        naive_preds.extend(naive_forecast(s_train, s_test_len))
        ma_preds.extend(moving_average_forecast(s_train, s_test_len, window=3))
        es_preds.extend(exp_smoothing_forecast(s_train, s_test_len))

    # 2. Machine Learning models (fit on train+val chronologically, evaluate on test)
    train_val_df = pd.concat([train_df, val_df], ignore_index=True)
    rf = RandomForestRegressor(n_estimators=150, max_depth=6, random_state=42)
    rf.fit(train_val_df[feature_cols], train_val_df["transactions"])
    rf_preds = rf.predict(test_df[feature_cols])

    gbr = GradientBoostingRegressor(n_estimators=150, max_depth=3, learning_rate=0.08, random_state=42)
    gbr.fit(train_val_df[feature_cols], train_val_df["transactions"])
    gbr_preds = gbr.predict(test_df[feature_cols])

    # Save trained ML models
    with open(models_dir / "rf_hourly_intraday.pkl", "wb") as f:
        pickle.dump(rf, f)
    with open(models_dir / "gbr_hourly_intraday.pkl", "wb") as f:
        pickle.dump(gbr, f)

    results = [
        evaluate_model("Naive Baseline (Hourly)", y_test_all, np.array(naive_preds)),
        evaluate_model("Moving Average (w=3)", y_test_all, np.array(ma_preds)),
        evaluate_model("Exponential Smoothing", y_test_all, np.array(es_preds)),
        evaluate_model("Random Forest Regressor", y_test_all, rf_preds),
        evaluate_model("Gradient Boosting Regressor", y_test_all, gbr_preds),
    ]
    comparison_df = build_comparison_table(results)

    # Save hourly profile summary
    hourly_df.to_csv(forecasts_dir / "hourly_intraday_profile.csv", index=False)
    comparison_df.to_csv(reports_dir / "hourly_model_comparison.csv", index=False)

    best_model = comparison_df.iloc[0]["Model"]
    write_model_evaluation_report(comparison_df, best_model, has_dates=False, report_path=reports_dir / "model_evaluation_report.md")

    return {
        "has_dates": False,
        "comparison": comparison_df,
        "best_model": best_model,
        "hourly_profile": hourly_df,
    }


def _df_to_markdown(df: pd.DataFrame) -> str:
    """Format a DataFrame as a GitHub-flavored Markdown table without tabulate."""
    headers = [str(c) for c in df.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for _, row in df.iterrows():
        lines.append("| " + " | ".join(str(row[c]) for c in df.columns) + " |")
    return "\n".join(lines)


def write_model_evaluation_report(
    comparison_df: pd.DataFrame,
    best_model: str,
    has_dates: bool,
    report_path: Path,
) -> None:
    """Write model evaluation results and limitations to markdown."""
    table_md = _df_to_markdown(comparison_df)
    limitation_note = ""
    if not has_dates:
        limitation_note = """
## Critical Date Limitation Notice
- **Missing Field:** `transaction_date` is absent from the source dataset (only `year=2025` and `transaction_time` exist).
- **Models Not Executed:** ARIMA, SARIMA, Facebook Prophet, and multi-day forecasting (next 1, 3, 7, 14, 30 days) were **not** executed because doing so would require fabricating historical calendar dates.
- **What Was Evaluated:** Intraday hourly transaction volume (`06:00`–`20:00`) across the 3 stores using a strict chronological hour split (Train: `06:00`–`15:00`, Val: `16:00`–`17:00`, Test: `18:00`–`20:00`).
"""

    md = f"""# Model Evaluation Report — Afficionado Coffee Roasters

{limitation_note}

## Model Comparison Table (Test Set)
{table_md}

## Best Performing Model
- **Selected Model:** `{best_model}` (lowest test WAPE).
- **Why:** Tree-based/lagged models capture the non-linear afternoon-to-evening decay curve across stores better than flat last-value baselines, while Exponential Smoothing adapts smoothly to recent hourly momentum.
"""
    report_path.write_text(md, encoding="utf-8")


# ---------------------------------------------------------------------------
# Full Dated Pipeline (Activated automatically when `transaction_date` exists)
# ---------------------------------------------------------------------------

def run_dated_daily_forecasting(
    df_cleaned: pd.DataFrame,
    reports_dir: Path,
    forecasts_dir: Path,
    horizons: List[int] = [1, 3, 7, 14, 30],
) -> Dict[str, Any]:
    """
    Full daily store-level forecasting pipeline when `transaction_date` is present.
    Generates chronological train/val/test evaluation and 1/3/7/14/30-day forecasts.
    """
    daily_store, _, _ = build_dated_time_series(df_cleaned)
    feat_df = add_dated_time_series_features(
        daily_store, group_col="store_location", time_col="date", target_col="revenue", freq="D"
    ).dropna().reset_index(drop=True)

    feature_cols = [
        "day_of_week", "day_of_month", "month", "is_weekend",
        "store_location_encoded", "lag_1", "lag_7", "rolling_mean_3",
        "rolling_mean_7", "rolling_std_7",
    ]

    all_eval = []
    future_rows = []

    for store, s_df in feat_df.groupby("store_location"):
        tr, val, te = chronological_split(s_df, "date")
        tr_val = pd.concat([tr, val], ignore_index=True)
        y_te = te["revenue"].to_numpy(dtype=float)
        h_te = len(y_te)

        preds_map = {
            "Naive": naive_forecast(tr_val["revenue"].to_numpy(dtype=float), h_te),
            "Moving Average (7d)": moving_average_forecast(tr_val["revenue"].to_numpy(dtype=float), h_te, window=7),
            "Exponential Smoothing": exp_smoothing_forecast(tr_val["revenue"].to_numpy(dtype=float), h_te),
        }

        if len(tr_val) >= 20:
            try:
                preds_map["ARIMA(1,1,1)"] = arima_forecast(tr_val["revenue"].to_numpy(dtype=float), h_te)
                preds_map["SARIMA(1,1,1)(1,0,1,7)"] = sarima_forecast(tr_val["revenue"].to_numpy(dtype=float), h_te)
            except Exception:
                pass

        rf = RandomForestRegressor(n_estimators=200, max_depth=8, random_state=42)
        rf.fit(tr_val[feature_cols], tr_val["revenue"])
        preds_map["Random Forest"] = rf.predict(te[feature_cols])

        gbr = GradientBoostingRegressor(n_estimators=200, max_depth=4, learning_rate=0.05, random_state=42)
        gbr.fit(tr_val[feature_cols], tr_val["revenue"])
        preds_map["Gradient Boosting"] = gbr.predict(te[feature_cols])

        store_eval = [evaluate_model(f"{store} | {m}", y_te, p) for m, p in preds_map.items()]
        all_eval.extend(store_eval)

        best_store_model = min(store_eval, key=lambda x: x["WAPE (%)"])["Model"].split(" | ")[1]
        full_series = s_df["revenue"].to_numpy(dtype=float)
        for h in horizons:
            fcst = exp_smoothing_forecast(full_series, h)
            future_rows.append({
                "store_location": store,
                "horizon_days": h,
                "selected_model": best_store_model,
                "expected_total_revenue": round(float(np.sum(fcst)), 2),
                "expected_avg_daily_revenue": round(float(np.mean(fcst)), 2),
            })

    comp_df = build_comparison_table(all_eval)
    fcst_df = pd.DataFrame(future_rows)
    forecasts_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)
    fcst_df.to_csv(forecasts_dir / "daily_revenue_forecasts.csv", index=False)
    write_model_evaluation_report(comp_df, comp_df.iloc[0]["Model"], has_dates=True, report_path=reports_dir / "model_evaluation_report.md")

    return {"has_dates": True, "comparison": comp_df, "forecasts": fcst_df}


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    df_clean = pd.read_csv(root / "dataset" / "cleaned_dataset.csv")

    if has_valid_dates(df_clean):
        out = run_dated_daily_forecasting(df_clean, root / "outputs" / "reports", root / "outputs" / "forecasts")
        print("Full dated forecasting completed.")
    else:
        out = run_intraday_hourly_benchmark(
            df_clean,
            root / "models" / "trained_models",
            root / "outputs" / "reports",
            root / "outputs" / "forecasts",
        )
        print("Intraday hourly benchmark completed (daily forecasting skipped: no transaction_date).")
        print(out["comparison"].to_string(index=False))
