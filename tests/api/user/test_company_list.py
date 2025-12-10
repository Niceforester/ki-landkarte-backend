from datetime import datetime
from typing import List, Optional
from unittest.mock import MagicMock, patch

from fastapi import HTTPException

from app.api.data.company.search import search_companies
from app.shared.data.company_db_model import CompanyDBModel, ContactDBModel, UrlsModel
from app.shared.data.company_overview_db_model import CompaniesOverviewUASModel
from app.shared.data.shared_models import CoordinatesModel


def create_mock_company_db_model(
    cid: str = "company_001",
    name: str = "Example Corp",
    tags: Optional[List[str]] = None,
    city: str = "Leipzig",
) -> CompanyDBModel:
    """
    Helper to create a mock CompanyDBModel.

    Args:
        cid: Company ID
        name: Company name
        tags: list of tags
        city: city name

    Returns:
        CompanyDBModel
    """
    if tags is None:
        tags = ["KI", "Leipzig"]

    return CompanyDBModel(
        cid=cid,
        tax_no="123456789",
        urls=UrlsModel(main="url", career="url", news="url"),
        logo="logo",
        name=name,
        tags=tags,
        description_long="long",
        description_short="short",
        use_cases=[],
        references=[],
        contact=ContactDBModel(
            contact_partner="A",
            street="Main St",
            no="42",
            zip="12345",
            city=city,
            phone="",
            email="",
            coordinates=CoordinatesModel(lat=1, lon=1),
        ),
        last_update=datetime.utcnow(),
        key_facts=[],
    )


# -------------------------- TESTS --------------------------


@patch("app.api.data.company.search.DatabaseManager.read_company_db_model_search")
def test_search_no_filters(mock_db: MagicMock) -> None:
    """
    Search without query or tags.

    Args:
        mock_db: mocked DatabaseManager.read_company_db_model_search

    Returns:
        None
    """
    mock_db.return_value = [
        create_mock_company_db_model(),
        create_mock_company_db_model(cid="2"),
    ]
    result: CompaniesOverviewUASModel = search_companies([], "")
    assert len(result.companies) == 2
    assert result.companies[0].name == "Example Corp"


@patch("app.api.data.company.search.DatabaseManager.read_company_db_model_search")
def test_search_with_query(mock_db: MagicMock) -> None:
    """
    Search using text query only.

    Args:
        mock_db: mocked DatabaseManager.read_company_db_model_search

    Returns:
        None
    """
    mock_db.return_value = [create_mock_company_db_model(name="Apple Inc.")]
    result = search_companies([], "apple")
    assert len(result.companies) == 1
    assert result.companies[0].name == "Apple Inc."


@patch("app.api.data.company.search.DatabaseManager.read_company_db_model_search")
def test_search_with_tag_filter(mock_db: MagicMock) -> None:
    """
    Search and filter by tags.

    Args:
        mock_db: mocked DatabaseManager.read_company_db_model_search

    Returns:
        None
    """
    company1 = create_mock_company_db_model(cid="1", tags=["KI", "Finance"])
    company2 = create_mock_company_db_model(cid="2", tags=["KI"])
    mock_db.return_value = [company1, company2]
    result = search_companies(["KI", "Finance"], "")
    assert len(result.companies) == 1
    assert result.companies[0].cid == "1"


@patch("app.api.data.company.search.DatabaseManager.read_company_db_model_search")
def test_search_no_results(mock_db: MagicMock) -> None:
    """
    DB returns no results.

    Args:
        mock_db: mocked DatabaseManager.read_company_db_model_search

    Returns:
        None
    """
    mock_db.return_value = []
    result = search_companies([], "")
    assert len(result.companies) == 0


@patch("app.api.data.company.search.DatabaseManager.read_company_db_model_search")
def test_search_tag_no_match(mock_db: MagicMock) -> None:
    """
    Tag filtering results in empty list.

    Args:
        mock_db: mocked DatabaseManager.read_company_db_model_search

    Returns:
        None
    """
    mock_company = create_mock_company_db_model(tags=["KI"])
    mock_db.return_value = [mock_company]
    result = search_companies(["Finance"], "")
    assert len(result.companies) == 0


@patch("app.api.data.company.search.DatabaseManager.read_company_db_model_search")
def test_search_ignores_empty_tags(mock_db: MagicMock) -> None:
    """
    Empty tags in input should be ignored.

    Args:
        mock_db: mocked DatabaseManager.read_company_db_model_search

    Returns:
        None
    """
    mock_company = create_mock_company_db_model(tags=["KI"])
    mock_db.return_value = [mock_company]
    result = search_companies(["", " ", "KI"], "")
    assert len(result.companies) == 1
    assert result.companies[0].cid == "company_001"


@patch("app.api.data.company.search.DatabaseManager.read_company_db_model_search")
def test_search_db_error(mock_db: MagicMock) -> None:
    """
    DB error should raise HTTPException.

    Args:
        mock_db: mocked DatabaseManager.read_company_db_model_search

    Returns:
        None
    """
    mock_db.side_effect = Exception("DB Down")

    try:
        search_companies([], "")
        assert False, "Expected HTTPException"
    except HTTPException as e:
        assert e.status_code == 500
