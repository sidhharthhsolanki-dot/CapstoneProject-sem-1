
import streamlit as st
import pandas as pd
import plotly.express as px

from analytics.business_analytics import (
    prepare_analytics_data,
    calculate_kpis,
    monthly_analysis,
    product_analysis,
    category_analysis,
    generate_business_insights
)

st.set_page_config(
    page_title="Advanced Business Analytics",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Advanced Business Analytics")
st.caption("Understand sales, profitability, costs and business performance.")

# ---------------------------------
# LOAD CLEANED DATA
# ---------------------------------

df = st.session_state.get("msme_cleaned_df")

if df is None or df.empty:
    st.warning(
        "No cleaned dataset found. Please upload and clean a dataset "
        "from the Data Upload page first."
    )
    st.stop()

try:
    data = prepare_analytics_data(df)
except Exception as error:
    st.error(f"Unable to prepare analytics: {error}")
    st.stop()

# ---------------------------------
# FILTERS
# ---------------------------------

st.sidebar.header("Analytics Filters")

years = sorted(data["Year"].dropna().unique().tolist())

selected_years = st.sidebar.multiselect(
    "Select year",
    years,
    default=years
)

available_categories = sorted(
    data["Category"].dropna().unique().tolist()
)

selected_categories = st.sidebar.multiselect(
    "Select category",
    available_categories,
    default=available_categories
)

filtered = data[
    data["Year"].isin(selected_years) &
    data["Category"].isin(selected_categories)
].copy()

if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# ---------------------------------
# KPI CARDS
# ---------------------------------

kpis = calculate_kpis(filtered)

st.subheader("Business Performance")

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric(
    "Total Revenue",
    f"₹{kpis['revenue']:,.0f}"
)

c2.metric(
    "Total Expenses",
    f"₹{kpis['expenses']:,.0f}"
)

c3.metric(
    "Net Profit",
    f"₹{kpis['profit']:,.0f}"
)

c4.metric(
    "Profit Margin",
    f"{kpis['margin']:.2f}%"
)

c5.metric(
    "Units Sold",
    f"{kpis['quantity']:,.0f}"
)

st.divider()

# ---------------------------------
# ANALYSIS TABLES
# ---------------------------------

monthly = monthly_analysis(filtered)
products = product_analysis(filtered)
categories = category_analysis(filtered)

# ---------------------------------
# REVENUE AND PROFIT TRENDS
# ---------------------------------

st.subheader("1. Revenue and Profit Trends")

fig = px.line(
    monthly,
    x="Month",
    y=["Revenue", "Expenses", "Profit"],
    markers=True,
    title="Monthly Revenue, Expenses and Profit",
    labels={
        "value": "Amount (₹)",
        "Month": "Month",
        "variable": "Financial Metric"
    }
)

st.plotly_chart(fig, use_container_width=True)

# ---------------------------------
# PRODUCT PERFORMANCE
# ---------------------------------

st.subheader("2. Product Performance")

left, right = st.columns(2)

with left:
    fig_product = px.bar(
        products.head(10),
        x="Product",
        y="Revenue",
        title="Top 10 Products by Revenue",
        text_auto=".2s"
    )

    st.plotly_chart(
        fig_product,
        use_container_width=True
    )

with right:
    fig_profit = px.bar(
        products.sort_values(
            "Profit",
            ascending=False
        ).head(10),
        x="Product",
        y="Profit",
        title="Top 10 Products by Profit",
        text_auto=".2s"
    )

    st.plotly_chart(
        fig_profit,
        use_container_width=True
    )

# ---------------------------------
# CATEGORY PERFORMANCE
# ---------------------------------

st.subheader("3. Category Analysis")

left, right = st.columns(2)

with left:
    fig_category = px.pie(
        categories,
        names="Category",
        values="Revenue",
        hole=0.45,
        title="Revenue Contribution by Category"
    )

    st.plotly_chart(
        fig_category,
        use_container_width=True
    )

with right:
    fig_category_profit = px.bar(
        categories,
        x="Category",
        y="Profit",
        title="Profit by Category",
        text_auto=".2s"
    )

    st.plotly_chart(
        fig_category_profit,
        use_container_width=True
    )

# ---------------------------------
# PROFIT MARGIN ANALYSIS
# ---------------------------------

st.subheader("4. Product Profit Margin")

fig_margin = px.bar(
    products.sort_values(
        "Profit_Margin",
        ascending=False
    ),
    x="Product",
    y="Profit_Margin",
    title="Profit Margin by Product",
    labels={
        "Profit_Margin": "Profit Margin (%)"
    }
)

fig_margin.add_hline(
    y=10,
    line_dash="dash",
    annotation_text="10% reference"
)

st.plotly_chart(
    fig_margin,
    use_container_width=True
)

# ---------------------------------
# MONTHLY GROWTH
# ---------------------------------

st.subheader("5. Monthly Revenue Growth")

growth_data = monthly.dropna(subset=["Growth"])

if not growth_data.empty:
    fig_growth = px.bar(
        growth_data,
        x="Month",
        y="Growth",
        title="Month-on-Month Revenue Growth (%)",
        text_auto=".2f"
    )

    fig_growth.add_hline(y=0, line_dash="dash")

    st.plotly_chart(
        fig_growth,
        use_container_width=True
    )
else:
    st.info("At least two months of data are required for growth analysis.")

# ---------------------------------
# BUSINESS INSIGHTS
# ---------------------------------

st.subheader("6. Automated Business Insights")

insights = generate_business_insights(
    filtered,
    products,
    monthly
)

for insight in insights:
    st.info("💡 " + insight)

# ---------------------------------
# DETAILED PRODUCT TABLE
# ---------------------------------

st.subheader("7. Detailed Product Analytics")

st.dataframe(
    products,
    use_container_width=True,
    hide_index=True
)

# ---------------------------------
# DOWNLOAD ANALYTICS
# ---------------------------------

st.subheader("8. Download Analytical Results")

csv = products.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Product Analytics CSV",
    data=csv,
    file_name="msme_product_analytics.csv",
    mime="text/csv"
)

st.success("Advanced business analytics loaded successfully.")
