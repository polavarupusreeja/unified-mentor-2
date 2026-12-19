# Technical Research Report: Data-Driven Demand Analysis & Forecasting Readiness for Afficionado Coffee Roasters

## Abstract
This study presents an end-to-end data cleaning, exploratory data analysis (EDA), and forecasting architecture for Afficionado Coffee Roasters using **149,116** POS transactions from 2025 (**$698,812.33** total revenue). A critical schema audit revealed that while `year` and `transaction_time` are present, `transaction_date` is absent. Rather than fabricating calendar dates, this study documents the exact scope of valid intraday insights, implements a modular leakage-free forecasting pipeline ready for dated exports, and benchmarks intraday hourly models under strict chronological splitting.

## 1. Data Audit & Cleaning Methodology
- **Source:** `Afficionado Coffee Roasters.xlsx` (`Transactions` sheet), exported faithfully to `dataset/original_dataset.csv`.
- **Quality Verification (`src/data_cleaning.py`):**
  - `0` missing values across all 11 columns.
  - `0` exact duplicate rows and `0` duplicate `transaction_id` values (`1`–`149,456`, with `340` non-contiguous ID gaps).
  - `0` invalid quantities (`transaction_qty <= 0`; range `1`–`8`, mean `1.44`) and `0` invalid unit prices (`unit_price <= 0`; range `$0.80`–`$45.00`, mean `$3.38`).
  - Engineered `Revenue = transaction_qty * unit_price`, `transaction_hour`, `transaction_minute`, and `time_of_day`.
  - IQR outlier analysis retained high-ticket retail purchases (e.g., `$45.00` whole-bean/branded items) as valid business transactions.

## 2. Exploratory Data Analysis
- **Overall:** `149,116` transactions, `214,470` units, `$698,812.33` revenue, `$4.69` average transaction value across `3` stores, `9` categories, and `80` unique products.
- **Intraday Curve:** `06:00`–`11:59` generates `$388,288.67` (`55.6%`), `12:00`–`16:59` generates `$204,720.83` (`29.3%`), and `17:00`–`20:59` generates `$105,802.83` (`15.1%`). All three stores peak at `10:00`.

## 3. Time-Series & Forecasting Architecture
- **Leakage Prevention (`src/feature_engineering.py`):** All lag (`lag_1`, `lag_7`, `lag_24`, `lag_168`) and rolling features (`rolling_mean_3`, `rolling_mean_7`, `rolling_std_7`) apply `.shift(1)` prior to aggregation.
- **Chronological Splitting (`src/forecasting_models.py`):** Random train-test splitting is prohibited; all evaluations use chronological splits.
- **Intraday Benchmark Results (Test: 18:00–20:00):**
  - `Gradient Boosting Regressor`: MAE `1375.07`, RMSE `1829.71`, WAPE `87.20%`, Peak Capture `100.0%`
  - `Naive Baseline (Hourly)`: MAE `1387.78`, RMSE `1826.75`, WAPE `88.00%`, Peak Capture `100.0%`
  - `Exponential Smoothing`: MAE `1398.02`, RMSE `1844.69`, WAPE `88.65%`, Peak Capture `100.0%`
  - `Random Forest Regressor`: MAE `1402.52`, RMSE `1869.27`, WAPE `88.94%`, Peak Capture `50.0%`
  - `Moving Average (w=3)`: MAE `1422.74`, RMSE `1918.44`, WAPE `90.22%`, Peak Capture `100.0%`
- **Interpretation:** High test WAPE on a 15-point intraday curve empirically demonstrates that predicting evening demand without multi-day `lag_24` and `lag_168` features is under-determined. Providing `transaction_date` immediately unlocks the full daily/hourly SARIMA, Exponential Smoothing, Random Forest, and Gradient Boosting pipelines in `src/forecasting_models.py`.
