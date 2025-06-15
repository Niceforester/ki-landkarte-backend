from fastapi.testclient import TestClient
from fastapi import status

from app.main import app

client = TestClient(app)


def test_valid_url_list_returns_200():
    """
    Should fail if valid url list doesn't return http status 200 and empty json object.
    """
    response = client.post(
        "/data/crawl", json={"urls": ["https://example.com", "https://openai.com"]}
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {}  # empty object returned


def test_crawlrequest_is_none_422():
    """
    Should fail if no valid crawlrequest doesn't return http status 422.
    """
    response = client.post("/data/crawl", json=[{}])
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_crawlrequest_urls_is_none_422():
    """
    Should fail if missing urls body doesn't return http status 422.
    """
    response = client.post("/data/crawl")
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_invalid_url_422():
    """
    Should fail if invalid url list doesn't return http status 422.
    """
    response = client.post(
        "/data/crawl", json={"urls": ["https://example", "https://openai.com"]}
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
