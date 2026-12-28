import pandas as pd
def load_uploaded_file(uploaded_file):
    """
    Read an uploaded CSV or Excel file.
    Returns a Pandas DataFrame.
    """
    if uploaded_file is None:
        raise ValueError("Please upload a file.")
    filename = uploaded_file.name.lower()
    try:
        uploaded_file.seek(0)
        if filename.endswith(".csv"):
            try:
                df = pd.read_csv(uploaded_file, encoding="utf-8-sig")
            except UnicodeDecodeError:
                uploaded_file.seek(0)
                df = pd.read_csv(uploaded_file, encoding="latin-1")
        elif filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(uploaded_file)
        else:
            raise ValueError(
                "Unsupported file format. Upload CSV or Excel."
            )
        if df.empty:
            raise ValueError("The uploaded file contains no records.")
        return df
    except Exception as error:
        raise ValueError(f"Unable to read file: {error}")
