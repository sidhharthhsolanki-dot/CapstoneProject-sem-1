
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from models.sales_forecasting import (
    prepare_monthly_series,
    train_and_evaluate,
    forecast_future
)

st.set_page_config(
    page_title="Sales Forecasting | MSME Insight",
    page_icon="🔮",
    layout="wide"
)

st.title("🔮 Machine Learning Sales Forecasting")
st.caption(
    "Forecast future revenue and product demand using historical business data."
)

# ----------------------------------
# LOAD CLEANED DATA
# ----------------------------------

df = st.session_state.get("msme_cleaned_df")

if df is None or df.empty:
    st.warning(
        "No cleaned dataset found. Open Data Upload, upload your file, "
        "and click Clean Dataset first."
    )
    st.stop()

# ----------------------------------
# FORECAST SETTINGS
# ----------------------------------

st.sidebar.header("Forecast Settings")

target_label = st.sidebar.selectbox(
    "Forecast target",
    ["Revenue", "Quantity"]
)

products = ["All Products"] + sorted(
    df["Product"].dropna().astype(str).unique().tolist()
)

selected_product = st.sidebar.selectbox(
    "Select product",
    products
)

forecast_period = st.sidebar.slider(
    "Forecast horizon (months)",
    min_value=1,
    max_value=6,
    value=3
)

if target_label == "Revenue":
    unit_label = "₹"
    target_description = "Monthly Revenue Forecast"
else:
    unit_label = ""
    target_description = "Monthly Demand Forecast (Units)"

# ----------------------------------
# PREPARE DATA
# ----------------------------------

try:
    series = prepare_monthly_series(
        df,
        target=target_label,
        product=selected_product
    )

    model, evaluation, metrics = train_and_evaluate(series)

    future = forecast_future(
        series,
        model,
        periods=forecast_period
    )

except Exception as error:
    st.error(str(error))
    st.info(
        "Check that your uploaded data has valid dates, products, "
        "revenue and quantity values, with enough historical months."
    )
    st.stop()

# ----------------------------------
# HISTORICAL DATA
# ----------------------------------

st.subheader("1. Historical Business Data")

c1, c2, c3 = st.columns(3)

c1.metric("Historical Months", len(series))

c2.metric(
    "Average Monthly Value",
    f"{unit_label}{series.mean():,.2f}"
)

c3.metric(
    "Latest Month Value",
    f"{unit_label}{series.iloc[-1]:,.2f}"
)

st.line_chart(series)

# ----------------------------------
# MODEL PERFORMANCE
# ----------------------------------

st.divider()

st.subheader("2. Model Evaluation")

m1, m2, m3 = st.columns(3)

m1.metric(
    "MAE",
    f"{unit_label}{metrics['MAE']:,.2f}"
)

m2.metric(
    "RMSE",
    f"{unit_label}{metrics['RMSE']:,.2f}"
)

m3.metric(
    "R² Score",
    f"{metrics['R2']:.3f}"
    if pd.notna(metrics["R2"])
    else "Not available"
)

st.caption(
    "Metrics are calculated on the last portion of historical observations "
    "held out from model fitting. MAE and RMSE are prediction errors; "
    "lower values are generally better. R² can be negative."
)

# ----------------------------------
# ACTUAL VS PREDICTED
# ----------------------------------

st.subheader("3. Actual vs Predicted Values")

evaluation_chart = go.Figure()

evaluation_chart.add_trace(
    go.Scatter(
        x=evaluation["Date"],
        y=evaluation["Actual"],
        mode="lines+markers",
        name="Actual"
    )
)

evaluation_chart.add_trace(
    go.Scatter(
        x=evaluation["Date"],
        y=evaluation["Predicted"],
        mode="lines+markers",
        name="Predicted"
    )
)

evaluation_chart.update_layout(
    xaxis_title="Month",
    yaxis_title=f"{target_label} ({unit_label})",
    hovermode="x unified"
)

st.plotly_chart(
    evaluation_chart,
    use_container_width=True
)

st.dataframe(
    evaluation,
    use_container_width=True,
    hide_index=True
)

# ----------------------------------
# FUTURE FORECAST
# ----------------------------------

st.divider()

st.subheader("4. Future Sales Forecast")

forecast_chart = go.Figure()

forecast_chart.add_trace(
    go.Scatter(
        x=series.index,
        y=series.values,
        mode="lines+markers",
        name="Historical"
    )
)

forecast_chart.add_trace(
    go.Scatter(
        x=future["Date"],
        y=future["Forecast"],
        mode="lines+markers",
        name="Forecast",
        line=dict(dash="dash")
    )
)

forecast_chart.update_layout(
    title=target_description,
    xaxis_title="Month",
    yaxis_title=f"{target_label} ({unit_label})",
    hovermode="x unified"
)

st.plotly_chart(
    forecast_chart,
    use_container_width=True
)

st.dataframe(
    future,
    use_container_width=True,
    hide_index=True
)

# ----------------------------------
# FORECAST SUMMARY
# ----------------------------------

st.subheader("5. Forecast Summary")

total_forecast = future["Forecast"].sum()

average_forecast = future["Forecast"].mean()

a, b = st.columns(2)

a.metric(
    f"Total Forecast ({forecast_period} Months)",
    f"{unit_label}{total_forecast:,.2f}"
)

b.metric(
    "Average Forecast per Month",
    f"{unit_label}{average_forecast:,.2f}"
)

# ----------------------------------
# DOWNLOAD FORECAST
# ----------------------------------

st.divider()

st.subheader("6. Download Forecast Results")

download_data = future.copy()

download_data["Forecast"] = download_data["Forecast"].round(2)

csv = download_data.to_csv(index=False).encode("utf-8")

st.download_button(
    "Download Forecast CSV",
    data=csv,
    file_name="msme_sales_forecast.csv",
    mime="text/csv"
)

st.success("Forecast analysis completed.")
