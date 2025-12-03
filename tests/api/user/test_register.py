import json
from unittest.mock import AsyncMock, MagicMock, patch

from fastapi import status
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


@patch("app.api.user.company.register.publish_message", new_callable=AsyncMock)
@patch("app.api.user.company.register.filter_and_mark_debounced")
@patch("app.api.data.crawl.DatabaseManager")
def test_company_register_valid_urls_returns_200(
    mock_db_manager: MagicMock,
    mock_filter_and_mark_debounced: MagicMock,
    mock_publish_message: AsyncMock,
) -> None:
    """
    Should return HTTP 200 if a valid url list is submitted and at least
    one URL is not debounced (i.e. will be sent to the queue).
    """
    mock_db = MagicMock()
    mock_db.read_all_black_list_model.return_value = []
    mock_db_manager.return_value = mock_db
    mock_filter_and_mark_debounced.side_effect = lambda urls: list(urls)

    response = client.post(
        "/user/company/register",
        json={"urls": ["https://example.com", "https://openai.com"]},
    )

    assert response.status_code == status.HTTP_200_OK
    mock_filter_and_mark_debounced.assert_called_once()
    mock_publish_message.assert_awaited_once()


@patch("app.api.user.company.register.publish_message", new_callable=AsyncMock)
@patch("app.api.user.company.register.filter_and_mark_debounced")
def test_company_register_all_urls_debounced_returns_200_and_no_publish(
    mock_filter_and_mark_debounced: MagicMock,
    mock_publish_message: AsyncMock,
) -> None:
    """
    Should return HTTP 200 if all URLs are debounced and nothing new is sent
    to the queue (publish_message must not be called).
    """
    mock_filter_and_mark_debounced.return_value = []

    response = client.post(
        "/user/company/register",
        json={"urls": ["https://example.com", "https://openai.com"]},
    )

    assert response.status_code == status.HTTP_200_OK
    mock_filter_and_mark_debounced.assert_called_once()
    mock_publish_message.assert_not_awaited()


@patch("app.api.user.company.register.publish_message", new_callable=AsyncMock)
@patch("app.api.user.company.register.filter_and_mark_debounced")
@patch("app.api.data.crawl.DatabaseManager")
def test_company_register_partial_debounce_only_new_urls_published(
    mock_db_manager: MagicMock,
    mock_filter_and_mark_debounced: MagicMock,
    mock_publish_message: AsyncMock,
) -> None:
    """
    Should publish only non-debounced URLs to the queue if some URLs are
    already debounced.
    """
    mock_db = MagicMock()
    mock_db.read_all_black_list_model.return_value = []
    mock_db_manager.return_value = mock_db
    mock_filter_and_mark_debounced.return_value = ["https://openai.com"]

    response = client.post(
        "/user/company/register",
        json={"urls": ["https://example.com", "https://openai.com"]},
    )

    assert response.status_code == status.HTTP_200_OK
    mock_filter_and_mark_debounced.assert_called_once()
    mock_publish_message.assert_awaited_once()

    assert mock_publish_message.await_args is not None
    queue_name, payload = mock_publish_message.await_args.args
    body = json.loads(payload)
    assert body["urls"] == ["https://openai.com"]


@patch("app.api.user.company.register.publish_message", new_callable=AsyncMock)
@patch("app.api.user.company.register.filter_and_mark_debounced")
def test_company_register_invalid_url_returns_422(
    mock_filter_and_mark_debounced: MagicMock,
    mock_publish_message: AsyncMock,
) -> None:
    """
    Should return HTTP 422 if the remaining urls (after debouncing) contain
    invalid URLs that fail validation.
    """
    mock_filter_and_mark_debounced.side_effect = lambda urls: list(urls)

    response = client.post(
        "/user/company/register",
        json={"urls": ["https://example", "https://openai.com"]},
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    mock_publish_message.assert_not_awaited()


@patch("app.api.user.company.register.publish_message", new_callable=AsyncMock)
@patch("app.api.user.company.register.filter_and_mark_debounced")
def test_company_register_body_is_none_returns_422(
    mock_filter_and_mark_debounced: MagicMock,
    mock_publish_message: AsyncMock,
) -> None:
    """
    Should return HTTP 422 if the request body is missing or not in the expected format.
    """
    response = client.post("/user/company/register")

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    mock_filter_and_mark_debounced.assert_not_called()
    mock_publish_message.assert_not_awaited()


@patch("app.api.user.company.register.publish_message", new_callable=AsyncMock)
@patch("app.api.user.company.register.filter_and_mark_debounced")
def test_company_register_urls_field_missing_returns_422(
    mock_filter_and_mark_debounced: MagicMock,
    mock_publish_message: AsyncMock,
) -> None:
    """
    Should return HTTP 422 if the 'urls' field is missing in the JSON body.
    """
    response = client.post("/user/company/register", json={})

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    mock_filter_and_mark_debounced.assert_not_called()
    mock_publish_message.assert_not_awaited()
