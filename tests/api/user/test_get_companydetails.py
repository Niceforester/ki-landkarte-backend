from unittest.mock import patch
from fastapi.testclient import TestClient
from fastapi import status
from datetime import datetime
from app.main import app
from app.shared.data.company_details_model import CompanyDetails
from app.shared.data.company_db_model import ContactDBModel
from app.shared.data.shared_models import (
    UrlsModel,
    UseCaseModel,
    ReferenceModel,
    CoordinatesModel,
)

client = TestClient(app)


def create_mock_company_details():
    """
    Returns a mock CompanyDetails object for testing.
    """
    return CompanyDetails(
        cid="test-cid-123",
        name="Test Company",
        logo="https://example.com/logo.png",
        urls=UrlsModel(
            main="https://main.com",
            career="https://career.com",
            news="https://news.com",
        ),
        tags=["IT", "Cloud"],
        description="A test company for API testing.",
        use_cases=[
            UseCaseModel(
                title="Test Use Case",
                description="A use case for testing",
                references=[
                    ReferenceModel(url="https://ref.com", company_name="RefCo")
                ],
            )
        ],
        references=[ReferenceModel(url="https://ref.com", company_name="RefCo")],
        contact=ContactDBModel(
            contact_partner="Max Mustermann",
            street="Teststraße",
            no="1",
            zip="12345",
            city="Teststadt",
            phone="+49 123 456789",
            email="info@test.com",
            coordinates=CoordinatesModel(lat=51.0, lon=13.0),
        ),
        last_update=datetime(2025, 1, 1, 12, 0, 0),
        key_facts=["Fact 1", "Fact 2"],
    )


def test_get_company_details_success():
    """
    Should fail if response code isn't 200 or the returned company data is incorrect.
    """
    with patch(
        "app.services.mongo.DatabaseManager.read_company_details_db_model_from_cid"
    ) as mock_db:
        mock_db.return_value = create_mock_company_details()
        response = client.get("/data/company/details?cid=test-cid-123")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["cid"] == "test-cid-123"
        assert data["name"] == "Test Company"
        assert data["contact"]["contact_partner"] == "Max Mustermann"
        assert data["contact"]["coordinates"]["lat"] == 51.0
        assert data["contact"]["coordinates"]["lon"] == 13.0


def test_get_company_details_not_found():
    """
    Should fail if response code isn't 404 or the error message is incorrect when company is not found.
    """
    with patch(
        "app.services.mongo.DatabaseManager.read_company_details_db_model_from_cid"
    ) as mock_db:
        mock_db.side_effect = ValueError("CompanyDetails with cid notfound not found")
        response = client.get("/data/company/details?cid=notfound")
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "notfound" in response.json()["detail"]


def test_get_company_details_server_error():
    """
    Should fail if response code isn't 500 or the error message is incorrect when a server error occurs.
    """
    with patch(
        "app.services.mongo.DatabaseManager.read_company_details_db_model_from_cid"
    ) as mock_db:
        mock_db.side_effect = Exception("DB error!")
        response = client.get("/data/company/details?cid=fail")
        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert "DB error!" in response.json()["detail"]
