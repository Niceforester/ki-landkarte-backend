from unittest.mock import MagicMock, patch

from fastapi import status
from fastapi.testclient import TestClient

from app.main_das import app
from app.shared.data.blacklist_db_model import BlacklistDBModel

client = TestClient(app)


@patch("app.api.data.routes.db_manager")
def test_get_blacklist_urls_endpoint_populated_list(mock_db_manager: MagicMock) -> None:
    """
    Test for the GET blacklist endpoint when the blacklist is populated.

    Check if in case of the database returning a List of BlacklistDBModels,
    then a populated BlacklistResponse of the given URLs is returned.

    Args:
        mock_db_manager: A mocked instance of the database manager

    Returns:
        None
    """
    mock_db_manager.read_all_blacklist_model.return_value = [
        BlacklistDBModel(url="www.example.com")
    ]

    populated_blacklist: dict[str, list[str]] = {"urls": ["www.example.com"]}

    response = client.get("/data/blacklist")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == populated_blacklist


@patch("app.api.data.routes.db_manager")
def test_get_blacklist_urls_endpoint_empty_list(mock_db_manager: MagicMock) -> None:
    """
    Test for the GET blacklist endpoint when the blacklist is empty.

    Check if in case of the database returning an empty List,
    then an empty BlacklistResponse is returned.

    Args:
        mock_db_manager: A mocked instance of the database manager

    Returns:
        None
    """
    mock_db_manager.read_all_blacklist_model.return_value = []

    empty_blacklist: dict[str, list[str]] = {"urls": []}

    response = client.get("/data/blacklist")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == empty_blacklist


@patch("app.api.data.routes.db_manager")
def test_get_blacklist_urls_endpoint_not_found(mock_db_manager: MagicMock) -> None:
    """
    Test for the GET blacklist endpoint when no entries are found in the database.

    Check if in case of the database returning None,
    then an empty BlacklistResponse is returned.

    Args:
        mock_db_manager: A mocked instance of the database manager

    Returns:
        None
    """
    mock_db_manager.read_all_blacklist_model.return_value = None

    empty_blacklist: dict[str, list[str]] = {"urls": []}

    response = client.get("/data/blacklist")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == empty_blacklist


@patch("app.api.data.routes.db_manager")
def test_get_blacklist_urls_endpoint_exception(mock_db_manager: MagicMock) -> None:
    """
    Test for the GET blacklist endpoint when the database call results in an exception.

    Check if in case of the database throwing an exception,
    then the returned HTTP status is 500.

    Args:
        mock_db_manager: A mocked instance of the database manager

    Returns:
        None
    """
    mock_db_manager.read_all_blacklist_model.side_effect = Exception("DB failure")

    response = client.get("/data/blacklist")

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
