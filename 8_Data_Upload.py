
import streamlit as st
import pandas as pd
import io

from preprocessing.file_loader import load_uploaded_file
from preprocessing.column_mapper import suggest_column_mapping
from preprocessing.validator import validate_column_mapping
from preprocessing.data_cleaner import clean_dataset
from components.sidebar import render_sidebar


st.set_page_config(
    page_title="Data Upload | MSME Insight",
    page_icon="📂",
    layout="wide"
)

render_sidebar()

st.title("📂 Business Data Upload")
st.caption(
    "Upload, inspect, validate and clean your business datasets."
)

st.divider()

# ---------------------------------------
# 1. UPLOAD FILE
# ---------------------------------------

st.subheader("Step 1: Upload your business dataset")

uploaded_file = st.file_uploader(
    "Choose CSV or Excel file",
    type=["csv", "xlsx", "xls"],
    help="Upload a sales dataset in CSV or Excel format."
)

if uploaded_file is None:
    st.info(
        "Upload a CSV or Excel file to start data preprocessing."
    )
    st.stop()

# ---------------------------------------
# 2. READ DATASET
# ---------------------------------------

try:
    raw_df = load_uploaded_file(uploaded_file)

except Exception as error:
    st.error(str(error))
    st.stop()

st.success(
    f"Successfully loaded: {uploaded_file.name}"
)

# ---------------------------------------
# 3. BASIC DATASET INFORMATION
# ---------------------------------------

st.subheader("Step 2: Dataset Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Total Rows", f"{len(raw_df):,}")
col2.metric("Total Columns", f"{len(raw_df.columns):,}")
col3.metric(
    "Missing Cells",
    f"{int(raw_df.isna().sum().sum()):,}"
)

tab1, tab2 = st.tabs([
    "Data Preview",
    "Data Quality"
])

with tab1:

    st.dataframe(
        raw_df.head(100),
        use_container_width=True,
        hide_index=True
    )

with tab2:

    quality_df = pd.DataFrame({
        "Column": raw_df.columns,
        "Data Type": [
            str(dtype) for dtype in raw_df.dtypes
        ],
        "Missing Values": [
            int(value) for value in raw_df.isna().sum()
        ],
        "Missing Percentage": [
            round(value / len(raw_df) * 100, 2)
            for value in raw_df.isna().sum()
        ],
        "Unique Values": [
            int(raw_df[column].nunique(dropna=True))
            for column in raw_df.columns
        ]
    })

    st.dataframe(
        quality_df,
        use_container_width=True,
        hide_index=True
    )

# ---------------------------------------
# 4. COLUMN MAPPING
# ---------------------------------------

st.divider()

st.subheader("Step 3: Map Business Columns")

st.write(
    "Match your uploaded column names with the standard "
    "MSME Insight fields."
)

suggestions = suggest_column_mapping(
    raw_df.columns.tolist()
)

standard_fields = [
    "Date",
    "Product",
    "Category",
    "Quantity",
    "Revenue",
    "Expenses",
    "Stock"
]

required_fields = [
    "Date",
    "Product",
    "Quantity",
    "Revenue"
]

mapping = {}

left, right = st.columns(2)

for index, field in enumerate(standard_fields):

    container = left if index % 2 == 0 else right

    with container:

        options = ["-- Not mapped --"] + raw_df.columns.tolist()

        suggested = suggestions.get(field)

        default_index = (
            options.index(suggested)
            if suggested in options
            else 0
        )

        selected = st.selectbox(
            f"{field}" + (
                " (Required)" if field in required_fields else " (Optional)"
            ),
            options=options,
            index=default_index,
            key=f"mapping_{field}"
        )

        mapping[field] = (
            None
            if selected == "-- Not mapped --"
            else selected
        )

# ---------------------------------------
# 5. VALIDATE MAPPING
# ---------------------------------------

st.divider()

st.subheader("Step 4: Validate Dataset")

validation_errors = validate_column_mapping(
    raw_df,
    mapping
)

if validation_errors:

    for error in validation_errors:
        st.error(error)

else:

    st.success(
        "All required business columns have been mapped."
    )

