import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import plotly.express as px
from components.sidebar import render_sidebar

st.set_page_config(
    page_title="MSME Insight",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

def load_css():
    css_path = Path(__file__).parent / "assets" / "styles.css"

    if css_path.exists():
        with open(css_path, "r", encoding="utf-8") as file:
            st.markdown(
                f"<style>{file.read()}</style>",
                unsafe_allow_html=True
            )
    else:
        st.warning("CSS file not found: assets/styles.css")

# -------------------------------
# CUSTOM CSS
# -------------------------------

st.markdown("""
<style>

.main {
    background-color: #f5f7fc;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e8edf5;
}

[data-testid="stSidebar"] {
    background-color: #172b4d;
}

[data-testid="stSidebar"] * {
    color: white;
}

h1, h2, h3 {
    color: #172b4d;
}

</style>
""", unsafe_allow_html=True)

# -------------------------------
# SAMPLE DATA
# -------------------------------

@st.cache_data
def load_data():

    dates = pd.date_range(
        start="2026-01-01",
        periods=12,
        freq="MS"
    )

    df = pd.DataFrame({
        "Date": dates,
        "Revenue": [
            50000, 55000, 60000, 58000,
            65000, 70000, 75000, 72000,
            80000, 85000, 90000, 95000
        ],
        "Expenses": [
            30000, 32000, 35000, 34000,
            36000, 40000, 42000, 41000,
            44000, 46000, 48000, 50000
        ]
    })

    df["Profit"] = df["Revenue"] - df["Expenses"]

    return df


df = load_data()

# -------------------------------
# SIDEBAR
# -------------------------------

st.sidebar.title("📊 MSME INSIGHT")
st.sidebar.caption("Business Intelligence Platform")

st.sidebar.divider()

st.sidebar.success("Demo Business")

st.sidebar.write("Navigation")

st.sidebar.page_link(
    "app.py",
    label="Dashboard",
    icon="🏠"
)

st.sidebar.page_link(
    "pages/1_Dashboard.py",
    label="Dashboard Overview",
    icon="📊"
)

st.sidebar.page_link(
    "pages/2_Sales_Analytics.py",
    label="Sales Analytics",
    icon="📈"
)

st.sidebar.page_link(
    "pages/3_Profit_Analysis.py",
    label="Profit Analysis",
    icon="💰"
)

st.sidebar.page_link(
    "pages/4_Product_Analysis.py",
    label="Product Analysis",
    icon="📦"
)

st.sidebar.page_link(
    "pages/5_Inventory.py",
    label="Inventory",
    icon="🏬"
)

st.sidebar.page_link(
    "pages/6_AI_Recommendations.py",
    label="AI Recommendations",
    icon="🤖"
)

st.sidebar.page_link(
    "pages/7_Reports.py",
    label="Reports",
    icon="📄"
)

# -------------------------------
# MAIN DASHBOARD
# -------------------------------

st.title("MSME Business Dashboard")

st.write(
    "Monitor your business performance "
    "and make data-driven decisions."
)

st.divider()

# -------------------------------
# FILTERS
# -------------------------------

col1, col2 = st.columns(2)

with col1:
    selected_year = st.selectbox(
        "Select Year",
        [2026]
    )

with col2:
    selected_period = st.selectbox(
        "Select Period",
        ["All Months", "First Half", "Second Half"]
    )

filtered_df = df.copy()

if selected_period == "First Half":
    filtered_df = filtered_df[
        filtered_df["Date"].dt.month <= 6
    ]

elif selected_period == "Second Half":
    filtered_df = filtered_df[
        filtered_df["Date"].dt.month >= 7
    ]

# -------------------------------
# KPI METRICS
# -------------------------------

revenue = filtered_df["Revenue"].sum()
expenses = filtered_df["Expenses"].sum()
profit = filtered_df["Profit"].sum()

margin = (
    profit / revenue * 100
    if revenue > 0 else 0
)

st.subheader("Business Performance")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Revenue", f"₹{revenue:,.0f}")
c2.metric("Total Expenses", f"₹{expenses:,.0f}")
c3.metric("Net Profit", f"₹{profit:,.0f}")
c4.metric("Profit Margin", f"{margin:.2f}%")

st.divider()

# -------------------------------
# CHARTS
# -------------------------------

st.subheader("Financial Performance")

left, right = st.columns(2)

with left:

    fig = px.line(
        filtered_df,
        x="Date",
        y=["Revenue", "Expenses"],
        markers=True,
        title="Monthly Revenue vs Expenses"
    )

    st.plotly_chart(fig, use_container_width=True)

with right:

    fig = px.bar(
        filtered_df,
        x="Date",
        y="Profit",
        title="Monthly Profit"
    )

    st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# DATA TABLE
# -------------------------------

st.subheader("Monthly Business Records")

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True
)

st.caption(
    "MSME Insight | Frontend Development Phase | Demo Data"
)

st.set_page_config(
    page_title="MSME Insight",
    page_icon="📊",
    layout="wide"
)

load_css()