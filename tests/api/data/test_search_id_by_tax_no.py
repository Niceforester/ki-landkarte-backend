from unittest.mock import patch

from app.api.data.company.search import id_by_tax_no


def test_id_by_tax_no_returns_cid() -> None:
    """
    Tests that id_by_tax_no returns the company ID ('cid') when the tax number is found.

    Uses mocking to simulate the database returning an object with a 'cid' attribute.
    Asserts that the returned value is the expected company ID.
    """
    with patch(
        "app.services.mongo.DatabaseManager.read_extractor_db_result_from_tax_no"
    ) as mock_db:
        mock_db.return_value = type("Dummy", (), {"cid": "abc123"})()
        result = id_by_tax_no("123456789")
        assert result == "abc123"


def test_id_by_tax_no_returns_none_when_not_found() -> None:
    """
    Tests that id_by_tax_no returns None when no company matches the given tax number.

    Uses mocking to simulate the database returning None.
    Asserts that the function correctly returns None in this case.
    """
    with patch(
        "app.services.mongo.DatabaseManager.read_extractor_db_result_from_tax_no"
    ) as mock_db:
        mock_db.return_value = None
        result = id_by_tax_no("000000000")
        assert result is None
