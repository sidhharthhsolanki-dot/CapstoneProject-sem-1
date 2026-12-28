
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def render_monthly_sales_chart(df):
    """Display monthly revenue, expenses and profit trends."""

    required = ["Date", "Revenue"]
    if df is None or df.empty or not all(c in df.columns for c in required):
        st.info("Insufficient data for monthly sales analysis.")
        return

    data = df.copy()
    data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
    data = data.dropna(subset=["Date", "Revenue"])

    data["Month"] = data["Date"].dt.to_period("M").astype(str)

    aggregations = {"Revenue": ("Revenue", "sum")}

    if "Expenses" in data.columns:
        aggregations["Expenses"] = ("Expenses", "sum")

    if "Profit" in data.columns:
        aggregations["Profit"] = ("Profit", "sum")
    elif "Expenses" in data.columns:
        data["Profit"] = data["Revenue"] - data["Expenses"]
        aggregations["Profit"] = ("Profit", "sum")

    monthly = data.groupby("Month").agg(**aggregations).reset_index()

    fig = go.Figure()

    for column in ["Revenue", "Expenses", "Profit"]:
        if column in monthly.columns:
            fig.add_trace(go.Scatter(
                x=monthly["Month"],
                y=monthly[column],
                mode="lines+markers",
                name=column
            ))

    fig.update_layout(
        title="Monthly Business Performance",
        xaxis_title="Month",
        yaxis_title="Amount (₹)",
        hovermode="x unified",
        template="plotly_white",
        legend_title="Metrics"
    )

    st.plotly_chart(fig, use_container_width=True)


def render_product_revenue_chart(df, top_n=10):
    """Display top products by revenue."""

    if df is None or df.empty or not {"Product", "Revenue"}.issubset(df.columns):
        st.info("Product revenue data is unavailable.")
        return

    products = (
        df.groupby("Product", as_index=False)["Revenue"]
        .sum()
        .sort_values("Revenue", ascending=False)
        .head(top_n)
    )

    fig = px.bar(
        products,
        x="Revenue",
        y="Product",
        orientation="h",
        title=f"Top {top_n} Products by Revenue",
        text_auto=".2s",
        template="plotly_white"
    )

    fig.update_layout(
        yaxis={"categoryorder": "total ascending"},
        xaxis_title="Revenue (₹)",
        yaxis_title="Product"
    )

    st.plotly_chart(fig, use_container_width=True)


def render_category_chart(df):
    """Display revenue distribution by category."""

    if df is None or df.empty or not {"Category", "Revenue"}.issubset(df.columns):
        st.info("Category data is unavailable.")
        return

    category_data = (
        df.groupby("Category", as_index=False)["Revenue"]
        .sum()
        .sort_values("Revenue", ascending=False)
    )

    fig = px.pie(
        category_data,
        names="Category",
        values="Revenue",
        title="Revenue Distribution by Category",
        hole=0.4,
        template="plotly_white"
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    st.plotly_chart(fig, use_container_width=True)


def render_profit_chart(df):
    """Display profit comparison across products."""

    if df is None or df.empty or "Product" not in df.columns:
        st.info("Product data is unavailable.")
        return

    data = df.copy()

    if "Profit" not in data.columns:
        if "Revenue" not in data.columns or "Expenses" not in data.columns:
            st.info("Revenue and expense columns are required to calculate profit.")
            return

        data["Profit"] = data["Revenue"] - data["Expenses"]

    products = (
        data.groupby("Product", as_index=False)["Profit"]
        .sum()
        .sort_values("Profit", ascending=False)
        .head(10)
    )

    fig = px.bar(
        products,
        x="Product",
        y="Profit",
        title="Top 10 Products by Profit",
        text_auto=".2s",
        template="plotly_white"
    )

    fig.update_layout(
        xaxis_title="Product",
        yaxis_title="Profit (₹)"
    )

    st.plotly_chart(fig, use_container_width=True)


def render_quantity_chart(df):
    """Display quantity sold by product."""

    if df is None or df.empty or not {"Product", "Quantity"}.issubset(df.columns):
        st.info("Quantity data is unavailable.")
        return

    products = (
        df.groupby("Product", as_index=False)["Quantity"]
        .sum()
        .sort_values("Quantity", ascending=False)
        .head(10)
    )

    fig = px.bar(
        products,
        x="Product",
        y="Quantity",
        title="Top 10 Products by Units Sold",
        text_auto=True,
        template="plotly_white"
    )

    st.plotly_chart(fig, use_container_width=True)


def render_expense_chart(df):
    """Display expense distribution by category."""

    if df is None or df.empty or not {"Category", "Expenses"}.issubset(df.columns):
        st.info("Expense data is unavailable.")
        return

    expenses = (
        df.groupby("Category", as_index=False)["Expenses"]
        .sum()
        .sort_values("Expenses", ascending=False)
    )

    fig = px.bar(
        expenses,
        x="Category",
        y="Expenses",
        title="Expenses by Category",
        text_auto=".2s",
        template="plotly_white"
    )

    fig.update_layout(
        xaxis_title="Category",
        yaxis_title="Expenses (₹)"
    )

    st.plotly_chart(fig, use_container_width=True)
