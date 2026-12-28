
import pandas as pd
import numpy as np


NUMERIC_COLUMNS = [
    "Quantity",
    "Revenue",
    "Expenses",
    "Stock"
]


def convert_numeric(series):
    """
    Convert currency-like and comma-separated values to numbers.
    Invalid values become NaN.
    """

    cleaned = (
        series.astype("string")
        .str.replace(",", "", regex=False)
        .str.replace("₹", "", regex=False)
        .str.replace("$", "", regex=False)
        .str.strip()
    )

    cleaned = cleaned.str.replace(
        r"[^0-9.\-]",
        "",
        regex=True
    )

    return pd.to_numeric(cleaned, errors="coerce")


def count_iqr_outliers(series):
    """
    Count IQR outliers without deleting them.
    """

    values = series.dropna()

    if len(values) < 4:
        return 0

    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)
    iqr = q3 - q1

    if iqr == 0:
        return 0

    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr

    return int(
        ((values < lower) | (values > upper)).sum()
    )


def clean_dataset(df, mapping):
    """
    Clean an uploaded business dataset.

    mapping:
    {
        'Date': 'Bill Date',
        'Product': 'Item',
        ...
    }
    """

    original_rows = len(df)

    # Rename source columns to standard names.
    rename_mapping = {
        source: target
        for target, source in mapping.items()
        if source is not None
    }

    cleaned = df.copy().rename(
        columns=rename_mapping
    )

    # Required columns must be present.
    required = [
        "Date",
        "Product",
        "Quantity",
        "Revenue"
    ]

    missing_columns = [
        column for column in required
        if column not in cleaned.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Standardize product names.
    cleaned["Product"] = (
        cleaned["Product"]
        .astype("string")
        .str.strip()
        .replace("", pd.NA)
    )

    # Convert dates.
    original_dates = cleaned["Date"].copy()

    cleaned["Date"] = pd.to_datetime(
        cleaned["Date"],
        errors="coerce",
        dayfirst=True
    )

    invalid_date_rows = int(
        (original_dates.notna() & cleaned["Date"].isna()).sum()
    )

    # Convert numeric columns.
    for column in NUMERIC_COLUMNS:

        if column in cleaned.columns:
            cleaned[column] = convert_numeric(
                cleaned[column]
            )

        elif column == "Expenses":
            cleaned[column] = np.nan

        elif column == "Stock":
            cleaned[column] = np.nan

    # Remove records missing essential fields.
    required_missing_mask = cleaned[required].isna().any(axis=1)

    missing_required_rows = int(
        required_missing_mask.sum()
    )

    cleaned = cleaned.loc[
        ~required_missing_mask
    ].copy()

    # Remove exact duplicate records.
    duplicate_rows = int(cleaned.duplicated().sum())

    cleaned = cleaned.drop_duplicates().copy()

    # Fill missing category names.
    if "Category" not in cleaned.columns:
        cleaned["Category"] = "Uncategorized"
    else:
        cleaned["Category"] = (
            cleaned["Category"]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
            .fillna("Uncategorized")
        )

    # Record outliers for review. Do not delete them.
    outlier_counts = {}

    for column in NUMERIC_COLUMNS:

        if column in cleaned.columns:
            outlier_counts[column] = count_iqr_outliers(
                cleaned[column]
            )

    # Count negative numeric values for review.
    negative_counts = {}

    for column in NUMERIC_COLUMNS:

        if column in cleaned.columns:
            negative_counts[column] = int(
                (cleaned[column] < 0).sum()
            )

    cleaned = cleaned.reset_index(drop=True)

    report = {
        "original_rows": original_rows,
        "invalid_date_rows": invalid_date_rows,
        "missing_required_rows": missing_required_rows,
        "duplicate_rows_removed": duplicate_rows,
        "final_rows": len(cleaned),
        "rows_removed": original_rows - len(cleaned),
        "outlier_counts": outlier_counts,
        "negative_counts": negative_counts
    }

    return cleaned, report
