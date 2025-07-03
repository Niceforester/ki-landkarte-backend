from unittest.mock import patch

from fastapi.testclient import TestClient
from app.main import app
from app.shared.data.company_overview_model import (
    CompanyOverview,
    Location,
    CompaniesOverview,
)
from fastapi import status
import app.api.data.company.search as data_search


def override_mock_companies_1():
    """
    test-data for testing multible companies
    :return: test-data for first two tests
    """
    return [
        CompanyOverview(
            cid="6e4434d0-4204-4a8b-a057-1184d3b4d65a",
            logo="https://sedenius.com/wp-content/uploads/2025/01/Sednius_Black_Bg@4x.png",
            name="Sedenius Engineering GmbH",
            description="Seit 2012 gestalten wir innovative Lösungen für Mobilität, Logistik und Industrie. Mit einem erfahrenen Team aus Ingenieuren und Softwareentwicklern setzen wir Projekte um, die technische Exzellenz mit praktischen Lösungen verbinden.",
            location=Location(
                street="Bitterfelderstraße", no="7-9", zip="04129", city="Leipzig"
            ),
            tags=["Mobile Robotik", "Sensordatenverarbeitung", "Sedenius Model Car"],
        ),
        CompanyOverview(
            cid="96ee7900-c1a0-48d0-a2aa-301c50ce0aff",
            logo="edoxLogo-e1691976916270.png",
            name="e-dox",
            description="Managed Print Services, Dokumentenmanagement, Verkauf von Multifunktionsgeräte und Officedrucker von Xerox und Digitalisierung mit 360° Perspektive mit epido®",
            location=Location(
                street="Maximilianallee", no="2", zip="04129", city="Leipzig"
            ),
            tags=["Beratung", "Prozessverbesserung"],
        ),
    ]


def override_mock_companies_2():
    """
    test-data for testing one company
    :return: test-data for third test
    """
    return [
        CompanyOverview(
            cid="bc9e9a42-1a9e-45ff-8978-d50e64ed6693",
            logo="https://www.kupper-it.com/typo3conf/ext/kp_website_kp/Resources/Public/img/logoKPinvert.svg",
            name="KUPPER IT GmbH",
            description="IT. innovativ. effizient. sicher.",
            location=Location(
                street="Prager Straße", no="15", zip="04103", city="Leipzig"
            ),
            tags=[
                "IT-Infrastrukturlösungen",
                "Cloud Services",
                "Rechenzentrumsbetrieb",
                "IT-Sicherheit",
                "Softwarelösungen",
            ],
        )
    ]


def override_mock_companies_3():
    """
    test-data for testing empty
    :return: emtpy list for fourth test
    """
    return []


def override_mock_companies_failure():
    """
    test-data for forcing an exception to test bad request
    :return: None
    """
    return None


client = TestClient(app)


def test_search_with_results():
    """
    Should fail if response code isn't 200 or number of returned companies isn't 2 or the first companies name isn't "Sedenius Engineering GmbH"
    """
    with patch.object(data_search, "search_companies") as mock:
        mock.return_value = CompaniesOverview(companies=override_mock_companies_1())
        response = client.get("/user/company/search")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "companies" in data
        assert len(data["companies"]) == 2
        assert data["companies"][0]["name"] == "Sedenius Engineering GmbH"


def test_search_with_results_with_tags():
    """
    Should fail if response code isn't 200 or number of returned companies isn't 2 or the second companies name isn't "e-dox"
    """
    with patch.object(data_search, "search_companies") as mock:
        mock.return_value = CompaniesOverview(companies=override_mock_companies_1())
        response = client.get("/user/company/search?tag=hallo&tag=test")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "companies" in data
        assert len(data["companies"]) == 2
        assert data["companies"][1]["name"] == "e-dox"


def test_search_with_one_result():
    """
    Should fail if response code isn't 200 or number of returned companies isn't 1 or the second companies name isn't "KUPPER IT GmbH"
    """
    with patch.object(data_search, "search_companies") as mock:
        mock.return_value = CompaniesOverview(companies=override_mock_companies_2())
        response = client.get("/user/company/search")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data["companies"]) == 1
        assert data["companies"][0]["name"] == "KUPPER IT GmbH"


def test_search_no_results():
    """
    Should fail if response code isn't 204
    """
    with patch.object(data_search, "search_companies") as mock:
        mock.return_value = CompaniesOverview(companies=[])
        response = client.get("/user/company/search")
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert response.text == ""


def test_search_returns_400_on_failure():
    """
    Should fail if response code isn't 400 and detail isn't "Fehler beim Laden der Firmen"
    """
    with patch.object(data_search, "search_companies") as mock:
        mock.return_value = ""
        response = client.get("/user/company/search")
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.json()["detail"] == "Error while loading companies"


def teardown_function():
    """
    Dependency-Overrides
    """
    app.dependency_overrides = {}
