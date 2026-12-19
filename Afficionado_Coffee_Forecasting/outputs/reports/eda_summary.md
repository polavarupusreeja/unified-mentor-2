# Exploratory Data Analysis (EDA) Summary

## A. General Metrics
- **Total Transactions:** 149,116
- **Total Revenue:** $698,812.33
- **Total Quantity Sold:** 214,470
- **Average Transaction Value:** $4.69
- **Stores:** 3
- **Product Categories:** 9
- **Unique Products (`product_detail`):** 80

## B. Time-of-Day Analysis
*(Note: Day-of-week and monthly trends are omitted because `transaction_date` is absent in the source dataset.)*

| Shift | Transactions | Quantity | Revenue |
| :--- | ---: | ---: | ---: |
| Morning (06:00-11:59) | 81,751 | 117,629 | $388,288.67 |
| Afternoon (12:00-16:59) | 44,427 | 63,840 | $204,720.83 |
| Evening (17:00-20:59) | 22,938 | 33,001 | $105,802.83 |

## C. Store Performance
| Store | Transactions | Quantity | Revenue | Avg Tx Value |
| :--- | ---: | ---: | ---: | ---: |
| Hell's Kitchen (ID 8) | 50,735 | 71,737 | $236,511.17 | $4.66 |
| Astoria (ID 3) | 50,599 | 70,991 | $232,243.91 | $4.59 |
| Lower Manhattan (ID 5) | 47,782 | 71,742 | $230,057.25 | $4.81 |

### Peak Demand Hours by Store
- **Astoria:** Peak transactions at **10:00** (5,291 tx); Peak revenue at **10:00** ($24,426.12)
- **Hell's Kitchen:** Peak transactions at **10:00** (6,957 tx); Peak revenue at **10:00** ($33,605.81)
- **Lower Manhattan:** Peak transactions at **10:00** (6,297 tx); Peak revenue at **10:00** ($30,641.46)

## D. Product Category Performance
| Category | Transactions | Quantity | Revenue |
| :--- | ---: | ---: | ---: |
| Coffee | 58,416 | 89,250 | $269,952.45 |
| Tea | 45,449 | 69,737 | $196,405.95 |
| Bakery | 22,796 | 23,214 | $82,315.64 |
| Drinking Chocolate | 11,468 | 17,457 | $72,416.00 |
| Coffee beans | 1,753 | 1,828 | $40,085.25 |
| Branded | 747 | 776 | $13,607.00 |
| Loose Tea | 1,210 | 1,210 | $11,213.60 |
| Flavours | 6,790 | 10,511 | $8,408.80 |
| Packaged Chocolate | 487 | 487 | $4,407.64 |

### Top 10 Products by Revenue
| Product | Category | Quantity | Revenue |
| :--- | :--- | ---: | ---: |
| Sustainably Grown Organic Lg | Drinking Chocolate | 4,453 | $21,151.75 |
| Dark chocolate Lg | Drinking Chocolate | 4,668 | $21,006.00 |
| Latte Rg | Coffee | 4,497 | $19,112.25 |
| Cappuccino Lg | Coffee | 4,151 | $17,641.75 |
| Morning Sunrise Chai Lg | Tea | 4,346 | $17,384.00 |
| Latte | Coffee | 4,602 | $17,257.50 |
| Jamaican Coffee River Lg | Coffee | 4,395 | $16,481.25 |
| Sustainably Grown Organic Rg | Drinking Chocolate | 4,329 | $16,233.75 |
| Cappuccino | Coffee | 4,266 | $15,997.50 |
| Brazilian Lg | Coffee | 4,317 | $15,109.50 |

### Lowest 10 Products by Revenue
| Product | Category | Quantity | Revenue |
| :--- | :--- | ---: | ---: |
| Dark chocolate | Packaged Chocolate | 118 | $755.20 |
| Earl Grey | Loose Tea | 142 | $1,270.90 |
| Spicy Eye Opener Chai | Loose Tea | 122 | $1,335.90 |
| Guatemalan Sustainably Grown | Coffee beans | 134 | $1,340.00 |
| Lemon Grass | Loose Tea | 152 | $1,360.40 |
| Traditional Blend Chai | Loose Tea | 153 | $1,369.35 |
| Peppermint | Loose Tea | 153 | $1,369.35 |
| English Breakfast | Loose Tea | 161 | $1,440.95 |
| Serenity Green Tea | Loose Tea | 159 | $1,470.75 |
| Morning Sunrise Chai | Loose Tea | 168 | $1,596.00 |
