
import streamlit as st
import pandas as pd
import io
from components.metrics import render_kpis
from components.sidebar import render_sidebar

st.set_page_config(
    page_title="Business Reports",
    page_icon="📄",
    layout="wide"
)

render_sidebar()

st.title("📄 Business Reports")

st.write(
    "Generate and download your business performance reports."
)

# --------------------------------
# SAMPLE DATA
# --------------------------------

df = pd.DataFrame({
    "Product": ["Rice", "Wheat", "Sugar", "Oil", "Tea"],
    "Revenue": [50000, 35000, 20000, 45000, 30000],
    "Expenses": [30000, 20000, 15000, 25000, 28000]
})

df["Profit"] = df["Revenue"] - df["Expenses"]

df["Profit Margin"] = (
    df["Profit"] / df["Revenue"] * 100
)

# --------------------------------
# KPI CARDS
# --------------------------------

revenue = df["Revenue"].sum()
expenses = df["Expenses"].sum()
profit = df["Profit"].sum()

margin = (
    profit / revenue * 100
    if revenue > 0 else 0
)

render_kpis(
    revenue,
    expenses,
    profit,
    margin
)

st.divider()

# --------------------------------
# REPORT PREVIEW
# --------------------------------

st.subheader("Report Preview")

st.dataframe(
    df,
    use_container_width=True,
    hide_index=True
)

# --------------------------------
# CSV DOWNLOAD
# --------------------------------

csv_data = df.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="⬇ Download CSV Report",
    data=csv_data,
    file_name="MSME_Insight_Report.csv",
    mime="text/csv",
    use_container_width=True
)

# --------------------------------
# EXCEL DOWNLOAD
# --------------------------------

excel_buffer = io.BytesIO()

with pd.ExcelWriter(
    excel_buffer,
    engine="openpyxl"
) as writer:

    df.to_excel(
        writer,
        index=False,
        sheet_name="Business Report"
    )

excel_data = excel_buffer.getvalue()

st.download_button(
    label="⬇ Download Excel Report",
    data=excel_data,
    file_name="MSME_Insight_Report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    use_container_width=True
)

st.success(
    "Your business reports are ready to download."
)
