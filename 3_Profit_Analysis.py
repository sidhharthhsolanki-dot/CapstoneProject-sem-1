import streamlit as st
import pandas as pd
import plotly.express as px
from components.sidebar import render_sidebar
from components.metrics import render_kpis
st.set_page_config(
    page_title="Profit Analysis",
    page_icon="💰",
    layout="wide"
)
render_sidebar()
st.title("💰 Profit Analysis")
data = {
    "Product": ["Rice", "Wheat", "Sugar", "Oil", "Tea"],
    "Revenue": [50000, 35000, 25000, 40000, 30000],
    "Expenses": [30000, 20000, 15000, 25000, 18000]
}
df = pd.DataFrame(data)
df["Profit"] = df["Revenue"] - df["Expenses"]
df["Profit Margin"] = (
    df["Profit"] / df["Revenue"] * 100
)
# KPIs
c1, c2, c3 = st.columns(3)
c1.metric("Revenue", f"₹{df.Revenue.sum():,}")
c2.metric("Expenses", f"₹{df.Expenses.sum():,}")
c3.metric("Profit", f"₹{df.Profit.sum():,}")
st.divider()

# Product profitability

fig = px.bar(
    df,
    x="Product",
    y="Profit",
    color="Profit",
    title="Product-wise Profit"
)
st.plotly_chart(fig, use_container_width=True)
# Margin chart
fig = px.bar(
    df,
    x="Product",
    y="Profit Margin",
    title="Product-wise Profit Margin (%)"
)
st.plotly_chart(fig, use_container_width=True)
st.dataframe(df, use_container_width=True)
