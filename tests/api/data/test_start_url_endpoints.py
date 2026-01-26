from unittest.mock import AsyncMock, MagicMock, patch

from fastapi.testclient import TestClient

import app.api.data.routes as data_routes  # wichtig: das Modul, in dem die Endpoints definiert sind
from app.main import app

client = TestClient(app)


@patch("app.api.data.routes.crawl_urls", new_callable=AsyncMock)
def test_post_crawl_seed_success(mock_crawl: AsyncMock) -> None:
    """
    Successful POST /data/crawl/seed

    - crawl_urls is called with seed
    - endpoint returns HTTP 200
    """
    response = client.post("/data/crawl/seed")

    assert response.status_code == 200
    mock_crawl.assert_awaited_once_with(data_routes.SEED)


@patch("app.api.data.routes.crawl_urls", new_callable=AsyncMock)
@patch("app.api.data.routes.collect_main_urls")
def test_post_crawl_whitelist_success(
    mock_collect: MagicMock,
    mock_crawl: AsyncMock,
) -> None:
    """
    Successful POST /data/crawl/whitelist

    - collect_main_urls is called with db_manager
    - crawl_urls is called with the returned whitelist
    - endpoint returns HTTP 200
    """
    dummy_whitelist = MagicMock()
    mock_collect.return_value = dummy_whitelist

    response = client.post("/data/crawl/whitelist")

    assert response.status_code == 200

    mock_collect.assert_called_once_with(data_routes.db_manager)

    mock_crawl.assert_awaited_once_with(dummy_whitelist)
