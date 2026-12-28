
import streamlit as st
import pandas as pd
import plotly.express as px

from components.metrics import render_kpis

st.set_page_config(
    page_title="Sales Analytics",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Sales Analytics")
st.caption("Interactive business sales analysis")

# --------------------------------
# SAMPLE DATA
# --------------------------------

df = pd.DataFrame({
    "Month": [
        "January", "February", "March",
        "April", "May", "June",
        "July", "August", "September",
        "October", "November", "December"
    ],
    "Revenue": [
        50000, 55000, 60000, 58000,
        70000, 75000, 80000, 85000,
        82000, 90000, 95000, 100000
    ],
    "Expenses": [
        30000, 32000, 35000, 34000,
        40000, 42000, 45000, 46000,
        44000, 48000, 50000, 52000
    ],
    "Orders": [
        100, 110, 120, 115,
        140, 150, 160, 170,
        165, 180, 190, 200
    ]
})

df["Profit"] = df["Revenue"] - df["Expenses"]

# --------------------------------
# FILTERS
# --------------------------------

st.subheader("Filter Sales Data")

selected_months = st.multiselect(
    "Select Months",
    options=df["Month"].tolist(),
    default=df["Month"].tolist()
)

filtered = df[
    df["Month"].isin(selected_months)
].copy()

if filtered.empty:
    st.warning("Select at least one month.")
    st.stop()

# --------------------------------
# KPI CARDS
# --------------------------------

revenue = filtered["Revenue"].sum()
expenses = filtered["Expenses"].sum()
profit = filtered["Profit"].sum()

margin = (
    profit / revenue * 100
    if revenue > 0 else 0
)

render_kpis(
    revenue,
    expenses,
    profit,
    margin
)

st.divider()

# --------------------------------
# REVENUE TREND
# --------------------------------

st.subheader("Revenue Trend")

fig1 = px.line(
    filtered,
    x="Month",
    y="Revenue",
    markers=True,
    title="Monthly Revenue Trend",
    hover_data=["Expenses", "Profit"]
)

fig1.update_layout(
    hovermode="x unified",
    xaxis_title="Month",
    yaxis_title="Revenue (₹)"
)

st.plotly_chart(
    fig1,
    use_container_width=True,
    key="sales_revenue_chart"
)

# --------------------------------
# REVENUE VS EXPENSES
# --------------------------------

st.subheader("Revenue vs Expenses")

chart_data = filtered.melt(
    id_vars="Month",
    value_vars=["Revenue", "Expenses"],
    var_name="Financial Metric",
    value_name="Amount"
)

fig2 = px.bar(
    chart_data,
    x="Month",
    y="Amount",
    color="Financial Metric",
    barmode="group",
    hover_data=["Amount"],
    title="Monthly Revenue and Expenses"
)

st.plotly_chart(
    fig2,
    use_container_width=True,
    key="revenue_expenses_chart"
)

# --------------------------------
# ORDER ANALYSIS
# --------------------------------

st.subheader("Monthly Orders")

fig3 = px.bar(
    filtered,
    x="Month",
    y="Orders",
    text="Orders",
    title="Monthly Order Volume"
)

st.plotly_chart(
    fig3,
    use_container_width=True,
    key="orders_chart"
)

# --------------------------------
# DATA TABLE
# --------------------------------

st.subheader("Sales Records")

st.dataframe(
    filtered,
    use_container_width=True,
    hide_index=True
)
