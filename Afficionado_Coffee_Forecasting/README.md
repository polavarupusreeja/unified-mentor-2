# Afficionado Coffee Roasters — Demand Analytics & Forecasting System

An end-to-end, modular Data Science and Machine Learning project built for **Afficionado Coffee Roasters** to analyze customer demand, identify peak operating hours, compare store and product performance, and provide a production-ready forecasting pipeline.

## Critical Data Limitation Notice
The source dataset (`Afficionado Coffee Roasters.xlsx`) contains `year` (`2025`) and `transaction_time` (`06:00:00`–`20:59:32`), **but does not include a `transaction_date` column**.
- Following strict data-integrity principles, **no historical dates were fabricated**.
- Validated analyses (data cleaning, general KPIs, hourly demand, store comparison, product/category performance, and intraday hourly modeling) are fully executed and documented.
- Date-dependent pipelines (daily/hourly continuous time series, `Lag 7`/`Lag 24`/`Lag 168`, ARIMA/SARIMA/Prophet, and 1/3/7/14/30-day revenue forecasts) are implemented in `src/time_series_analysis.py`, `src/feature_engineering.py`, and `src/forecasting_models.py`, and **automatically activate** when a dataset containing `transaction_date` is provided.

## Project Structure
```text
Afficionado_Coffee_Forecasting/
├── dataset/
│   ├── original_dataset.csv
│   └── cleaned_dataset.csv
├── notebooks/
│   └── exploratory_data_analysis.ipynb
├── src/
│   ├── data_cleaning.py
│   ├── feature_engineering.py
│   ├── time_series_analysis.py
│   ├── forecasting_models.py
│   ├── model_evaluation.py
│   └── visualizations.py
├── models/trained_models/
├── outputs/
│   ├── charts/
│   ├── forecasts/
│   └── reports/
├── dashboard/app.py
├── reports/
│   ├── research_paper.md
│   ├── executive_summary.md
│   └── business_recommendations.md
├── requirements.txt
├── README.md
└── .gitignore
```

## Quick Start
```bash
# 1. Install dependencies
pip install -r Afficionado_Coffee_Forecasting/requirements.txt

# 2. Run Data Cleaning
python Afficionado_Coffee_Forecasting/src/data_cleaning.py

# 3. Generate EDA Charts & Summary
python Afficionado_Coffee_Forecasting/src/visualizations.py

# 4. Run Forecasting Benchmark
set PYTHONPATH=Afficionado_Coffee_Forecasting
python Afficionado_Coffee_Forecasting/src/forecasting_models.py

# 5. Launch Streamlit Dashboard
streamlit run Afficionado_Coffee_Forecasting/dashboard/app.py
```
