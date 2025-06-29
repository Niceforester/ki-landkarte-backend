from fastapi.testclient import TestClient
from app.main import app
from app.api.data.company.search import search_companies
from app.shared.data.company_overview_model import CompaniesOverview

client = TestClient(app)


def test_search_companies_three_tags():
    """
    tests the search_companies-func with three tags
    """
    result = search_companies(["KI", "Leipzig", "ClusterIT"])
    assert isinstance(result, CompaniesOverview)
    assert [c.name for c in result.companies] == [
        "KI GmbH",
        "IT GmbH",
        "ClusterIT GmbH",
    ]


def test_search_companies_with_one_tag():
    """
    tests the search_companies-func with one tag
    """
    result = search_companies(["Leipzig"])
    assert isinstance(result, CompaniesOverview)
    assert [c.name for c in result.companies] == ["IT GmbH"]


def test_search_companies_with_empty_tags_list_1():
    """
    tests the search_companies-func without tags - option one
    """
    result = search_companies([])
    assert isinstance(result, CompaniesOverview)
    assert [c.name for c in result.companies] == [
        "KI GmbH",
        "IT GmbH",
        "ClusterIT GmbH",
    ]


def test_search_companies_with_empty_tags_list_2():
    """
    tests the search_companies-func without tags - option two
    """
    response = client.get("/data/company/search?tags=")
    assert response.status_code == 200
