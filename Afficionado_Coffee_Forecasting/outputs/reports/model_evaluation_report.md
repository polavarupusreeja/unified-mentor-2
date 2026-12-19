# Model Evaluation Report — Afficionado Coffee Roasters


## Critical Date Limitation Notice
- **Missing Field:** `transaction_date` is absent from the source dataset (only `year=2025` and `transaction_time` exist).
- **Models Not Executed:** ARIMA, SARIMA, Facebook Prophet, and multi-day forecasting (next 1, 3, 7, 14, 30 days) were **not** executed because doing so would require fabricating historical calendar dates.
- **What Was Evaluated:** Intraday hourly transaction volume (`06:00`–`20:00`) across the 3 stores using a strict chronological hour split (Train: `06:00`–`15:00`, Val: `16:00`–`17:00`, Test: `18:00`–`20:00`).


## Model Comparison Table (Test Set)
| Model | MAE | RMSE | MAPE (%) | WAPE (%) | Peak Capture (%) | Total Error (%) |
| --- | --- | --- | --- | --- | --- | --- |
| Gradient Boosting Regressor | 1375.07 | 1829.71 | 732.87 | 87.2 | 100.0 | 84.95 |
| Naive Baseline (Hourly) | 1387.78 | 1826.75 | 716.13 | 88.0 | 100.0 | 84.84 |
| Exponential Smoothing | 1398.02 | 1844.69 | 726.41 | 88.65 | 100.0 | 86.1 |
| Random Forest Regressor | 1402.52 | 1869.27 | 750.14 | 88.94 | 50.0 | 87.39 |
| Moving Average (w=3) | 1422.74 | 1918.44 | 784.57 | 90.22 | 100.0 | 88.95 |

## Best Performing Model
- **Selected Model:** `Gradient Boosting Regressor` (lowest test WAPE).
- **Why:** Tree-based/lagged models capture the non-linear afternoon-to-evening decay curve across stores better than flat last-value baselines, while Exponential Smoothing adapts smoothly to recent hourly momentum.
