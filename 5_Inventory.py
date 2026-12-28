
import streamlit as st
import pandas as pd
import plotly.express as px
from components.sidebar import render_sidebar
st.set_page_config(
    page_title="Inventory Management",
    page_icon="🏬",
    layout="wide"
)
render_sidebar()
st.title("🏬 Inventory Management")

df = pd.DataFrame({
    "Product": ["Rice", "Wheat", "Sugar", "Oil", "Tea"],
    "Available Stock": [150, 40, 20, 90, 10],
    "Minimum Stock": [50, 50, 30, 40, 25]
})

df["Stock Status"] = df.apply(
    lambda row: (
        "Low Stock"
        if row["Available Stock"] < row["Minimum Stock"]
        else "Available"
    ),
    axis=1
)

c1, c2 = st.columns(2)

c1.metric("Total Stock", df["Available Stock"].sum())

c2.metric(
    "Low Stock Products",
    (df["Stock Status"] == "Low Stock").sum()
)

st.divider()

fig = px.bar(
    df,
    x="Product",
    y=["Available Stock", "Minimum Stock"],
    barmode="group",
    title="Current Stock vs Minimum Stock"
)

st.plotly_chart(fig, use_container_width=True)

st.subheader("Inventory Records")

st.dataframe(df, use_container_width=True)

low_stock = df[df["Stock Status"] == "Low Stock"]

if not low_stock.empty:
    st.warning("Some products have low stock levels.")
    st.dataframe(low_stock, use_container_width=True)
else:
    st.success("All products have sufficient stock.")
