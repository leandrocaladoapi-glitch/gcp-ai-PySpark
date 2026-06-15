import re


def validate_sql(sql: str) -> bool:
    """
    Checks if the generated SQL is safe (read-only) and optimized.
    """
    sql_upper = sql.upper()

    # Block destructive commands
    forbidden_keywords = [
        "DROP",
        "DELETE",
        "UPDATE",
        "INSERT",
        "GRANT",
        "REVOKE",
        "TRUNCATE",
        "CREATE",
    ]
    for keyword in forbidden_keywords:
        if re.search(rf"\b{keyword}\b", sql_upper):
            return False

    # Check for unoptimized patterns
    if "SELECT *" in sql_upper:
        return False

    return True
