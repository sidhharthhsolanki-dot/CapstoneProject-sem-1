import streamlit as st
def render_sidebar():
    st.sidebar.title("📊 MSME INSIGHT")
    st.sidebar.caption(
        "Business Intelligence Platform"
    )
    st.sidebar.divider()
    st.sidebar.markdown("### Navigation")
    pages = [
        ("app.py", "Home Dashboard", "🏠"),
        ("pages/1_Dashboard.py", "Dashboard Overview", "📊"),
        ("pages/2_Sales_Analytics.py", "Sales Analytics", "📈"),
        ("pages/3_Profit_Analysis.py", "Profit Analysis", "💰"),
        ("pages/4_Product_Analysis.py", "Product Analysis", "📦"),
        ("pages/5_Inventory.py", "Inventory Management", "🏬"),
        ("pages/6_AI_Recommendations.py", "AI Recommendations", "🤖"),
        ("pages/7_Reports.py", "Reports", "📄"),
        ("pages/8_Data_Upload.py", "Data Upload", "📂")
    ]
    for page, label, icon in pages:
        st.sidebar.page_link(
            page,
            label=label,
            icon=icon
        )
    st.sidebar.divider()
    st.sidebar.caption(
        "MSME Insight | Version 1.0"
    )
    st.sidebar.page_link(
        "pages/9_Advanced_Analytics.py",
        label="Advanced Analytics",
        icon="📈"
    )

    st.set_page_config(
        page_title="Sales Forecasting",
        page_icon="🔮",
        layout="wide"
    )

    st.title("🔮 Sales Forecasting")
    st.info("Sales Forecasting page is connected successfully.")
