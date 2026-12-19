"""
Model Evaluation Module for Afficionado Coffee Roasters.

Computes MAE, RMSE, safeguarded MAPE, WAPE, Peak Demand Capture Rate,
and Revenue/Volume Forecast Error.
"""

from typing import Dict, Any
import numpy as np
import pandas as pd


def mae(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Mean Absolute Error."""
    return float(np.mean(np.abs(y_true - y_pred)))


def rmse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Root Mean Squared Error."""
    return float(np.sqrt(np.mean((y_true - y_pred) ** 2)))


def safe_mape(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Mean Absolute Percentage Error with zero-actual safeguard."""
    mask = y_true != 0
    if not np.any(mask):
        return float("nan")
    return float(np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100.0)


def wape(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Weighted Absolute Percentage Error (%)."""
    denom = np.sum(np.abs(y_true))
    if denom == 0:
        return float("nan")
    return float(np.sum(np.abs(y_true - y_pred)) / denom * 100.0)


def peak_demand_capture_rate(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    top_quantile: float = 0.80,
) -> float:
    """
    Percentage of actual peak-demand intervals (top 20% by default)
    that are also predicted in the top 20% of predicted intervals.
    """
    if len(y_true) == 0:
        return float("nan")
    actual_thresh = np.quantile(y_true, top_quantile)
    pred_thresh = np.quantile(y_pred, top_quantile)
    actual_peaks = y_true >= actual_thresh
    if not np.any(actual_peaks):
        return float("nan")
    captured = np.sum((y_pred >= pred_thresh) & actual_peaks)
    return float(captured / np.sum(actual_peaks) * 100.0)


def revenue_forecast_error(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Signed total forecast error (%) across the evaluation horizon."""
    total_true = np.sum(y_true)
    if total_true == 0:
        return float("nan")
    return float((np.sum(y_pred) - total_true) / total_true * 100.0)


def evaluate_model(
    model_name: str,
    y_true: np.ndarray,
    y_pred: np.ndarray,
) -> Dict[str, Any]:
    """Compute all required evaluation metrics for a single model."""
    y_t = np.asarray(y_true, dtype=float)
    y_p = np.asarray(y_pred, dtype=float)
    return {
        "Model": model_name,
        "MAE": round(mae(y_t, y_p), 2),
        "RMSE": round(rmse(y_t, y_p), 2),
        "MAPE (%)": round(safe_mape(y_t, y_p), 2),
        "WAPE (%)": round(wape(y_t, y_p), 2),
        "Peak Capture (%)": round(peak_demand_capture_rate(y_t, y_p), 2),
        "Total Error (%)": round(revenue_forecast_error(y_t, y_p), 2),
    }


def build_comparison_table(results: list) -> pd.DataFrame:
    """Convert list of evaluation dicts into a sorted comparison DataFrame."""
    df_res = pd.DataFrame(results)
    if not df_res.empty and "WAPE (%)" in df_res.columns:
        df_res = df_res.sort_values("WAPE (%)", ascending=True).reset_index(drop=True)
    return df_res
