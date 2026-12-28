
import streamlit as st

def render_kpis(revenue, expenses, profit, margin):

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="Total Revenue",
            value=f"₹{revenue:,.0f}"
        )

    with col2:
        st.metric(
            label="Total Expenses",
            value=f"₹{expenses:,.0f}"
        )

    with col3:
        st.metric(
            label="Net Profit",
            value=f"₹{profit:,.0f}"
        )

    with col4:
        st.metric(
            label="Profit Margin",
            value=f"{margin:.2f}%"
        )
