
import pandas as pd
import sys
import os

# --------------------------------
# ADD PROJECT ROOT TO PYTHON PATH
# --------------------------------

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.insert(0, PROJECT_ROOT)

# --------------------------------
# IMPORT PROJECT MODULES
# --------------------------------

from preprocessing.data_cleaner import clean_dataset
from preprocessing.validator import validate_column_mapping


# --------------------------------
# TEST DATA CLEANING
# --------------------------------

def test_clean_dataset():

    df = pd.DataFrame({
        "Bill Date": [
            "01-01-2026",
            "02-01-2026",
            "02-01-2026",
            "invalid-date",
            "05-01-2026"
        ],

        "Item": [
            "Rice",
            "Wheat",
            "Wheat",
            "Sugar",
            None
        ],

        "Qty": [
            10,
            20,
            20,
            15,
            5
        ],

        "Sales Amount": [
            5000,
            8000,
            8000,
            3000,
            1000
        ]
    })

    # Column mapping

    mapping = {
        "Date": "Bill Date",
        "Product": "Item",
        "Category": None,
        "Quantity": "Qty",
        "Revenue": "Sales Amount",
        "Expenses": None,
        "Stock": None
    }

    # Validate columns

    errors = validate_column_mapping(
        df,
        mapping
    )

    assert errors == [], f"Validation errors: {errors}"

    # Clean dataset

    cleaned, report = clean_dataset(
        df,
        mapping
    )

    # Verify columns

    assert "Date" in cleaned.columns
    assert "Product" in cleaned.columns
    assert "Quantity" in cleaned.columns
    assert "Revenue" in cleaned.columns

    # Verify data quality

    assert cleaned["Date"].notna().all()
    assert cleaned["Product"].notna().all()

    # Verify cleaning statistics

    assert report["original_rows"] == 5
    assert report["invalid_date_rows"] == 1
    assert report["duplicate_rows_removed"] == 1
    assert report["final_rows"] == 2

    print("\nPreprocessing test successful!")

    print("\nCleaning Report:")
    print(report)

    print("\nCleaned Dataset:")
    print(cleaned)


# --------------------------------
# EXECUTE TEST
# --------------------------------

if __name__ == "__main__":
    test_clean_dataset()
