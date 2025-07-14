from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


class TestUpdateCompany:
    @patch("app.api.data.update.handle_extractor_output", new_callable=AsyncMock)
    def test_page_success(self, handle_extractor_output):
        """
        Testing with completed input.
        "cid": "str",
                "tax_no": "str",
                "pages": [
                    {"url": "https::/example.com", "date": "str", "content": "str"}
        :return: Code: 200 if Test is completed
        """
        response = client.post(
            "/data/update",
            json={
                "cid": "str",
                "tax_no": "str",
                "pages": [
                    {
                        "url": "http://example.com",
                        "date": "2024-06-01T04:56:12",
                        "content": "This is a text",
                    }
                ],
            },
        )
        assert response.status_code == 200

    @patch("app.api.data.update.handle_extractor_output", new_callable=AsyncMock)
    def test_page_failure(self, handle_extractor_output):
        """
        Testing with failed input. Content of pages is missing
        "cid": "1", "tax_nom": "1245", "pages": []
        :return: Code: 422 if Test is completed
        """
        response = client.post(
            "/data/update", json={"cid": "1", "tax_no": "1245", "pages": []}
        )
        assert response.status_code == 422

    @patch("app.api.data.update.handle_extractor_output", new_callable=AsyncMock)
    def test_url_failure(self, handle_extractor_output):
        """
        Testing with failed input. Content of url is incorrect.
        :return: Code: 400 if Test is completed
        """
        response = client.post(
            "/data/update",
            json={
                "cid": "str",
                "tax_no": "str",
                "pages": [
                    {"url": "noURL", "date": "2024-06-01T04:56:12", "content": "str"}
                ],
            },
        )

        assert response.status_code == 400

    @patch("app.api.data.update.handle_extractor_output", new_callable=AsyncMock)
    def test_all_failure(self, handle_extractor_output):
        """
        Testing with failed input. Content of json is missing.
        :return: Code: 422 if Test is completed
        """
        response = client.post("/data/update", json={})

        assert response.status_code == 422

    @patch("app.api.data.update.handle_extractor_output", new_callable=AsyncMock)
    def test_cid_failure(self, handle_extractor_output):
        """
        Testing with failed input. Content of cid is incorrect.
        :return: Code: 422 if Test is completed
        """
        response = client.post(
            "/data/update",
            json={
                "cid": 1,
                "tax_no": "str",
                "pages": [{"url": ".str", "date": "str", "content": "str"}],
            },
        )
        assert response.status_code == 422
