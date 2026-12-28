
import streamlit as st
import pandas as pd
import plotly.express as px

from components.sidebar import render_sidebar

st.set_page_config(
    page_title="Product Analysis",
    page_icon="📦",
    layout="wide"
)

render_sidebar()

st.title("📦 Product Performance Analysis")

# Sample Dataset
df = pd.DataFrame({
    "Product": ["Rice", "Wheat", "Sugar", "Oil", "Tea"],
    "Units Sold": [500, 350, 200, 300, 250],
    "Revenue": [50000, 35000, 20000, 45000, 30000],
    "Category": [
        "Grocery", "Grocery", "Grocery",
        "Food", "Beverages"
    ]
})

# Category Filter
category = st.selectbox(
    "Select Category",
    ["All"] + df["Category"].unique().tolist()
)

filtered = df.copy()

if category != "All":
    filtered = filtered[filtered["Category"] == category]

# Product KPIs
c1, c2 = st.columns(2)

c1.metric("Products", len(filtered))

c2.metric(
    "Units Sold",
    f"{filtered['Units Sold'].sum():,}"
)

# Revenue Bar Chart
fig = px.bar(
    filtered,
    x="Product",
    y="Revenue",
    color="Category",
    title="Product Revenue Comparison"
)

st.plotly_chart(fig, use_container_width=True)

# Revenue Treemap
fig = px.treemap(
    filtered,
    path=["Category", "Product"],
    values="Revenue",
    title="Product Revenue Distribution"
)

st.plotly_chart(fig, use_container_width=True)

# Product Data Table
st.subheader("Product Details")

st.dataframe(filtered, use_container_width=True)
