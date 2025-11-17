from unittest.mock import AsyncMock, patch

from fastapi import status
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


@patch("app.api.data.routes.publish_message", new_callable=AsyncMock)
def test_valid_url_list_returns_200(publish_message: AsyncMock) -> None:
    """
    Should fail if valid url list doesn't return http status 200 and empty json object.
    """

    response = client.post(
        "/data/crawl", json={"urls": ["https://example.com", "https://openai.com"]}
    )
    assert response.status_code == status.HTTP_200_OK


@patch("app.api.data.routes.publish_message", new_callable=AsyncMock)
def test_crawlrequest_is_none_422(publish_message: AsyncMock) -> None:
    """
    Should fail if no valid crawlrequest doesn't return http status 422.
    """
    publish_message.return_value.status_code = status.HTTP_422_UNPROCESSABLE_ENTITY

    response = client.post("/data/crawl", json=[{}])
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


@patch("app.api.data.routes.publish_message", new_callable=AsyncMock)
def test_crawlrequest_urls_is_none_422(publish_message: AsyncMock) -> None:
    """
    Should fail if missing urls body doesn't return http status 422.
    """
    publish_message.return_value.status_code = status.HTTP_422_UNPROCESSABLE_ENTITY

    response = client.post("/data/crawl")
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


@patch("app.api.data.routes.publish_message", new_callable=AsyncMock)
def test_invalid_url_422(publish_message: AsyncMock) -> None:
    """
    Should fail if invalid url list doesn't return http status 422.
    """
    publish_message.return_value.status_code = status.HTTP_422_UNPROCESSABLE_ENTITY

    response = client.post(
        "/data/crawl", json={"urls": ["https://example", "https://openai.com"]}
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
