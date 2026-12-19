# ☕ Afficionado Coffee Roasters
## Data-Driven Forecasting & Peak Demand Prediction

### 📌 Project Overview

This project focuses on developing a data-driven sales forecasting and peak demand prediction system for Afficionado Coffee Roasters using Python, Machine Learning, and Time-Series Analysis.

The main goal is to analyze historical coffee shop transaction data, identify customer demand patterns, forecast future sales, and help individual stores make better business decisions.

### 🎯 Problem Statement

Coffee shop demand changes throughout the day and across different store locations.

- Morning hours may experience sudden demand spikes.
- Customer demand varies between store locations.
- Overestimating demand can increase inventory waste.
- Underestimating demand can affect customer satisfaction.

This project uses historical transaction data and forecasting techniques to support proactive business planning.

### 🚀 Project Objectives

- Forecast daily sales and revenue.
- Analyze hourly customer demand.
- Predict future demand for individual stores.
- Identify peak-demand periods.
- Analyze product category performance.
- Compare multiple forecasting models.
- Support inventory and staff planning decisions.

### 📂 Dataset Description

The dataset contains coffee shop transaction information with the following fields:

| Column | Description |
|---|---|
| transaction_id | Unique transaction identifier |
| year | Transaction year |
| transaction_time | Transaction time |
| transaction_qty | Quantity purchased |
| unit_price | Price per unit |
| store_id | Store identifier |
| store_location | Store location |
| product_id | Product identifier |
| product_category | Product category |
| product_type | Product type |
| product_detail | Product details |

**Note:** Daily and weekly forecasting requires a valid transaction date. Forecasting granularity will depend on the date information available in the original dataset.

### 🛠️ Technologies Used

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Scikit-learn
- Statsmodels
- Prophet (if applicable)
- Streamlit
- Jupyter Notebook
- Git & GitHub

### 📊 Project Workflow

1. Data Collection and Understanding
2. Data Cleaning and Preprocessing
3. Exploratory Data Analysis (EDA)
4. Time-Series Data Construction
5. Feature Engineering
6. Forecasting Model Development
7. Model Evaluation and Comparison
8. Peak Demand Analysis
9. Interactive Dashboard Development
10. Business Recommendations

### 🤖 Machine Learning & Forecasting Models

The project explores the following forecasting approaches:

**Baseline Models**
- Naive Forecast
- Moving Average

**Statistical Models**
- ARIMA
- SARIMA
- Exponential Smoothing

**Advanced Models**
- Prophet
- Random Forest Regressor
- Gradient Boosting Regressor

Models will be evaluated based on data suitability and actual test performance.

### 📈 Model Evaluation Metrics

- MAE – Mean Absolute Error
- RMSE – Root Mean Squared Error
- MAPE – Mean Absolute Percentage Error
- WAPE – Weighted Absolute Percentage Error
- Peak Demand Capture Rate
- Revenue Forecast Error

### 📊 Streamlit Dashboard

The interactive dashboard is designed to provide:

- Business performance overview
- Store-wise sales analysis
- Hourly demand analysis
- Sales forecasting
- Peak demand identification
- Forecasting model comparison
- Business recommendations

### 📁 Project Structure

```text
Afficionado_Coffee_Forecasting/
│
├── dataset/
│   ├── original_dataset.csv
│   └── cleaned_dataset.csv
│
├── notebooks/
│   └── exploratory_data_analysis.ipynb
│
├── src/
│   ├── data_cleaning.py
│   ├── feature_engineering.py
│   ├── time_series_analysis.py
│   ├── forecasting_models.py
│   ├── model_evaluation.py
│   └── visualizations.py
│
├── dashboard/
│   └── app.py
│
├── models/
├── outputs/
├── reports/
│   ├── research_paper.md
│   ├── executive_summary.md
│   └── business_recommendations.md
│
├── requirements.txt
├── README.md
└── .gitignore
```

### ⚙️ Installation and Setup

**Step 1: Clone the repository**

```bash
git clone https://github.com/polavarupusreeja/unified-mentor-2.git
```

**Step 2: Navigate to the project directory**

```bash
cd unified-mentor-2/Afficionado_Coffee_Forecasting
```

**Step 3: Create a virtual environment**

```bash
python -m venv .venv
```

**Step 4: Activate the virtual environment**

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

**Step 5: Install dependencies**

```bash
pip install -r requirements.txt
```

**Step 6: Run the Streamlit dashboard**

```bash
streamlit run dashboard/app.py
```

### 💡 Expected Business Benefits

- Better demand forecasting.
- Improved store-level planning.
- More informed inventory decisions.
- Better employee scheduling.
- Identification of peak business hours.
- Data-driven operational decisions.

These are intended benefits; actual improvements require validation using operational data.

### 🔮 Future Scope

- Real-time demand prediction.
- Automated inventory recommendations.
- Integration with live Point-of-Sale systems.
- Advanced deep-learning forecasting models.
- Automated store-level staffing recommendations.

### 👩‍💻 Project Information

**Project Title:** Data-Driven Forecasting & Peak Demand Prediction for Afficionado Coffee Roasters

**Organization:** Unified Mentor

**Domain:** Data Analytics & Machine Learning

**Project Type:** End-to-End Data Science Project

### 🏁 Conclusion

This project aims to transform historical coffee shop transaction data into meaningful business insights using data analytics and forecasting techniques.

By predicting future demand and identifying peak business periods, Afficionado Coffee Roasters can make more informed decisions regarding sales, inventory, and store operations.

---

**Developed as part of the Unified Mentor Data Science Internship Project.**
