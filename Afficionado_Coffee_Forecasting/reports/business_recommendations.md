# Business Recommendations — Afficionado Coffee Roasters

## 1. Shift-Based Staffing Optimization
- **Morning Rush (06:00–11:59):** Accounts for **55.6% of revenue** (`$388,288.67`). Schedule peak barista and register coverage between **08:00 and 11:00**, centered around the **10:00 AM** peak across all three stores (`Hell's Kitchen`: 6,957 tx; `Lower Manhattan`: 6,297 tx; `Astoria`: 5,291 tx at 10:00).
- **Afternoon Transition (12:00–16:59):** Represents **29.3% of revenue** (`$204,720.83`). Use staggered mid-day breaks after 11:30 AM and focus on restocking core beverage ingredients.
- **Evening Optimization (17:00–20:59):** Represents **15.1% of revenue** (`$105,802.83`). Run lean closing shifts and promote high-margin retail items (`Coffee beans`, `Branded` merchandise).

## 2. Inventory & Merchandising Strategy
- **Core Beverage Focus:** `Coffee` (`$269,952.45`), `Tea` (`$196,405.95`), `Bakery` (`$82,315.64`), and `Drinking Chocolate` (`$72,416.00`) drive the vast majority of volume. Ensure zero stockouts on top-revenue SKUs (`Sustainably Grown Organic Lg`, `Dark chocolate Lg`, `Latte Rg`, `Cappuccino Lg`, `Morning Sunrise Chai Lg`).
- **Store-Specific Basket Strategy:** `Lower Manhattan` achieves the highest average transaction value (`$4.81` vs. `$4.59` in `Astoria`). Pilot bakery/flavours bundle upsells at `Astoria` and `Hell's Kitchen` to lift average ticket size.
- **Long-Tail Rationalization:** `Loose Tea` and `Packaged Chocolate` represent the lowest-revenue SKUs (e.g., `Dark chocolate` Packaged Chocolate at `$755.20`). Review shelf space and reorder thresholds for slow-moving loose-tea SKUs.

## 3. Data Engineering & Forecasting Readiness (Immediate Priority)
- **Capture & Export `transaction_date`:** Update the POS data export to include `transaction_date` (YYYY-MM-DD) alongside `transaction_time`.
- **Activate Automated 1–30 Day Forecasting:** Once `transaction_date` is included, run `src/forecasting_models.py` (or upload the CSV in `dashboard/app.py`) to unlock chronological train/val/test evaluation for ARIMA, SARIMA, Exponential Smoothing, Random Forest, and Gradient Boosting across 1-, 3-, 7-, 14-, and 30-day horizons.
