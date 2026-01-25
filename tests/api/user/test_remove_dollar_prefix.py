from app.api.user.security import remove_dollar_prefix


def test_remove_dollar_prefix_removes_all_leading_dollars() -> None:
    """
    All leading '$' should be removed.

    Returns:
        None
    """
    assert remove_dollar_prefix("$apple") == "apple"
    assert remove_dollar_prefix("$$apple") == "apple"
    assert remove_dollar_prefix("$$$apple") == "apple"
    assert remove_dollar_prefix("$") == ""
    assert remove_dollar_prefix("$$$") == ""


def test_remove_dollar_prefix_keeps_string_without_leading_dollar() -> None:
    """
    Strings without leading '$' should remain unchanged.

    Returns:
        None
    """
    assert remove_dollar_prefix("apple") == "apple"
    assert remove_dollar_prefix("a$pple") == "a$pple"
    assert remove_dollar_prefix("apple$") == "apple$"


def test_remove_dollar_prefix_handles_empty_input() -> None:
    """
    Empty input should be returned as-is.

    Returns:
        None
    """
    assert remove_dollar_prefix("") == ""
