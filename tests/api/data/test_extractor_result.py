from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient
from starlette import status

from app.main_das import app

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

    Returns: status code 404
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
    error_description = "DB error"
    mock_read.side_effect = Exception(error_description)

    response = client.get("/data/extractor_result/abc123")

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert error_description in response.json()["detail"]
    mock_read.assert_called_once_with("abc123")


def test_get_extractor_result_invalid_reference() -> None:
    """
    Failure get extractor result - invalid or missing reference path param
    Returns: status code 405 (Method Not Allowed)
    """
    response = client.get("/data/extractor_result/")
    assert response.status_code == 405


@patch("app.api.data.routes.ExtractorResultMerger.process_extractor_result")
def test_post_extractor_result_success(mock_process: MagicMock) -> None:
    """
    Successful post extractor result
    Args:
        mock_process: mock process_extractor_result method

    Returns: status code 200 and a JSON reference object
    """
    mock_process.return_value = ("company123", True)

    response = client.post("/data/extractor_result", json=valid_extractor_result)

    assert response.status_code == 200
    assert response.json() == {"id": "company123"}
    mock_process.assert_called_once()


@patch("app.api.data.routes.ExtractorResultMerger.process_extractor_result")
def test_post_extractor_result_no_change_returns_208(mock_process: MagicMock) -> None:
    """
    Failure post extractor result - no new content
    Args:
        mock_process: mock process_extractor_result method

    Returns: status code 208 (Already Reported) and an empty body
    """
    mock_process.return_value = (SimpleNamespace(cid="company123"), False)

    response = client.post("/data/extractor_result", json=valid_extractor_result)

    assert response.status_code == 208
    mock_process.assert_called_once()
