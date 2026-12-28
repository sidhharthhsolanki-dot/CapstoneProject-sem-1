
import pandas as pd
import numpy as np


def prepare_analytics_data(df):
    """Prepare cleaned business data for advanced analytics."""

    if df is None or df.empty:
        raise ValueError("No dataset available for analysis.")

    data = df.copy()

    required = ["Date", "Product", "Quantity", "Revenue"]

    missing = [col for col in required if col not in data.columns]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
    data["Product"] = data["Product"].astype("string").str.strip()

    for col in ["Quantity", "Revenue", "Expenses"]:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce")

    data = data.dropna(
        subset=["Date", "Product", "Quantity", "Revenue"]
    ).copy()

    if "Expenses" not in data.columns:
        data["Expenses"] = 0.0

    data["Expenses"] = data["Expenses"].fillna(0)

    data["Profit"] = data["Revenue"] - data["Expenses"]

    data["Profit_Margin"] = np.where(
        data["Revenue"] != 0,
        (data["Profit"] / data["Revenue"]) * 100,
        0
    )

    data["Month"] = data["Date"].dt.to_period("M").astype(str)
    data["Year"] = data["Date"].dt.year

    if "Category" not in data.columns:
        data["Category"] = "Uncategorized"

    data["Category"] = (
        data["Category"]
        .fillna("Uncategorized")
        .astype(str)
    )

    return data


def calculate_kpis(data):

    revenue = data["Revenue"].sum()
    expenses = data["Expenses"].sum()
    profit = data["Profit"].sum()
    quantity = data["Quantity"].sum()

    margin = (
        (profit / revenue) * 100
        if revenue != 0 else 0
    )

    return {
        "revenue": revenue,
        "expenses": expenses,
        "profit": profit,
        "quantity": quantity,
        "margin": margin
    }


def monthly_analysis(data):

    monthly = (
        data.groupby("Month", as_index=False)
        .agg(
            Revenue=("Revenue", "sum"),
            Expenses=("Expenses", "sum"),
            Profit=("Profit", "sum"),
            Quantity=("Quantity", "sum")
        )
        .sort_values("Month")
    )

    monthly["Growth"] = (
        monthly["Revenue"].pct_change() * 100
    )

    return monthly


def product_analysis(data):

    products = (
        data.groupby("Product", as_index=False)
        .agg(
            Revenue=("Revenue", "sum"),
            Expenses=("Expenses", "sum"),
            Profit=("Profit", "sum"),
            Quantity=("Quantity", "sum")
        )
    )

    products["Profit_Margin"] = np.where(
        products["Revenue"] != 0,
        products["Profit"] / products["Revenue"] * 100,
        0
    )

    return products.sort_values(
        "Revenue",
        ascending=False
    )


def category_analysis(data):

    categories = (
        data.groupby("Category", as_index=False)
        .agg(
            Revenue=("Revenue", "sum"),
            Expenses=("Expenses", "sum"),
            Profit=("Profit", "sum"),
            Quantity=("Quantity", "sum")
        )
    )

    categories["Profit_Margin"] = np.where(
        categories["Revenue"] != 0,
        categories["Profit"] / categories["Revenue"] * 100,
        0
    )

    return categories.sort_values(
        "Revenue",
        ascending=False
    )


def generate_business_insights(data, products, monthly):

    insights = []

    if products.empty:
        return ["No product data available."]

    best_product = products.loc[products["Profit"].idxmax()]
    worst_product = products.loc[products["Profit"].idxmin()]

    insights.append(
        f"Most profitable product: {best_product['Product']} "
        f"with profit of ₹{best_product['Profit']:,.2f}."
    )

    insights.append(
        f"Lowest-profit product: {worst_product['Product']} "
        f"with profit of ₹{worst_product['Profit']:,.2f}."
    )

    low_margin = products[
        (products["Profit_Margin"] >= 0) &
        (products["Profit_Margin"] < 10)
    ]

    if not low_margin.empty:
        names = ", ".join(low_margin["Product"].astype(str).head(5))
        insights.append(
            f"Review pricing or costs for low-margin products: {names}."
        )

    loss_products = products[products["Profit"] < 0]

    if not loss_products.empty:
        names = ", ".join(loss_products["Product"].astype(str).head(5))
        insights.append(
            f"Products showing a loss: {names}. Investigate their costs and pricing."
        )

    if len(monthly) >= 2:
        latest = monthly.iloc[-1]
        previous = monthly.iloc[-2]

        if previous["Revenue"] != 0:
            growth = (
                (latest["Revenue"] - previous["Revenue"])
                / abs(previous["Revenue"])
            ) * 100

            insights.append(
                f"Revenue changed by {growth:.2f}% "
                f"compared with the previous month in the dataset."
            )

    if data["Expenses"].sum() > data["Revenue"].sum():
        insights.append(
            "Total expenses exceed total revenue. Review business costs."
        )
    return insights
