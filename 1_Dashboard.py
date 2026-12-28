import streamlit as st
import pandas as pd
import plotly.express as px
st.set_page_config(
    page_title="Dashboard Overview",
    page_icon="📊",
    layout="wide"
)
st.title("📊 Dashboard Overview")
st.write(
    "Get a complete overview of your business performance."
)
# Sample business data
data = {
    "Product": ["Rice", "Wheat", "Sugar", "Oil", "Tea"],
    "Revenue": [50000, 35000, 25000, 40000, 30000],
    "Expenses": [30000, 20000, 15000, 25000, 18000]
}
df = pd.DataFrame(data)
df["Profit"] = df["Revenue"] - df["Expenses"]
# Metrics
c1, c2, c3 = st.columns(3)
c1.metric("Total Revenue", f"₹{df.Revenue.sum():,}")
c2.metric("Total Expenses", f"₹{df.Expenses.sum():,}")
c3.metric("Total Profit", f"₹{df.Profit.sum():,}")
st.divider()
# Revenue chart
fig = px.bar(
    df,
    x="Product",
    y="Revenue",
    title="Product-wise Revenue",
    color="Product"
)
st.plotly_chart(fig, use_container_width=True)
# Profit chart
fig = px.pie(
    df,
    names="Product",
    values="Profit",
    title="Product-wise Profit Contribution"
)
st.plotly_chart(fig, use_container_width=True)
st.subheader("Business Data")
st.dataframe(df, use_container_width=True)