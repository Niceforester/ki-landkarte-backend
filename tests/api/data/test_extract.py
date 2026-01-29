from unittest.mock import AsyncMock, MagicMock, patch

from fastapi.testclient import TestClient

from app.main_das import app

client = TestClient(app)


class TestExtract:
    @patch(
        "app.api.data.data_services.extract.DatabaseManager.insert_crawl_result_db_model",
        new_callable=MagicMock,
    )
    @patch("app.api.data.data_services.extract.publish_message", new_callable=AsyncMock)
    def test_page_success(
        self, publish_message: AsyncMock, insert_crawl_result_db_model: MagicMock
    ) -> None:
        """Should fail if a valid CrawlResult is not accepted.

        Args:
            publish_message: A mock override of the publish_message method.
            insert_crawl_result_db_model: A mock override of the insert_crawl_result_db_model method.

        Returns:
            None
        """
        insert_crawl_result_db_model.return_value = (True, "id")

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

    @patch("app.api.data.data_services.extract.publish_message", new_callable=AsyncMock)
    def test_page_json_empty(self, publish_message: AsyncMock) -> None:
        """Should fail if a CrawlResult with an empty pages list is accepted.

        Args:
            publish_message: A mock override of the publish_message method.

        Returns:
            None
        """
        response = client.post(
            "/data/extract", json={"tld": "example.com", "pages": []}
        )
        assert response.status_code == 422

    @patch("app.api.data.data_services.extract.publish_message", new_callable=AsyncMock)
    def test_page_tld_empty(self, publish_message: AsyncMock) -> None:
        """Should fail if a CrawlResult with an empty tld is accepted.

        Args:
            publish_message: A mock override of the publish_message method.

        Returns:
            None
        """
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

    @patch("app.api.data.data_services.extract.publish_message", new_callable=AsyncMock)
    def test_page_tld_format_false(self, publish_message: AsyncMock) -> None:
        """Should fail if a CrawlResult with an invalid tld is accepted.

        Args:
            publish_message:  A mock override of the publish_message method.

        Returns:
            None
        """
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

    @patch("app.api.data.data_services.extract.publish_message", new_callable=AsyncMock)
    def test_page_date_empty(self, publish_message: AsyncMock) -> None:
        """Should fail if a CrawlResult with an empty date is accepted.

        Args:
            publish_message: A mock override of the publish_message method.

        Returns:
            None
        """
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

    @patch("app.api.data.data_services.extract.publish_message", new_callable=AsyncMock)
    def test_page_date_wrong(self, publish_message: AsyncMock) -> None:
        """Should fail if a CrawlResult date is wrongly formatted.

        Args:
            publish_message: A mock override of the publish_message method.

        Returns:
            None
        """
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

    @patch(
        "app.api.data.data_services.extract.DatabaseManager.insert_crawl_result_db_model",
        new_callable=MagicMock,
    )
    @patch("app.api.data.data_services.extract.publish_message", new_callable=AsyncMock)
    def test_page_date_without_time(
        self, publish_message: AsyncMock, insert_crawl_result_db_model: MagicMock
    ) -> None:
        """Should fail if a CrawlResult without time is not accepted.

        Args:
            publish_message: A mock override of the publish_message method.
            insert_crawl_result_db_model: A mock override of the insert_crawl_result_db_model method.

        Returns:
            None
        """
        insert_crawl_result_db_model.return_value = (True, "id")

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

    @patch("app.api.data.data_services.extract.publish_message", new_callable=AsyncMock)
    def test_page_html_empty(self, publish_message: AsyncMock) -> None:
        """Should fail if a CrawlResult with empty content gets accepted.

        Args:
            publish_message: A mock override of the publish_message method.

        Returns:
            None
        """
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
