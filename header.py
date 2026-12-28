import streamlit as st


def render_header(
    title="MSME Insight",
    subtitle="AI-Powered MSME Business Intelligence and Profit Optimization Platform"
):
    """Display a reusable page header."""

    st.markdown(
        """
        <style>
        .msme-header {
            background: linear-gradient(120deg, #173b65, #2878b5);
            padding: 25px 30px;
            border-radius: 14px;
            margin-bottom: 25px;
            color: white;
        }

        .msme-header h1 {
            color: white;
            font-size: 30px;
            margin: 0;
            font-weight: 700;
        }

        .msme-header p {
            color: #e5efff;
            font-size: 14px;
            margin-top: 8px;
            margin-bottom: 0;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="msme-header">
            <h1>📊 {title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True
    )