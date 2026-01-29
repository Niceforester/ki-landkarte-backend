from unittest.mock import AsyncMock, MagicMock, patch

from fastapi import status
from fastapi.testclient import TestClient

from app.api.data.data_services.crawl import (
    collect_main_urls,
    extract_domain,
    normalize_url,
)
from app.main_das import app
from app.shared.data.blacklist_db_model import BlacklistDBModel

client = TestClient(app)


def _published_urls(publish_message: AsyncMock) -> list[str]:
    import json

    published: list[str] = []
    for call in publish_message.call_args_list:
        payload = json.loads(call.args[1])
        assert "urls" in payload
        assert isinstance(payload["urls"], list)
        assert len(payload["urls"]) == 1
        published.extend(payload["urls"])
    return published


@patch("app.api.data.routes.publish_message", new_callable=AsyncMock)
@patch("app.api.data.data_services.crawl.DatabaseManager")
def test_valid_url_list_returns_200(
    mock_db_manager: MagicMock, publish_message: AsyncMock
) -> None:
    """
    Should fail if valid url list doesn't return http status 200 and empty json object.
    """
    # Setup mock für leere Blacklist
    mock_db_instance = MagicMock()
    mock_db_manager.return_value = mock_db_instance
    mock_db_instance.read_all_blacklist_model.return_value = []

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


@patch("app.api.data.routes.publish_message", new_callable=AsyncMock)
@patch("app.api.data.data_services.crawl.DatabaseManager")
def test_blacklisted_url_is_filtered(
    mock_db_manager: MagicMock, publish_message: AsyncMock
) -> None:
    """Should filter out exact URLs that are on the blacklist."""
    mock_db = MagicMock()
    mock_db_manager.return_value = mock_db
    mock_db.read_all_blacklist_model.return_value = [
        BlacklistDBModel(url="https://malicious.com/bad-page")
    ]

    response = client.post(
        "/data/crawl",
        json={
            "urls": [
                "https://example.com",
                "https://malicious.com/bad-page",  # Should be filtered
                "https://openai.com",
            ]
        },
    )

    assert response.status_code == status.HTTP_200_OK

    published = _published_urls(publish_message)
    assert publish_message.call_count == 2
    assert "https://malicious.com/bad-page" not in published
    assert set(published) == {"https://example.com", "https://openai.com"}


@patch("app.api.data.routes.publish_message", new_callable=AsyncMock)
@patch("app.api.data.data_services.crawl.DatabaseManager")
def test_blacklisted_domain_filters_all_urls(
    mock_db_manager: MagicMock, publish_message: AsyncMock
) -> None:
    """Should filter out all URLs from a blacklisted domain."""
    mock_db = MagicMock()
    mock_db_manager.return_value = mock_db
    mock_db.read_all_blacklist_model.return_value = [
        BlacklistDBModel(url="https://www.spam.com")
    ]

    response = client.post(
        "/data/crawl",
        json={
            "urls": [
                "https://example.com",
                "https://www.spam.com/page1",
                "https://www.spam.com/page2",
                "https://www.spam.com/page3",
                "https://openai.com",
            ]
        },
    )

    assert response.status_code == status.HTTP_200_OK

    published = _published_urls(publish_message)
    assert publish_message.call_count == 2
    assert set(published) == {"https://example.com", "https://openai.com"}


@patch("app.api.data.routes.publish_message", new_callable=AsyncMock)
@patch("app.api.data.data_services.crawl.DatabaseManager")
def test_blacklist_normalizes_urls_correctly(
    mock_db_manager: MagicMock, publish_message: AsyncMock
) -> None:
    """Should normalize URLs (remove www, trailing slashes) when checking blacklist."""
    mock_db = MagicMock()
    mock_db_manager.return_value = mock_db
    mock_db.read_all_blacklist_model.return_value = [
        BlacklistDBModel(url="https://www.blocked.com/path")
    ]

    response = client.post(
        "/data/crawl",
        json={
            "urls": [
                "https://example.com",
                "https://WWW.BLOCKED.COM/PATH",  # Should match despite case
            ]
        },
    )

    assert response.status_code == status.HTTP_200_OK
    import json

    call_data = json.loads(publish_message.call_args[0][1])
    assert len(call_data["urls"]) == 1
    assert "https://example.com" in call_data["urls"]


@patch("app.api.data.routes.publish_message", new_callable=AsyncMock)
@patch("app.api.data.data_services.crawl.DatabaseManager")
def test_empty_blacklist_allows_all_urls(
    mock_db_manager: MagicMock, publish_message: AsyncMock
) -> None:
    """Should allow all URLs to pass when the blacklist is empty."""
    mock_db = MagicMock()
    mock_db_manager.return_value = mock_db
    mock_db.read_all_blacklist_model.return_value = []

    response = client.post(
        "/data/crawl",
        json={
            "urls": ["https://example.com", "https://openai.com", "https://test.com"]
        },
    )

    assert response.status_code == status.HTTP_200_OK

    published = _published_urls(publish_message)
    assert publish_message.call_count == 3
    assert set(published) == {
        "https://example.com",
        "https://openai.com",
        "https://test.com",
    }


