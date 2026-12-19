# Executive Summary — Afficionado Coffee Roasters Demand & Forecasting Project

## Project Overview
This project analyzes **149,116** retail transactions across **3** Afficionado Coffee Roasters locations (`Hell's Kitchen`, `Astoria`, and `Lower Manhattan`) totaling **$698,812.33** in revenue and **214,470** units sold.

## Key Business Answers
1. **Peak Customer Demand Hours:** Demand is heavily concentrated in the **Morning (06:00–11:59)**, generating **$388,288.67 (55.6% of total revenue)** and **81,751 transactions**. All three stores experience their single highest transaction and revenue peak at **10:00 AM**.
2. **Store Performance:**
   - **Hell's Kitchen (ID 8):** $236,511.17 revenue | 50,735 transactions | $4.66 avg ticket
   - **Astoria (ID 3):** $232,243.91 revenue | 50,599 transactions | $4.59 avg ticket
   - **Lower Manhattan (ID 5):** $230,057.25 revenue | 47,782 transactions | $4.81 avg ticket (highest average basket)
3. **Top Product Categories:** `Coffee` ($269,952.45), `Tea` ($196,405.95), `Bakery` ($82,315.64), and `Drinking Chocolate` ($72,416.00) account for **88.9%** of total revenue.
4. **Forecasting Reliability & Critical Data Gap:**
   - The provided dataset contains `year` (`2025`) and `transaction_time` (`06:00:00`–`20:59:32`) **without a `transaction_date` column**.
   - Without calendar dates, valid daily, weekday-vs-weekend, monthly, and 1–30 day revenue forecasts **cannot** be produced without fabricating dates.
   - An intraday hourly benchmark (`06:00`–`20:00`) yielded **87.20% WAPE** (Gradient Boosting Regressor), confirming that multi-day calendar history (`lag_24`, `lag_168`, `day_of_week`) is essential before deploying daily revenue forecasts.
   - All date-dependent time-series, feature-engineering, and forecasting pipelines are already built and automatically activate as soon as `transaction_date` is supplied.
