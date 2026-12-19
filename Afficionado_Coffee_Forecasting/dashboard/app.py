"""
Streamlit Dashboard for Afficionado Coffee Roasters
Data-Driven Demand Analytics & Forecasting Readiness System.

Run with:
    streamlit run Afficionado_Coffee_Forecasting/dashboard/app.py
"""

from pathlib import Path
import sys
import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.time_series_analysis import has_valid_dates
from src.forecasting_models import run_dated_daily_forecasting

st.set_page_config(
    page_title="Afficionado Coffee Roasters | Demand Analytics",
    page_icon="☕",
    layout="wide",
)


@st.cache_data
def load_cleaned_data() -> pd.DataFrame:
    return pd.read_csv(PROJECT_ROOT / "dataset" / "cleaned_dataset.csv")


@st.cache_data
def load_model_comparison() -> pd.DataFrame:
    path = PROJECT_ROOT / "outputs" / "reports" / "hourly_model_comparison.csv"
    return pd.read_csv(path) if path.exists() else pd.DataFrame()


df = load_cleaned_data()

st.title("☕ Afficionado Coffee Roasters — Demand & Forecasting Dashboard")
st.caption("End-to-end transaction analytics, peak demand insights, and forecasting readiness.")

st.warning(
    "**Data Limitation Notice:** The source dataset contains `year` (2025) and `transaction_time` (`06:00:00`–`20:59:32`) "
    "but **no `transaction_date` column**. Daily/weekly/monthly trends and 1–30 day revenue forecasts are intentionally "
    "paused rather than fabricated. Upload a dated CSV in the *Forecasting & Readiness* tab to unlock daily forecasts."
)

# Sidebar Filters
st.sidebar.header("Filter Transactions")
stores = sorted(df["store_location"].unique().tolist())
selected_stores = st.sidebar.multiselect("Store Location", stores, default=stores)

categories = sorted(df["product_category"].unique().tolist())
selected_cats = st.sidebar.multiselect("Product Category", categories, default=categories)

shifts = sorted(df["time_of_day"].unique().tolist())
selected_shifts = st.sidebar.multiselect("Time of Day", shifts, default=shifts)

filtered = df[
    df["store_location"].isin(selected_stores)
    & df["product_category"].isin(selected_cats)
    & df["time_of_day"].isin(selected_shifts)
]

# Top KPIs
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total Revenue", f"${filtered['Revenue'].sum():,.2f}")
col2.metric("Transactions", f"{len(filtered):,}")
col3.metric("Units Sold", f"{int(filtered['transaction_qty'].sum()):,}")
avg_tx = filtered["Revenue"].mean() if len(filtered) > 0 else 0.0
col4.metric("Avg Tx Value", f"${avg_tx:.2f}")
peak_hr = int(filtered.groupby("transaction_hour")["transaction_id"].count().idxmax()) if len(filtered) > 0 else 0
col5.metric("Peak Hour", f"{peak_hr:02d}:00")

tab1, tab2, tab3, tab4 = st.tabs([
    "Hourly & Store Demand",
    "Product & Category Insights",
    "Staffing & Inventory",
    "Forecasting & Readiness",
])

with tab1:
    st.subheader("Hourly Transaction & Revenue Trends")
    if len(filtered) > 0:
        hourly_agg = (
            filtered.groupby("transaction_hour")
            .agg(Transactions=("transaction_id", "count"), Revenue=("Revenue", "sum"))
        )
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Transactions by Hour**")
            st.bar_chart(hourly_agg["Transactions"])
        with c2:
            st.markdown("**Revenue ($) by Hour**")
            st.line_chart(hourly_agg["Revenue"])

        st.subheader("Store Performance Comparison")
        store_agg = (
            filtered.groupby("store_location")
            .agg(
                Transactions=("transaction_id", "count"),
                Quantity=("transaction_qty", "sum"),
                Revenue=("Revenue", "sum"),
                Avg_Tx_Value=("Revenue", "mean"),
            )
            .round(2)
            .sort_values("Revenue", ascending=False)
        )
        st.dataframe(store_agg, use_container_width=True)
    else:
        st.info("No records match the selected filters.")

with tab2:
    st.subheader("Product Category & Top Products")
    if len(filtered) > 0:
        cat_agg = (
            filtered.groupby("product_category")
            .agg(Transactions=("transaction_id", "count"), Quantity=("transaction_qty", "sum"), Revenue=("Revenue", "sum"))
            .sort_values("Revenue", ascending=False)
        )
        st.bar_chart(cat_agg["Revenue"])
        st.dataframe(cat_agg, use_container_width=True)

        st.subheader("Top 10 Products by Revenue")
        top10 = (
            filtered.groupby(["product_detail", "product_category"])
            .agg(Quantity=("transaction_qty", "sum"), Revenue=("Revenue", "sum"))
            .sort_values("Revenue", ascending=False)
            .head(10)
        )
        st.dataframe(top10, use_container_width=True)

with tab3:
    st.subheader("Operational Staffing & Inventory Guidance")
    st.markdown(
        """
        Based on the observed 149,116 transactions:
        - **Morning Shift (`06:00–11:59`):** Drives **55.6%** of total revenue (`$388,288.67`). Schedule maximum barista coverage between **08:00 and 11:00**, peaking at **10:00 AM** across all three stores.
        - **Afternoon Shift (`12:00–16:59`):** Accounts for **29.3%** of revenue (`$204,720.83`). Transition to balanced mid-day staffing and restock bakery/milk/chai inventory after the 10:00 AM rush.
        - **Evening Shift (`17:00–20:59`):** Accounts for **15.1%** of revenue (`$105,802.83`). Use lean closing shifts and prioritize packaged/whole-bean/branded upsells.
        """
    )

with tab4:
    st.subheader("Intraday Hourly Model Benchmark (Without `transaction_date`)")
    comp_df = load_model_comparison()
    if not comp_df.empty:
        st.dataframe(comp_df, use_container_width=True)
        st.caption(
            "Evaluated on test hours 18:00–20:00 using chronological split (Train: 06:00–15:00, Val: 16:00–17:00). "
            "High WAPE (~87–90%) confirms that multi-day calendar history (`transaction_date`) is required for accurate forecasting."
        )

    st.divider()
    st.subheader("Unlock 1–30 Day Forecasts (Upload Dataset with `transaction_date`)")
    uploaded = st.file_uploader("Upload CSV containing `transaction_date`", type=["csv"])
    if uploaded is not None:
        up_df = pd.read_csv(uploaded)
        if has_valid_dates(up_df):
            if "Revenue" not in up_df.columns and {"transaction_qty", "unit_price"}.issubset(up_df.columns):
                up_df["Revenue"] = up_df["transaction_qty"] * up_df["unit_price"]
            if "transaction_hour" not in up_df.columns and "transaction_time" in up_df.columns:
                up_df["transaction_hour"] = pd.to_datetime(up_df["transaction_time"], format="%H:%M:%S", errors="coerce").dt.hour
            with st.spinner("Running chronological daily forecasting pipeline..."):
                res = run_dated_daily_forecasting(
                    up_df,
                    PROJECT_ROOT / "outputs" / "reports",
                    PROJECT_ROOT / "outputs" / "forecasts",
                )
            st.success("Daily forecasting completed!")
            st.dataframe(res["forecasts"], use_container_width=True)
            st.dataframe(res["comparison"], use_container_width=True)
        else:
            st.error("The uploaded CSV still lacks a valid `transaction_date` column.")
