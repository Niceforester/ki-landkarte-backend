from unittest.mock import patch

from fastapi.testclient import TestClient
from app.main import app
from app.api.data.company.search import search_companies
from app.shared.data.company_overview_db_model import (
    CompanyOverviewDBModel,
    CompaniesOverviewUASModel,
    Location,
)

from app.shared.data.shared_models import CoordinatesModel

client = TestClient(app)


@patch("app.services.mongo.DatabaseManager.read_all_company_overview_db_model")
def test_search_companies_three_tags(mock_read_all):
    """
    tests the search_companies-func with three tags
    """

    mock_read_all.return_value = CompaniesOverviewUASModel(
        companies=[
            CompanyOverviewDBModel(
                cid="1",
                logo="https://example.com/logo1.png",
                name="KI GmbH",
                description="Ein innovatives KI-Unternehmen",
                location=Location(
                    street="Musterstraße",
                    no="1",
                    zip="12345",
                    city="Leipzig",
                    coordinates=CoordinatesModel(lat=123124.12, lon=123124.12),
                ),
                tags=["KI"],
            ),
            CompanyOverviewDBModel(
                cid="2",
                logo="https://example.com/logo2.png",
                name="IT GmbH",
                description="Ein innovatives IT-Unternehmen",
                location=Location(
                    street="Musterstraße",
                    no="2",
                    zip="12345",
                    city="Leipzig",
                    coordinates=CoordinatesModel(lat=123124.12, lon=123124.12),
                ),
                tags=["KI", "Leipzig"],
            ),
            CompanyOverviewDBModel(
                cid="3",
                logo="https://example.com/logo3.png",
                name="ClusterIT GmbH",
                description="Cluster-Systemhaus",
                location=Location(
                    street="Infrastrukturweg",
                    no="3",
                    zip="54321",
                    city="Dresden",
                    coordinates=CoordinatesModel(lat=123124.12, lon=123124.12),
                ),
                tags=["ClusterIT"],
            ),
        ]
    )

    result = search_companies(["KI", "Leipzig", "ClusterIT"])
    assert isinstance(result, CompaniesOverviewUASModel)
    assert [c.name for c in result.companies] == [
        "KI GmbH",
        "IT GmbH",
        "ClusterIT GmbH",
    ]


@patch("app.services.mongo.DatabaseManager.read_all_company_overview_db_model")
def test_search_companies_with_one_tag(mock_read_all):
    """
    tests the search_companies-func with one tag
    """
    mock_read_all.return_value = CompaniesOverviewUASModel(
        companies=[
            CompanyOverviewDBModel(
                cid="1",
                logo="https://example.com/logo1.png",
                name="KI GmbH",
                description="Ein innovatives KI-Unternehmen",
                location=Location(
                    street="Musterstraße",
                    no="1",
                    zip="12345",
                    city="Leipzig",
                    coordinates=CoordinatesModel(lat=123124.12, lon=123124.12),
                ),
                tags=["KI"],
            ),
            CompanyOverviewDBModel(
                cid="2",
                logo="https://example.com/logo2.png",
                name="IT GmbH",
                description="Ein innovatives IT-Unternehmen",
                location=Location(
                    street="Musterstraße",
                    no="2",
                    zip="12345",
                    city="Leipzig",
                    coordinates=CoordinatesModel(lat=123124.12, lon=123124.12),
                ),
                tags=["KI", "Leipzig"],
            ),
            CompanyOverviewDBModel(
                cid="3",
                logo="https://example.com/logo3.png",
                name="ClusterIT GmbH",
                description="Cluster-Systemhaus",
                location=Location(
                    street="Infrastrukturweg",
                    no="3",
                    zip="54321",
                    city="Dresden",
                    coordinates=CoordinatesModel(lat=123124.12, lon=123124.12),
                ),
                tags=["ClusterIT"],
            ),
        ]
    )
    result = search_companies(["Leipzig"])
    assert isinstance(result, CompaniesOverviewUASModel)
    assert [c.name for c in result.companies] == ["IT GmbH"]


@patch("app.services.mongo.DatabaseManager.read_all_company_overview_db_model")
def test_search_companies_with_empty_tags_list_1(mock_read_all):
    """
    tests the search_companies-func without tags - option one
    """
    mock_read_all.return_value = CompaniesOverviewUASModel(
        companies=[
            CompanyOverviewDBModel(
                cid="1",
                logo="https://example.com/logo1.png",
                name="KI GmbH",
                description="Ein innovatives KI-Unternehmen",
                location=Location(
                    street="Musterstraße",
                    no="1",
                    zip="12345",
                    city="Leipzig",
                    coordinates=CoordinatesModel(lat=123124.12, lon=123124.12),
                ),
                tags=["KI"],
            ),
            CompanyOverviewDBModel(
                cid="2",
                logo="https://example.com/logo2.png",
                name="IT GmbH",
                description="Ein innovatives IT-Unternehmen",
                location=Location(
                    street="Musterstraße",
                    no="2",
                    zip="12345",
                    city="Leipzig",
                    coordinates=CoordinatesModel(lat=123124.12, lon=123124.12),
                ),
                tags=["KI", "Leipzig"],
            ),
            CompanyOverviewDBModel(
                cid="3",
                logo="https://example.com/logo3.png",
                name="ClusterIT GmbH",
                description="Cluster-Systemhaus",
                location=Location(
                    street="Infrastrukturweg",
                    no="3",
                    zip="54321",
                    city="Dresden",
                    coordinates=CoordinatesModel(lat=123124.12, lon=123124.12),
                ),
                tags=["ClusterIT"],
            ),
        ]
    )
    result = search_companies([])
    assert isinstance(result, CompaniesOverviewUASModel)
    assert [c.name for c in result.companies] == [
        "KI GmbH",
        "IT GmbH",
        "ClusterIT GmbH",
    ]


@patch("app.services.mongo.DatabaseManager.read_all_company_overview_db_model")
def test_search_companies_with_empty_tags_list_2(mock_read_all):
    """
    tests the search_companies-func without tags - option two
    """
    mock_read_all.return_value = CompaniesOverviewUASModel(
        companies=[
            CompanyOverviewDBModel(
                cid="1",
                logo="https://example.com/logo1.png",
                name="KI GmbH",
                description="Ein innovatives KI-Unternehmen",
                location=Location(
                    street="Musterstraße",
                    no="1",
                    zip="12345",
                    city="Leipzig",
                    coordinates=CoordinatesModel(lat=123124.12, lon=123124.12),
                ),
                tags=["KI"],
            ),
            CompanyOverviewDBModel(
                cid="2",
                logo="https://example.com/logo2.png",
                name="IT GmbH",
                description="Ein innovatives IT-Unternehmen",
                location=Location(
                    street="Musterstraße",
                    no="2",
                    zip="12345",
                    city="Leipzig",
                    coordinates=CoordinatesModel(lat=123124.12, lon=123124.12),
                ),
                tags=["KI", "Leipzig"],
            ),
            CompanyOverviewDBModel(
                cid="3",
                logo="https://example.com/logo3.png",
                name="ClusterIT GmbH",
                description="Cluster-Systemhaus",
                location=Location(
                    street="Infrastrukturweg",
                    no="3",
                    zip="54321",
                    city="Dresden",
                    coordinates=CoordinatesModel(lat=123124.12, lon=123124.12),
                ),
                tags=["ClusterIT"],
            ),
        ]
    )
    response = client.get("/data/company/search?tags=")
    assert response.status_code == 200