# ---------------------------------------
# 6. CLEAN DATASET
# ---------------------------------------

st.divider()

st.subheader("Step 5: Clean Business Dataset")

if st.button(
    "🧹 Clean Dataset",
    type="primary",
    use_container_width=True,
    disabled=bool(validation_errors)
):

    try:

        cleaned_df, cleaning_report = clean_dataset(
            raw_df,
            mapping
        )

        if cleaned_df.empty:
            st.error(
                "No usable records remain after cleaning. "
                "Check your uploaded data."
            )

            st.session_state.pop(
                "msme_cleaned_df",
                None
            )

            st.stop()

        st.session_state["msme_cleaned_df"] = cleaned_df
        st.session_state["msme_cleaning_report"] = cleaning_report
        st.session_state["msme_source_filename"] = uploaded_file.name

        st.success(
            "Dataset cleaned successfully!"
        )

    except Exception as error:

        st.error(
            f"Data cleaning failed: {error}"
        )

# ---------------------------------------
# 7. CLEANING RESULTS
# ---------------------------------------

if "msme_cleaned_df" in st.session_state:

    cleaned_df = st.session_state["msme_cleaned_df"]

    report = st.session_state["msme_cleaning_report"]

    st.divider()

    st.subheader("Step 6: Cleaning Summary")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Original Rows",
        f"{report['original_rows']:,}"
    )

    c2.metric(
        "Rows Removed",
        f"{report['rows_removed']:,}"
    )

    c3.metric(
        "Duplicates Removed",
        f"{report['duplicate_rows_removed']:,}"
    )

    c4.metric(
        "Final Rows",
        f"{report['final_rows']:,}"
    )

    st.write(
        "Invalid date rows:",
        report["invalid_date_rows"]
    )

    st.write(
        "Rows missing required values:",
        report["missing_required_rows"]
    )

    st.subheader("Outlier Review")

    st.write(
        "These values are flagged for review, not deleted."
    )

    st.json(report["outlier_counts"])

    st.subheader("Negative Value Review")

    st.write(
        "Negative values may represent returns or adjustments."
    )

    st.json(report["negative_counts"])

    # -----------------------------------
    # 8. CLEANED DATA PREVIEW
    # -----------------------------------

    st.divider()

    st.subheader("Step 7: Cleaned Dataset Preview")

    st.dataframe(
        cleaned_df.head(100),
        use_container_width=True,
        hide_index=True
    )

    # -----------------------------------
    # 9. DOWNLOAD CSV
    # -----------------------------------

    st.divider()

    st.subheader("Step 8: Download Cleaned Dataset")

    csv_data = cleaned_df.to_csv(
        index=False
    ).encode("utf-8-sig")

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            label="⬇ Download Cleaned CSV",
            data=csv_data,
            file_name="MSME_Cleaned_Data.csv",
            mime="text/csv",
            use_container_width=True
        )

    # -----------------------------------
    # 10. DOWNLOAD EXCEL
    # -----------------------------------

    with col2:

        excel_buffer = io.BytesIO()

        with pd.ExcelWriter(
            excel_buffer,
            engine="openpyxl"
        ) as writer:

            cleaned_df.to_excel(
                writer,
                sheet_name="Cleaned Data",
                index=False
            )

            summary_df = pd.DataFrame({
                "Cleaning Metric": [
                    "Original Rows",
                    "Rows Removed",
                    "Duplicate Rows Removed",
                    "Invalid Date Rows",
                    "Missing Required Rows",
                    "Final Rows"
                ],
                "Value": [
                    report["original_rows"],
                    report["rows_removed"],
                    report["duplicate_rows_removed"],
                    report["invalid_date_rows"],
                    report["missing_required_rows"],
                    report["final_rows"]
                ]
            })

            summary_df.to_excel(
                writer,
                sheet_name="Cleaning Summary",
                index=False
            )

        st.download_button(
            label="⬇ Download Cleaned Excel",
            data=excel_buffer.getvalue(),
            file_name="MSME_Cleaned_Data.xlsx",
            mime=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),
            use_container_width=True
        )

    st.success(
        "Your cleaned dataset is ready for business analytics."
    )
