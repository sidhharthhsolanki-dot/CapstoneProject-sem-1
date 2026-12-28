
import streamlit as st
import pandas as pd


def render_filters(df, key_prefix="dashboard"):
    """
    Render reusable dashboard filters.

    Parameters:
        df: Cleaned DataFrame containing Date, Product and Category.
        key_prefix: Unique prefix for Streamlit widget keys.

    Returns:
        Filtered DataFrame.
    """

    if df is None or df.empty:
        st.warning("No data available. Please upload a dataset first.")
        return pd.DataFrame()

    data = df.copy()

    if "Date" in data.columns:
        data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
        data = data.dropna(subset=["Date"])

    st.sidebar.subheader("🔎 Dashboard Filters")

    filtered_df = data.copy()

    # Date range filter
    if "Date" in filtered_df.columns and not filtered_df.empty:
        min_date = filtered_df["Date"].min().date()
        max_date = filtered_df["Date"].max().date()

        date_range = st.sidebar.date_input(
            "Select Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            key=f"{key_prefix}_date"
        )

        if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
            start_date, end_date = date_range

            filtered_df = filtered_df[
                (filtered_df["Date"].dt.date >= start_date) &
                (filtered_df["Date"].dt.date <= end_date)
            ]

    # Year filter
    if "Date" in filtered_df.columns and not filtered_df.empty:
        years = sorted(filtered_df["Date"].dt.year.unique())

        selected_years = st.sidebar.multiselect(
            "Select Year",
            options=years,
            default=years,
            key=f"{key_prefix}_year"
        )

        filtered_df = filtered_df[
            filtered_df["Date"].dt.year.isin(selected_years)
        ]

    # Category filter
    if "Category" in filtered_df.columns:
        categories = sorted(
            filtered_df["Category"]
            .dropna()
            .astype(str)
            .unique()
        )

        selected_categories = st.sidebar.multiselect(
            "Select Category",
            options=categories,
            default=categories,
            key=f"{key_prefix}_category"
        )

        filtered_df = filtered_df[
            filtered_df["Category"].astype(str).isin(selected_categories)
        ]

    # Product filter
    if "Product" in filtered_df.columns:
        products = sorted(
            filtered_df["Product"]
            .dropna()
            .astype(str)
            .unique()
        )

        selected_products = st.sidebar.multiselect(
            "Select Product",
            options=products,
            default=products,
            key=f"{key_prefix}_product"
        )

        filtered_df = filtered_df[
            filtered_df["Product"].astype(str).isin(selected_products)
        ]

    st.sidebar.divider()

    st.sidebar.metric(
        "Filtered Records",
        len(filtered_df)
    )

    return filtered_df
