from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient
from starlette import status

from app.main import app

client = TestClient(app)


valid_crawl_result = {
    "tld": "example.com",
    "pages": [
        {
            "url": "https://example.com",
            "date": "2025-10-29T12:00:00Z",
            "content": "<html>Example</html>",
        },
        {
            "url": "https://example.com/about",
            "date": "2025-10-29T12:05:00Z",
            "content": "<html>About</html>",
        },
    ],
}


invalid_crawl_result_missing_tld = {
    "pages": [
        {
            "url": "https://example.com",
            "date": "2025-10-29T12:00:00Z",
            "content": "<html>Example</html>",
        }
    ]
}

invalid_crawl_result_invalid_date = {
    "tld": "example.com",
    "pages": [
        {
            "url": "https://example.com",
            "date": "not-a-date",
            "content": "<html>Example</html>",
        }
    ],
}

empty_crawl_result = [""]


@patch("app.api.data.routes.db_manager.insert_crawl_result_db_model")
def test_post_crawl_result_success(mock_insert: MagicMock) -> None:
    """
    Successful post crawl result
    Args:
        mock_insert: mock insert method

    Returns: status code 200

    """
    mock_insert.return_value = (True, "abc123")

    response = client.post("/data/crawl_result", json=valid_crawl_result)

    assert response.status_code == 200
    assert response.json() == {"id": "abc123"}
    mock_insert.assert_called_once()


@patch("app.api.data.routes.db_manager.insert_crawl_result_db_model")
def test_post_crawl_result_db_failure(mock_insert: MagicMock) -> None:
    """
    Failure post crawl result DB-insert failure (400 Bad Request)
    Args:
        mock_insert: mock insert method

    Returns: status code 500

    """
    mock_insert.return_value = (False, None)

    response = client.post("/data/crawl_result", json=valid_crawl_result)

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert "detail" in response.json()
    mock_insert.assert_called_once()


def test_post_crawl_result_missing_field() -> None:
    """
    Failure post crawl result DB-insert failure (400 Bad Request)
    Returns: status code 422

    """
    response = client.post("/data/crawl_result", json=invalid_crawl_result_missing_tld)

    assert response.status_code == 422
    errors = response.json()["detail"]
    assert any(e["loc"][-1] == "tld" for e in errors)


def test_post_crawl_result_invalid_date() -> None:
    """
    Failure post crawl result invalid date
    Returns: status code 422

    """
    response = client.post("/data/crawl_result", json=invalid_crawl_result_invalid_date)

    assert response.status_code == 422
    errors = response.json()["detail"]
    assert any(e["loc"][-1] == "date" for e in errors)


def test_post_crawl_result_empty_body() -> None:
    """
    Failure post crawl empty body
    Returns: status code 422

    """
    response = client.post("/data/crawl_result", json=empty_crawl_result)

    assert response.status_code == 422


def test_post_crawl_result_non_json() -> None:
    """
    Failure post crawl non-json
    Returns: status code 422/400

    """
    response = client.post("/data/crawl_result", json="not a json")

    assert response.status_code in (400, 422)


@patch("app.api.data.routes.db_manager.delete_crawl_result_db_model")
def test_delete_crawl_result_success(mock_delete: MagicMock) -> None:
    """
    Successful delete crawl result
    Args:
        mock_delete: mock delete method

    Returns: status code 204

    """
    mock_delete.return_value = True

    response = client.delete("/data/crawl_result/abc123")

    assert response.status_code == 204
    mock_delete.assert_called_once_with("abc123")


@patch("app.api.data.routes.db_manager.delete_crawl_result_db_model")
def test_delete_crawl_result_failure(mock_delete: MagicMock) -> None:
    """
    Failure delete crawl result (DB deletion failed)
    Args:
        mock_delete: mock delete method

    Returns: status code 204 because there is no such reference and it is already deleted

    """
    mock_delete.return_value = False

    response = client.delete("/data/crawl_result/abc123")

    assert response.status_code == 204
    mock_delete.assert_called_once_with("abc123")


@patch("app.api.data.routes.db_manager.delete_crawl_result_db_model")
def test_delete_crawl_result_invalid_reference(mock_delete: MagicMock) -> None:
    """
    Failure delete crawl result with invalid reference type
    Returns: status code 204 because there is no such reference and it is already deleted

    """
    mock_delete.return_value = False
    response = client.delete("/data/crawl_result/12345678987654321")

    assert response.status_code == 204


@patch(
    "app.api.data.routes.db_manager.read_company_crawl_result_db_model_from_reference"
)
def test_get_crawl_result_success(mock_read: MagicMock) -> None:
    """
    Successful get crawl result
    Args:
        mock_read: mock read method

    Returns: status code 200

    """
    mock_read.return_value = valid_crawl_result

    response = client.get("/data/crawl_result/abc123")

    assert response.status_code == 200
    assert response.json() == valid_crawl_result
    mock_read.assert_called_once_with("abc123")


@patch(
    "app.api.data.routes.db_manager.read_company_crawl_result_db_model_from_reference"
)
def test_get_crawl_result_not_found(mock_read: MagicMock) -> None:
    """
    Failure get crawl result - not found or DB returns None
    Args:
        mock_read: mock read method

    Returns: status code 500

    """
    mock_read.return_value = None

    response = client.get("/data/crawl_result/abc123")

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    mock_read.assert_called_once_with("abc123")


@patch(
    "app.api.data.routes.db_manager.read_company_crawl_result_db_model_from_reference"
)
def test_get_crawl_result_exception(mock_read: MagicMock) -> None:
    """
    Failure get crawl result - unexpected exception in DB layer
    Args:
        mock_read: mock read method

    Returns: status code 500

    """
    mock_read.side_effect = Exception("DB failure")

    response = client.get("/data/crawl_result/abc123")

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    mock_read.assert_called_once_with("abc123")
