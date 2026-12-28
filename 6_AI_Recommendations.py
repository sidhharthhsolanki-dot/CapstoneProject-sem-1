from components.sidebar import render_sidebar
from components.metrics import render_kpis
import streamlit as st
import pandas as pd
st.set_page_config(
    page_title="AI Recommendations",
    page_icon="🤖",
    layout="wide"
)
render_sidebar()
st.title("🤖 Business Recommendations")
df = pd.DataFrame({
    "Product": ["Rice", "Wheat", "Sugar", "Oil", "Tea"],
    "Revenue": [50000, 35000, 20000, 45000, 30000],
    "Expenses": [30000, 20000, 15000, 25000, 28000]
})
df["Profit"] = df["Revenue"] - df["Expenses"]
df["Margin"] = (
    df["Profit"] / df["Revenue"] * 100
)
st.subheader("Generated Business Suggestions")
for _, row in df.iterrows():
    if row["Margin"] >= 30:
        st.success(
            f"{row['Product']}: Strong profit margin. "
            "Consider maintaining product quality and availability."
        )
    elif row["Margin"] >= 15:
        st.info(
            f"{row['Product']}: Moderate profit margin. "
            "Review purchasing and operating costs."
        )
    else:
        st.warning(
            f"{row['Product']}: Low profit margin. "
            "Investigate pricing and expenses."
        )
st.subheader("Profitability Overview")
st.dataframe(df, use_container_width=True)
