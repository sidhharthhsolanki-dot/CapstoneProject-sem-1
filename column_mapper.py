
import re


COLUMN_ALIASES = {
    "Date": [
        "date", "bill date", "invoice date",
        "order date", "transaction date"
    ],
    "Product": [
        "product", "item", "product name",
        "item name", "product title"
    ],
    "Category": [
        "category", "product category",
        "item category", "type"
    ],
    "Quantity": [
        "quantity", "qty", "units",
        "units sold", "qty sold"
    ],
    "Revenue": [
        "revenue", "sales", "total sales",
        "sales amount", "total amount",
        "selling amount"
    ],
    "Expenses": [
        "expenses", "expense", "cost",
        "total expense", "total expenses"
    ],
    "Stock": [
        "stock", "available stock",
        "current stock", "inventory"
    ]
}


def normalize_name(name):
    return re.sub(
        r"[^a-z0-9]",
        "",
        str(name).lower()
    )


def suggest_column_mapping(columns):

    suggestions = {}

    normalized_columns = {
        normalize_name(column): column
        for column in columns
    }

    for standard_name, aliases in COLUMN_ALIASES.items():

        suggestions[standard_name] = None

        for alias in aliases:

            normalized_alias = normalize_name(alias)

            if normalized_alias in normalized_columns:
                suggestions[standard_name] = (
                    normalized_columns[normalized_alias]
                )
                break

    return suggestions
