
REQUIRED_COLUMNS = [
    "Date",
    "Product",
    "Quantity",
    "Revenue"
]


def validate_column_mapping(df, mapping):
    """
    mapping format:
    {
        'Date': 'Bill Date',
        'Product': 'Item',
        ...
    }
    """

    errors = []

    selected_sources = [
        source
        for source in mapping.values()
        if source is not None
    ]

    if len(selected_sources) != len(set(selected_sources)):
        errors.append(
            "A source column cannot be assigned to multiple fields."
        )

    for required in REQUIRED_COLUMNS:

        source = mapping.get(required)

        if source is None:
            errors.append(
                f"Required field '{required}' has not been mapped."
            )

        elif source not in df.columns:
            errors.append(
                f"Mapped column for '{required}' does not exist."
            )

    return errors
