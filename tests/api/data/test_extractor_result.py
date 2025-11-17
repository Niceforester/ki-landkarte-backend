from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


valid_extractor_result = {
    "cid": "company123",
    "tax_no": "DE123456789",
    "pages": [
        {
            "url": "https://example.com",
            "date": "2025-10-29T12:00:00Z",
            "content": "<html>Example content</html>",
        },
        {
            "url": "https://example.com/about",
            "date": "2025-10-29T12:05:00Z",
            "content": "<html>About us</html>",
        },
    ],
}


@patch("app.api.data.routes.db_manager.read_extractor_db_result_from_cid")
def test_get_extractor_result_success(mock_read: MagicMock) -> None:
    """
    Successful get extractor result
    Args:
        mock_read: mock read method

    Returns: status code 200
    """
    mock_read.return_value = valid_extractor_result

    response = client.get("/data/extractor_result/abc123")

    assert response.status_code == 200
    assert response.json() == valid_extractor_result
    mock_read.assert_called_once_with("abc123")


@patch("app.api.data.routes.db_manager.read_extractor_db_result_from_cid")
def test_get_extractor_result_not_found(mock_read: MagicMock) -> None:
    """
    Failure get extractor result - no record found
    Args:
        mock_read: mock read method

    Returns: status code 400
    """
    mock_read.return_value = None

    response = client.get("/data/extractor_result/abc123")

    assert response.status_code == 404
    mock_read.assert_called_once_with("abc123")


@patch("app.api.data.routes.db_manager.read_extractor_db_result_from_cid")
def test_get_extractor_result_exception(mock_read: MagicMock) -> None:
    """
    Failure get extractor result - unexpected exception (DB error)
    Der Endpoint fängt Exception **nicht** ab → pytest erwartet diese Exception.
    """
    mock_read.side_effect = Exception("DB error")

    with pytest.raises(Exception, match="DB error"):
        client.get("/data/extractor_result/abc123")

    mock_read.assert_called_once_with("abc123")


def test_get_extractor_result_invalid_reference() -> None:
    """
    Failure get extractor result - invalid or missing reference path param
    Returns: status code 405 (Method Not Allowed)
    """
    response = client.get("/data/extractor_result/")
    assert response.status_code == 405
