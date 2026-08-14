def parse_value(record: dict):
    """Return a provided value and reject records where the key is absent.

    BUG: dict.get() cannot distinguish an absent key from an explicit null.
    """
    value = record.get("value")
    if value is None:
        raise ValueError("value is required")
    return value
