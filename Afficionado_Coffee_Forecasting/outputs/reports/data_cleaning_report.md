# Data Cleaning Report — Afficionado Coffee Roasters

## 1. Dataset Overview
- **Raw Dataset Shape:** 149,116 rows × 11 columns
- **Cleaned Dataset Shape:** 149,116 rows × 15 columns
- **Total Revenue (Cleaned):** $698,812.33
- **Total Quantity Sold:** 214,470 units

## 2. Data Quality Checks
| Check | Result | Action Taken |
| :--- | :--- | :--- |
| Missing Values | 0 across all columns | Verified complete records |
| Exact Duplicate Rows | 0 | None needed |
| Duplicate `transaction_id` | 0 | None needed |
| Invalid `transaction_qty` (`<= 0`) | 0 | None needed |
| Invalid `unit_price` (`<= 0`) | 0 | None needed |
| Invalid `transaction_time` | 0 | Parsed to `transaction_hour`, `transaction_minute`, `time_of_day` |
| Text Standardization | Applied to `store_location`, `product_category`, `product_type`, `product_detail` | Stripped extra whitespace |

## 3. Date & Time Coverage & Critical Limitation
- **Years Present:** [2025]
- **Transaction Time Range:** `06:00:00` to `20:59:32`
- **Transaction Date Column:** MISSING (`transaction_date` column is absent; only `year` and `transaction_time` exist)
- **Limitation:** Because no calendar date column (`transaction_date`) exists, daily/monthly/weekday time series cannot be validly constructed without fabricating dates. Dates were **not** fabricated.

## 4. Outlier Analysis (IQR Method)
Outliers were analyzed and **retained** because high unit prices (up to $45.00) and larger quantities (up to 8 units) represent legitimate retail purchases (e.g., whole-bean bags, branded merchandise, group orders).

| Metric | Q1 | Q3 | Upper Fence | Outliers | Outlier % | Min | Max |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `transaction_qty` | 1.0 | 2.0 | 3.5 | 36 | 0.02% | 1.0 | 8.0 |
| `unit_price` | 2.5 | 3.75 | 5.625 | 4,212 | 2.82% | 0.8 | 45.0 |
| `Revenue` | 3.0 | 6.0 | 10.5 | 3,273 | 2.19% | 0.8 | 360.0 |

## 5. Categorical Coverage
- **Stores (3):** Astoria, Hell's Kitchen, Lower Manhattan
- **Product Categories (9):** Bakery, Branded, Coffee, Coffee beans, Drinking Chocolate, Flavours, Loose Tea, Packaged Chocolate, Tea
- **Unique Products (`product_id`):** 80