@patch("app.api.data.routes.publish_message", new_callable=AsyncMock)
@patch("app.api.data.data_services.crawl.DatabaseManager")
def test_all_urls_blacklisted_returns_empty_list(
    mock_db_manager: MagicMock, publish_message: AsyncMock
) -> None:
    """Should return an empty list when all URLs are blacklisted."""
    mock_db = MagicMock()
    mock_db_manager.return_value = mock_db
    mock_db.read_all_blacklist_model.return_value = [
        BlacklistDBModel(url="https://blocked1.com"),
        BlacklistDBModel(url="https://blocked2.com"),
    ]

    response = client.post(
        "/data/crawl",
        json={"urls": ["https://blocked1.com", "https://blocked2.com"]},
    )

    assert response.status_code == status.HTTP_200_OK


@patch("app.api.data.routes.publish_message", new_callable=AsyncMock)
@patch("app.api.data.data_services.crawl.DatabaseManager")
def test_blacklist_with_multiple_documents(
    mock_db_manager: MagicMock, publish_message: AsyncMock
) -> None:
    """Should correctly handle multiple blacklist documents."""
    mock_db = MagicMock()
    mock_db_manager.return_value = mock_db
    mock_db.read_all_blacklist_model.return_value = [
        BlacklistDBModel(url="https://spam1.com"),
        BlacklistDBModel(url="https://spam2.com"),
        BlacklistDBModel(url="https://malicious.com/page"),
        BlacklistDBModel(url="https://phishing.com"),
    ]

    response = client.post(
        "/data/crawl",
        json={
            "urls": [
                "https://example.com",
                "https://spam1.com/page",  # Filtered
                "https://spam2.com",  # Filtered
                "https://malicious.com/page",  # Filtered
                "https://openai.com",
                "https://phishing.com/login",  # Filtered
            ]
        },
    )

    assert response.status_code == status.HTTP_200_OK

    published = _published_urls(publish_message)
    assert publish_message.call_count == 2
    assert set(published) == {"https://example.com", "https://openai.com"}


@patch("app.api.data.routes.publish_message", new_callable=AsyncMock)
@patch("app.api.data.data_services.crawl.DatabaseManager")
def test_subdomain_not_blocked_by_main_domain(
    mock_db_manager: MagicMock, publish_message: AsyncMock
) -> None:
    """Should not block subdomains if only the main domain is blacklisted."""
    mock_db = MagicMock()
    mock_db_manager.return_value = mock_db
    mock_db.read_all_blacklist_model.return_value = [
        BlacklistDBModel(url="https://example.com")
    ]

    response = client.post(
        "/data/crawl",
        json={
            "urls": [
                "https://example.com/page",  # Should be filtered (same domain)
                "https://subdomain.example.com",  # Should NOT be filtered
                "https://api.example.com",  # Should NOT be filtered
            ]
        },
    )

    assert response.status_code == status.HTTP_200_OK

    published = _published_urls(publish_message)
    assert publish_message.call_count == 2
    assert set(published) == {
        "https://subdomain.example.com",
        "https://api.example.com",
    }


def test_extract_domain_basic() -> None:
    """Should correctly extract and normalize the domain from a valid URL."""
    url = "https://www.Example.com/path/page"
    result = extract_domain(url)
    assert result == "https://www.example.com"


def test_extract_domain_invalid_url() -> None:
    """Should return an empty string when the URL cannot be parsed."""
    url = "not-a-valid-url"
    result = extract_domain(url)
    assert result == ""


def test_normalize_url_basic() -> None:
    """Should normalize hostname and remove trailing slashes correctly."""
    url = "https://WWW.Example.COM/Some/Path/"
    result = normalize_url(url)
    assert result == "https://www.example.com/Some/Path"


def test_normalize_url_with_query() -> None:
    """Should retain query parameters when normalizing URLs."""
    url = "https://example.com/path/?id=123&Sort=asc"
    result = normalize_url(url)
    assert result == "https://example.com/path?id=123&Sort=asc"


def test_collect_main_urls_collects_all_main_urls() -> None:
    """
    Should collect all main URLs from CompanyDBModel entries into a Urls object.
    """
    # Arrange: mock db_manager with some fake companies
    mock_db_manager = MagicMock()

    company1 = MagicMock()
    company1.urls = MagicMock(main="https://company1.com")

    company2 = MagicMock()
    company2.urls = MagicMock(main="https://company2.com")

    mock_db_manager.read_all_company_db_model.return_value = [company1, company2]

    # Act
    result = collect_main_urls(mock_db_manager)

    # Assert
    mock_db_manager.read_all_company_db_model.assert_called_once()
    assert result.urls == ["https://company1.com", "https://company2.com"]


def test_collect_main_urls_ignores_empty_main() -> None:
    """
    Should ignore companies with empty main URL.
    """
    mock_db_manager = MagicMock()

    company_with_main = MagicMock()
    company_with_main.urls = MagicMock(main="https://valid.com")

    company_with_empty_main = MagicMock()
    company_with_empty_main.urls = MagicMock(main="")

    mock_db_manager.read_all_company_db_model.return_value = [
        company_with_main,
        company_with_empty_main,
    ]

    # Act
    result = collect_main_urls(mock_db_manager)

    # Assert
    mock_db_manager.read_all_company_db_model.assert_called_once()
    assert result.urls == ["https://valid.com"]
