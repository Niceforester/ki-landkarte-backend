from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestExtract:
    def test_page_succes(self):
        response = client.post(
            "/data/extract",
            json={
                "tld": "example.com",
                "pages": [
                    {
                        "url": "http://example.com",
                        "date": "2024-06-01T04:56:12",
                        "html": "<html></html>",
                    }
                ],
            },
        )
        assert response.status_code == 200

    def test_page_json_empty(self):
        response = client.post(
            "/data/extract", json={"tld": "example.com", "pages": []}
        )
        assert response.status_code == 422

    def test_page_tld_empty(self):
        response = client.post(
            "/data/extract",
            json={
                "tld": "",
                "pages": [
                    {
                        "url": "http://example.com",
                        "date": "2024-06-01",
                        "html": "<html></html>",
                    }
                ],
            },
        )
        assert response.status_code == 400

    def test_page_tld_format_false(self):
        response = client.post(
            "/data/extract",
            json={
                "tld": "wesrgdhfg",
                "pages": [
                    {
                        "url": "http://example.com",
                        "date": "2024-06-01T05:30:29",
                        "html": "<html></html>",
                    }
                ],
            },
        )
        assert response.status_code == 400

    def test_page_date_empty(self):
        response = client.post(
            "/data/extract",
            json={
                "tld": "example.com",
                "pages": [
                    {"url": "http://example.com", "date": "", "html": "<html></html>"}
                ],
            },
        )
        assert response.status_code == 422

    def test_page_date_wrong(self):
        response = client.post(
            "/data/extract",
            json={
                "tld": "example.com",
                "pages": [
                    {
                        "url": "http://example.com",
                        "date": "12:30-26.05.2002",
                        "html": "<html></html>",
                    }
                ],
            },
        )
        assert response.status_code == 422

    def test_page_date_without_time(self):
        response = client.post(
            "/data/extract",
            json={
                "tld": "example.com",
                "pages": [
                    {
                        "url": "http://example.com",
                        "date": "2002-06-24",
                        "html": "<html></html>",
                    }
                ],
            },
        )
        assert response.status_code == 200

    def test_page_html_empty(self):
        response = client.post(
            "/data/extract",
            json={
                "tld": "example.com",
                "pages": [
                    {"url": "http://example.com", "date": "2024-06-01", "html": ""}
                ],
            },
        )
        assert response.status_code == 422
