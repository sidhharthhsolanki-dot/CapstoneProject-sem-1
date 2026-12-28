import streamlit as st
import pandas as pd
import plotly.express as px
import io

st.set_page_config(
    page_title="MSME Insight",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #f5f7fc;
}
.block-container {
    padding-top: 1.5rem;
}
[data-testid="stSidebar"] {
    background-color: white;
}
h1, h2, h3 {
    color: #10234b;
}
div[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e5e9f2;
}
div[data-testid="stMetricValue"] {
    color: #10234b;
}
.stButton button {
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# SAMPLE DATA
# =====================================================

@st.cache_data
def create_sample_data():

    data = {
        "Date": pd.date_range(
            start="2026-01-01",
            periods=12,
            freq="MS"
        ),
        "Product": [
            "Product A", "Product B", "Product C",
            "Product A", "Product B", "Product C",
            "Product A", "Product B", "Product C",
            "Product A", "Product B", "Product C"
        ],
        "Category": [
            "Electronics", "Clothing", "Food",
            "Electronics", "Clothing", "Food",
            "Electronics", "Clothing", "Food",
            "Electronics", "Clothing", "Food"
        ],
        "Quantity": [
            100, 150, 200, 120, 170, 220,
            130, 180, 230, 150, 190, 250
        ],
        "Revenue": [
            150000, 120000, 90000,
            180000, 140000, 110000,
            200000, 160000, 125000,
            230000, 175000, 145000
        ],
        "Expenses": [
            90000, 75000, 65000,
            100000, 85000, 70000,
            110000, 90000, 80000,
            120000, 95000, 85000
        ],
        "Stock": [
            80, 45, 20, 75, 40, 18,
            70, 35, 15, 65, 30, 12
        ]
    }

    return pd.DataFrame(data)


# =====================================================
# DATA PROCESSING
# =====================================================

def clean_number(series):

    return pd.to_numeric(
        series.astype(str)
        .str.replace(",", "", regex=False)
        .str.replace("₹", "", regex=False)
        .str.replace("Rs.", "", regex=False)
        .str.strip(),
        errors="coerce"
    ).fillna(0)


def process_data(df, mapping):

    result = pd.DataFrame(index=df.index)

    for field, column in mapping.items():

        if column != "Not mapped":
            result[field] = df[column]

    # Default values

    defaults = {
        "Date": pd.NaT,
        "Product": "Unknown Product",
        "Category": "Other",
        "Quantity": 1,
        "Stock": 0,
        "Expenses": 0,
        "Revenue": 0,
        "Unit Cost": 0
    }

    for column, default in defaults.items():

        if column not in result:
            result[column] = default

    # Clean date

    result["Date"] = pd.to_datetime(
        result["Date"],
        errors="coerce"
    )

    # Clean numerical columns

    numeric_columns = [
        "Revenue", "Expenses", "Quantity",
        "Stock", "Unit Cost"
    ]

    for col in numeric_columns:
        result[col] = clean_number(result[col])

    # Derive expenses from unit cost

    if (
        mapping["Unit Cost"] != "Not mapped"
        and mapping["Expenses"] == "Not mapped"
    ):
        result["Expenses"] = (
            result["Quantity"] * result["Unit Cost"]
        )

    # Clean categorical columns

    result["Product"] = (
        result["Product"]
        .fillna("Unknown Product")
        .astype(str)
    )

    result["Category"] = (
        result["Category"]
        .fillna("Other")
        .astype(str)
    )

    # Calculate profit

    result["Profit"] = (
        result["Revenue"] - result["Expenses"]
    )

    # Calculate profit margin

    result["Profit Margin"] = (
        result["Profit"] /
        result["Revenue"].replace(0, pd.NA)
    ).fillna(0) * 100

    return result


# =====================================================
# SIDEBAR NAVIGATION
# =====================================================

with st.sidebar:

    st.markdown("# 📊 MSME Insight")
    st.caption("Business Intelligence Platform")

    st.divider()

    page = st.radio(
        "MAIN MENU",
        [
            "🏠 Dashboard",
            "📈 Analytics",
            "📦 Inventory",
            "💡 Recommendations",
            "📄 Reports"
        ]
    )

    st.divider()

    st.markdown("### 📂 Data Management")

    uploaded_file = st.file_uploader(
        "Upload Business Data",
        type=["csv", "xlsx"]
    )

    st.caption("Supported formats: CSV and Excel")

    st.divider()

    st.info("Grow Smarter, Grow Bigger 🚀")


# =====================================================
# LOAD DATA
# =====================================================

if uploaded_file is not None:

    try:

        if uploaded_file.name.endswith(".csv"):
            raw_df = pd.read_csv(uploaded_file)
        else:
            raw_df = pd.read_excel(uploaded_file)

        st.sidebar.success("File uploaded successfully!")

    except Exception as e:

        st.error(f"File reading error: {e}")
        st.stop()

else:

    raw_df = create_sample_data()


if raw_df.empty:
    st.warning("Your uploaded dataset is empty.")
    st.stop()


# =====================================================
# COLUMN MAPPING
# =====================================================

st.sidebar.markdown("### ⚙️ Column Mapping")

available_columns = ["Not mapped"] + raw_df.columns.tolist()


def select_column(label, default_names):

    default_index = 0

    for name in default_names:

        if name in raw_df.columns:
            default_index = available_columns.index(name)
            break

    return st.sidebar.selectbox(
        label,
        available_columns,
        index=default_index,
        key=f"mapping_{label}"
    )


mapping = {

    "Date": select_column(
        "Date Column",
        ["Date", "Order Date", "Transaction Date"]
    ),

    "Product": select_column(
        "Product Column",
        ["Product", "Product Name", "Item"]
    ),

    "Category": select_column(
        "Category Column",
        ["Category", "Product Category"]
    ),

    "Quantity": select_column(
        "Quantity Column",
        ["Quantity", "Qty", "Units Sold"]
    ),

    "Revenue": select_column(
        "Revenue Column",
        ["Revenue", "Sales", "Total Sales"]
    ),

    "Expenses": select_column(
        "Expenses Column",
        ["Expenses", "Cost", "Total Expenses"]
    ),

    "Unit Cost": select_column(
        "Unit Cost Column",
        ["Unit Cost", "Purchase Price"]
    ),

    "Stock": select_column(
        "Stock Column",
        ["Stock", "Available Stock"]
    )
}

df = process_data(raw_df, mapping)


# =====================================================
# FILTERS
# =====================================================

st.sidebar.divider()
st.sidebar.markdown("### 🔍 Dashboard Filters")

filtered_df = df.copy()

if filtered_df["Date"].notna().any():

    min_date = filtered_df["Date"].min().date()
    max_date = filtered_df["Date"].max().date()

    date_range = st.sidebar.date_input(
        "Select Date Range",
        value=(min_date, max_date)
    )

    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:

        start_date, end_date = date_range

        filtered_df = filtered_df[
            (filtered_df["Date"].dt.date >= start_date) &
            (filtered_df["Date"].dt.date <= end_date)
        ]


products = sorted(filtered_df["Product"].unique().tolist())

selected_products = st.sidebar.multiselect(
    "Select Products",
    products,
    default=products
)

filtered_df = filtered_df[
    filtered_df["Product"].isin(selected_products)
]

categories = sorted(filtered_df["Category"].unique().tolist())

selected_categories = st.sidebar.multiselect(
    "Select Categories",
    categories,
    default=categories
)

filtered_df = filtered_df[
    filtered_df["Category"].isin(selected_categories)
]


if filtered_df.empty:

    st.warning("No data available for the selected filters.")

    if st.button("Reset Filters"):
        st.rerun()

    st.stop()


# =====================================================
# BUSINESS METRICS
# =====================================================

revenue = filtered_df["Revenue"].sum()
expenses = filtered_df["Expenses"].sum()
profit = filtered_df["Profit"].sum()

margin = (
    (profit / revenue) * 100
    if revenue != 0 else 0
)

total_orders = len(filtered_df)
units_sold = filtered_df["Quantity"].sum()


def currency(value):
    return f"₹{value:,.0f}"


# =====================================================
# COMMON AGGREGATED DATA
# =====================================================

chart_df = filtered_df.dropna(subset=["Date"]).copy()

chart_df["Month"] = (
    chart_df["Date"].dt.to_period("M").astype(str)
)

monthly = (
    chart_df.groupby("Month")
    .agg(
        Revenue=("Revenue", "sum"),
        Expenses=("Expenses", "sum"),
        Profit=("Profit", "sum")
    )
    .reset_index()
    .sort_values("Month")
)

product = (
    filtered_df.groupby("Product")
    .agg(
        Revenue=("Revenue", "sum"),
        Expenses=("Expenses", "sum"),
        Profit=("Profit", "sum"),
        Quantity=("Quantity", "sum")
    )
    .reset_index()
)

category = (
    filtered_df.groupby("Category")
    .agg(
        Revenue=("Revenue", "sum"),
        Expenses=("Expenses", "sum"),
        Profit=("Profit", "sum")
    )
    .reset_index()
)


# =====================================================
# HEADER
# =====================================================

st.title("📊 MSME Insight")

st.markdown(
    "### AI-Powered Business Intelligence & Profit Optimization"
)

st.caption(
    "Monitor performance | Discover opportunities | Improve profitability"
)

st.divider()


# =====================================================
# DASHBOARD
# =====================================================

if page == "🏠 Dashboard":

    st.subheader("Welcome, Business Owner! 👋")

    st.write("Your complete business performance at a glance.")

    # KPI CARDS

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("💰 Revenue", currency(revenue))
    col2.metric("💸 Expenses", currency(expenses))
    col3.metric("🏆 Net Profit", currency(profit))
    col4.metric("📊 Profit Margin", f"{margin:.2f}%")

    col5, col6, col7, col8 = st.columns(4)

    col5.metric("Transactions", f"{total_orders:,}")
    col6.metric("Units Sold", f"{units_sold:,.0f}")
    col7.metric("Products", filtered_df["Product"].nunique())
    col8.metric("Categories", filtered_df["Category"].nunique())

    st.divider()

    # ROW 1: SALES AND FINANCIAL PERFORMANCE

    st.subheader("📈 Sales & Financial Performance")

    col1, col2 = st.columns(2)

    with col1:

        if not monthly.empty:

            fig = px.line(
                monthly,
                x="Month",
                y=["Revenue", "Expenses", "Profit"],
                markers=True,
                title="Monthly Revenue, Expenses & Profit",
                template="plotly_white"
            )

            fig.update_layout(hovermode="x unified")

            st.plotly_chart(fig, use_container_width=True)

        else:

            st.info("Date column required for monthly trends.")

    with col2:

        if not monthly.empty:

            fig = px.bar(
                monthly,
                x="Month",
                y=["Revenue", "Expenses"],
                barmode="group",
                title="Monthly Revenue vs Expenses",
                template="plotly_white"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:

            st.info("Date column required for monthly comparison.")

    # ROW 2: PROFITABILITY ANALYSIS

    st.subheader("💰 Profitability Analysis")

    col1, col2 = st.columns(2)

    with col1:

        fig = px.bar(
            product.sort_values("Profit"),
            x="Product",
            y="Profit",
            color="Profit",
            title="Product-wise Profit Comparison",
            template="plotly_white"
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:

        fig = px.pie(
            category,
            names="Category",
            values="Revenue",
            hole=0.5,
            title="Category-wise Revenue Contribution",
            template="plotly_white"
        )

        st.plotly_chart(fig, use_container_width=True)

    # ROW 3: PRODUCT PERFORMANCE

    st.subheader("📦 Product Performance")

    col1, col2 = st.columns(2)

    with col1:

        # FIXED TREEMAP

        treemap_data = product[
            product["Revenue"] > 0
        ].copy()

        if not treemap_data.empty:

            fig = px.treemap(
                treemap_data,
                path=["Product"],
                values="Revenue",
                color="Profit",
                title="Product Revenue Treemap",
                template="plotly_white"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:

            st.info(
                "No positive revenue data available for the treemap."
            )

    with col2:

        # FIXED SCATTER PLOT

        scatter_data = product[
            product["Revenue"] >= 0
        ].copy()

        scatter_data["Profit_Size"] = (
            scatter_data["Profit"].abs()
        )

        if not scatter_data.empty:

            fig = px.scatter(
                scatter_data,
                x="Quantity",
                y="Revenue",
                size="Profit_Size",
                color="Product",
                hover_name="Product",
                title="Sales Quantity vs Revenue",
                template="plotly_white"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:

            st.info("No data available for the scatter chart.")

    # ROW 4: BUSINESS INSIGHTS

    st.subheader("📊 Business Insights")

    col1, col2 = st.columns(2)

    with col1:

        fig = px.bar(
            product,
            x="Product",
            y="Quantity",
            color="Product",
            title="Product-wise Units Sold",
            template="plotly_white"
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:

        fig = px.bar(
            category,
            x="Category",
            y="Profit",
            color="Profit",
            title="Category-wise Profit",
            template="plotly_white"
        )

        st.plotly_chart(fig, use_container_width=True)

    # ROW 5: MONTHLY GROWTH

    if len(monthly) > 1:

        st.subheader("📈 Monthly Growth Analysis")

        monthly["Growth"] = (
            monthly["Revenue"].pct_change() * 100
        )

        fig = px.bar(
            monthly,
            x="Month",
            y="Growth",
            color="Growth",
            title="Month-on-Month Revenue Growth (%)",
            template="plotly_white"
        )

        st.plotly_chart(fig, use_container_width=True)

    # BUSINESS SUGGESTIONS

    st.divider()

    best = product.loc[product["Profit"].idxmax()]
    worst = product.loc[product["Profit"].idxmin()]

    st.subheader("💡 Business Intelligence")

    st.success(
        f"Your most profitable product is {best['Product']} "
        f"with profit of {currency(best['Profit'])}."
    )

    st.warning(
        f"Review {worst['Product']}. Its recorded profit is "
        f"{currency(worst['Profit'])}."
    )


# =====================================================
# ADVANCED ANALYTICS
# =====================================================

elif page == "📈 Analytics":

    st.title("📈 Advanced Business Analytics")

    st.write(
        "Explore detailed business performance using interactive charts."
    )

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Sales Analytics",
        "Profit Analytics",
        "Product Analytics",
        "Category Analytics",
        "Correlation Analysis"
    ])

    # SALES ANALYTICS

    with tab1:

        st.subheader("Sales Performance")

        if not monthly.empty:

            fig = px.area(
                monthly,
                x="Month",
                y="Revenue",
                title="Revenue Area Chart",
                template="plotly_white"
            )

            st.plotly_chart(fig, use_container_width=True)

            fig = px.line(
                monthly,
                x="Month",
                y="Revenue",
                markers=True,
                title="Monthly Revenue Trend",
                template="plotly_white"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:

            st.info("Map a Date column to view sales trends.")

        fig = px.histogram(
            filtered_df,
            x="Revenue",
            nbins=20,
            title="Revenue Distribution",
            template="plotly_white"
        )

        st.plotly_chart(fig, use_container_width=True)

    # PROFIT ANALYTICS

    with tab2:

        st.subheader("Profitability Dashboard")

        product_profit = (
            filtered_df.groupby("Product")
            .agg(
                Revenue=("Revenue", "sum"),
                Expenses=("Expenses", "sum"),
                Profit=("Profit", "sum")
            )
            .reset_index()
        )

        product_profit["Margin"] = (
            product_profit["Profit"] /
            product_profit["Revenue"].replace(0, pd.NA) * 100
        ).fillna(0)

        fig = px.bar(
            product_profit,
            x="Product",
            y=["Revenue", "Expenses", "Profit"],
            barmode="group",
            title="Revenue, Expenses and Profit",
            template="plotly_white"
        )

        st.plotly_chart(fig, use_container_width=True)

        fig = px.bar(
            product_profit,
            x="Product",
            y="Margin",
            color="Margin",
            title="Product-wise Profit Margin (%)",
            template="plotly_white"
        )

        st.plotly_chart(fig, use_container_width=True)

        fig = px.box(
            filtered_df,
            x="Product",
            y="Profit",
            color="Product",
            title="Profit Distribution by Product",
            template="plotly_white"
        )

        st.plotly_chart(fig, use_container_width=True)

    # PRODUCT ANALYTICS

    with tab3:

        st.subheader("Product Performance")

        product_analysis = (
            filtered_df.groupby("Product")
            .agg(
                Revenue=("Revenue", "sum"),
                Expenses=("Expenses", "sum"),
                Profit=("Profit", "sum"),
                Quantity=("Quantity", "sum")
            )
            .reset_index()
        )

        selected_metric = st.selectbox(
            "Select Product Metric",
            ["Revenue", "Expenses", "Profit", "Quantity"]
        )

        fig = px.bar(
            product_analysis,
            x="Product",
            y=selected_metric,
            color=selected_metric,
            title=f"Product-wise {selected_metric}",
            template="plotly_white"
        )

        st.plotly_chart(fig, use_container_width=True)

        # FIXED PRODUCT TREEMAP

        treemap_data = product_analysis[
            product_analysis["Revenue"] > 0
        ].copy()

        if not treemap_data.empty:

            fig = px.treemap(
                treemap_data,
                path=["Product"],
                values="Revenue",
                color="Profit",
                title="Product Contribution Treemap",
                template="plotly_white"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:

            st.info("No positive revenue data available for the treemap.")

        st.dataframe(
            product_analysis,
            use_container_width=True,
            hide_index=True
        )

    # CATEGORY ANALYTICS

    with tab4:

        st.subheader("Category Performance")

        category_analysis = (
            filtered_df.groupby("Category")
            .agg(
                Revenue=("Revenue", "sum"),
                Expenses=("Expenses", "sum"),
                Profit=("Profit", "sum"),
                Quantity=("Quantity", "sum")
            )
            .reset_index()
        )

        col1, col2 = st.columns(2)

        with col1:

            fig = px.pie(
                category_analysis,
                names="Category",
                values="Revenue",
                hole=0.4,
                title="Category Revenue Share",
                template="plotly_white"
            )

            st.plotly_chart(fig, use_container_width=True)

        with col2:

            fig = px.bar(
                category_analysis,
                x="Category",
                y="Profit",
                color="Profit",
                title="Category-wise Profit",
                template="plotly_white"
            )

            st.plotly_chart(fig, use_container_width=True)

        positive_revenue = filtered_df[
            filtered_df["Revenue"] > 0
        ].copy()

        if not positive_revenue.empty:

            fig = px.sunburst(
                positive_revenue,
                path=["Category", "Product"],
                values="Revenue",
                title="Category and Product Revenue Hierarchy",
                template="plotly_white"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:

            st.info("No positive revenue data for the hierarchy chart.")

    # CORRELATION ANALYSIS

    with tab5:

        st.subheader("Business Correlation Analysis")

        numeric_data = filtered_df[
            ["Revenue", "Expenses", "Profit", "Quantity", "Stock"]
        ]

        correlation = numeric_data.corr()

        fig = px.imshow(
            correlation,
            text_auto=".2f",
            aspect="auto",
            color_continuous_scale="RdBu",
            zmin=-1,
            zmax=1,
            title="Business Metrics Correlation Heatmap",
            template="plotly_white"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.caption(
            "Correlation indicates statistical association, "
            "not necessarily causation."
        )


# =====================================================
# INVENTORY MANAGEMENT
# =====================================================

elif page == "📦 Inventory":

    st.title("📦 Inventory Management")

    st.write(
        "Monitor available stock and identify low-stock products."
    )

    inventory = (
        filtered_df.groupby("Product")
        .agg(
            Available_Stock=("Stock", "last"),
            Units_Sold=("Quantity", "sum")
        )
        .reset_index()
    )

    threshold = st.slider(
        "Low Stock Alert Threshold",
        min_value=1,
        max_value=100,
        value=20
    )

    inventory["Stock Status"] = inventory["Available_Stock"].apply(
        lambda x: "Low Stock" if x <= threshold else "Available"
    )

    low_stock = inventory[
        inventory["Available_Stock"] <= threshold
    ]

    col1, col2 = st.columns(2)

    col1.metric("Total Products", len(inventory))
    col2.metric("Low Stock Products", len(low_stock))

    if not low_stock.empty:

        st.warning("⚠️ Some products need stock replenishment.")

        st.dataframe(
            low_stock,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.success(
            "All products are above the selected stock threshold."
        )

    st.subheader("Inventory Overview")

    fig = px.bar(
        inventory,
        x="Product",
        y="Available_Stock",
        color="Stock Status",
        title="Available Stock by Product",
        template="plotly_white"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        inventory,
        use_container_width=True,
        hide_index=True
    )


# =====================================================
# RECOMMENDATIONS
# =====================================================

elif page == "💡 Recommendations":

    st.title("💡 Business Recommendations")

    st.write(
        "Insights generated from your uploaded business data."
    )

    product_profit = (
        filtered_df.groupby("Product")
        .agg(
            Revenue=("Revenue", "sum"),
            Expenses=("Expenses", "sum"),
            Profit=("Profit", "sum")
        )
        .reset_index()
    )

    best = product_profit.loc[
        product_profit["Profit"].idxmax()
    ]

    worst = product_profit.loc[
        product_profit["Profit"].idxmin()
    ]

    st.success(
        f"🏆 Best Product: {best['Product']} "
        f"with profit of {currency(best['Profit'])}"
    )

    st.warning(
        f"⚠️ Product to Review: {worst['Product']} "
        f"with profit of {currency(worst['Profit'])}"
    )

    if margin < 10:

        st.error(
            "Your profit margin is below 10%. "
            "Review expenses, pricing and operating costs."
        )

    elif margin < 25:

        st.warning(
            "There may be opportunities to improve your profit margin."
        )

    else:

        st.success(
            "Your overall profit margin is above 25%."
        )

    st.subheader("📌 Suggested Business Actions")

    recommendations = [
        "Review products generating low or negative profit.",
        "Monitor monthly sales and expense trends.",
        "Identify products with high customer demand.",
        "Optimize purchasing and operating expenses.",
        "Maintain sufficient inventory for high-selling products.",
        "Review pricing strategies to improve profit margins."
    ]

    for i, recommendation in enumerate(recommendations, 1):

        st.markdown(f"**{i}.** {recommendation}")


# =====================================================
# REPORTS
# =====================================================

elif page == "📄 Reports":

    st.title("📄 Business Reports")

    st.write(
        "View and export your business performance data."
    )

    report = (
        filtered_df.groupby("Product")
        .agg(
            Revenue=("Revenue", "sum"),
            Expenses=("Expenses", "sum"),
            Profit=("Profit", "sum"),
            Quantity=("Quantity", "sum")
        )
        .reset_index()
    )

    st.subheader("Business Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric("Revenue", currency(revenue))
    col2.metric("Expenses", currency(expenses))
    col3.metric("Profit", currency(profit))

    st.subheader("Product Performance Report")

    st.dataframe(
        report,
        use_container_width=True,
        hide_index=True
    )

    # EXCEL DOWNLOAD

    output = io.BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:

        report.to_excel(
            writer,
            sheet_name="Product Report",
            index=False
        )

        filtered_df.to_excel(
            writer,
            sheet_name="Business Data",
            index=False
        )

    st.download_button(
        label="📥 Download Excel Report",
        data=output.getvalue(),
        file_name="MSME_Business_Report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    # CSV DOWNLOAD

    csv_data = filtered_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="📥 Download CSV Report",
        data=csv_data,
        file_name="MSME_Business_Data.csv",
        mime="text/csv"
    )


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "MSME Insight | Business Intelligence & Profit Optimization Platform"
)
