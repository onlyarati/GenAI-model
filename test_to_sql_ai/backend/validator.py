import re
import sqlparse

def is_safe_select(sql: str) -> bool:
    """Validate that the SQL is a safe SELECT query."""
    
    # Remove comments and extra spaces
    parsed = sqlparse.format(sql, strip_comments=True).strip()

    # Must start with SELECT only
    if not re.match(r"(?i)^SELECT\b", parsed):
        return False

    # Forbidden keywords
    forbidden = [
        "INSERT", "UPDATE", "DELETE", "DROP", "ALTER",
        "TRUNCATE", "GRANT", "REVOKE", "CREATE"
    ]

    upper_sql = parsed.upper()
    for keyword in forbidden:
        if keyword in upper_sql:
            return False

    return True
