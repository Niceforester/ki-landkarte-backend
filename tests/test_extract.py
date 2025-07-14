from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


class TestExtract:
    @patch("app.api.data.extract.publish_message", new_callable=AsyncMock)
    def test_page_success(self, publish_message):
        response = client.post(
            "/data/extract",
            json={
                "tld": "example.com",
                "pages": [
                    {
                        "url": "http://example.com",
                        "date": "2024-06-01T04:56:12",
                        "content": "<html></html>",
                    }
                ],
            },
        )
        assert response.status_code == 200

    @patch("app.api.data.extract.publish_message", new_callable=AsyncMock)
    def test_page_json_empty(self, publish_message):
        response = client.post(
            "/data/extract", json={"tld": "example.com", "pages": []}
        )
        assert response.status_code == 422

    @patch("app.api.data.extract.publish_message", new_callable=AsyncMock)
    def test_page_tld_empty(self, publish_message):
        response = client.post(
            "/data/extract",
            json={
                "tld": "",
                "pages": [
                    {
                        "url": "http://example.com",
                        "date": "2024-06-01",
                        "content": "<html></html>",
                    }
                ],
            },
        )
        assert response.status_code == 400

    @patch("app.api.data.extract.publish_message", new_callable=AsyncMock)
    def test_page_tld_format_false(self, publish_message):
        response = client.post(
            "/data/extract",
            json={
                "tld": "wesrgdhfg",
                "pages": [
                    {
                        "url": "http://example.com",
                        "date": "2024-06-01T05:30:29",
                        "content": "<html></html>",
                    }
                ],
            },
        )
        assert response.status_code == 400

    @patch("app.api.data.extract.publish_message", new_callable=AsyncMock)
    def test_page_date_empty(self, publish_message):
        response = client.post(
            "/data/extract",
            json={
                "tld": "example.com",
                "pages": [
                    {
                        "url": "http://example.com",
                        "date": "",
                        "content": "<html></html>",
                    }
                ],
            },
        )
        assert response.status_code == 422

    @patch("app.api.data.extract.publish_message", new_callable=AsyncMock)
    def test_page_date_wrong(self, publish_message):
        response = client.post(
            "/data/extract",
            json={
                "tld": "example.com",
                "pages": [
                    {
                        "url": "http://example.com",
                        "date": "12:30-26.05.2002",
                        "content": "<html></html>",
                    }
                ],
            },
        )
        assert response.status_code == 422

    @patch("app.api.data.extract.publish_message", new_callable=AsyncMock)
    def test_page_date_without_time(self, publish_message):
        response = client.post(
            "/data/extract",
            json={
                "tld": "example.com",
                "pages": [
                    {
                        "url": "http://example.com",
                        "date": "2002-06-24",
                        "content": "<html></html>",
                    }
                ],
            },
        )
        assert response.status_code == 200

    @patch("app.api.data.extract.publish_message", new_callable=AsyncMock)
    def test_page_html_empty(self, publish_message):
        response = client.post(
            "/data/extract",
            json={
                "tld": "example.com",
                "pages": [
                    {"url": "http://example.com", "date": "2024-06-01", "content": ""}
                ],
            },
        )
        assert response.status_code == 422
