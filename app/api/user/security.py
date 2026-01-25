def remove_dollar_prefix(search_query: str) -> str:
    """Remove all leading '$' characters from the search query.

    Args:
        search_query: Search query string that may start with one or more '$' prefixes.

    Returns:
        The input query without any leading '$' characters if present, otherwise unchanged.
    """
    if not search_query:
        return search_query
    return search_query.lstrip("$")
