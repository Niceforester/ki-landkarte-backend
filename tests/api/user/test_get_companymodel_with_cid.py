from unittest.mock import patch
from datetime import datetime
from fastapi.testclient import TestClient
from fastapi import status

from app.main import app
from app.shared.data.company_model import CompanyModel, ContactModel
from app.shared.data.shared_models import (
    UrlsModel,
    UseCaseModel,
    ReferenceModel,
    CoordinatesModel,
)

client = TestClient(app)


def create_mock_company():
    """
    Creates a mock CompanyModel for testing purposes.

    :return: CompanyModel instance with test data
    """
    return CompanyModel(
        cid="6e4434d0-4204-4a8b-a057-1184d3b4d65a",
        tax_no="123456789",
        urls=UrlsModel(
            main="https://example.com",
            career="https://example.com/careers",
            news="https://example.com/news",
        ),
        logo="https://example.com/logo.png",
        name="Test Company GmbH",
        tags=["Technology", "Innovation"],
        description_long="This is a long description of the test company.",
        description_short="A test company",
        use_cases=[
            UseCaseModel(
                title="Test Use Case",
                description="A test use case description",
                references=[
                    ReferenceModel(
                        url="https://example.com/reference",
                        company_name="Reference Company",
                    )
                ],
            )
        ],
        references=[
            ReferenceModel(
                url="https://example.com/reference", company_name="Reference Company"
            )
        ],
        contact=ContactModel(
            contact_partner="John Doe",
            street="Test Street",
            no="123",
            zip="12345",
            city="Test City",
            phone="+49 123 456789",
            email="test@example.com",
            coordinates=CoordinatesModel(lat=52.5200, lon=13.4050),
        ),
        last_update=datetime(2025, 1, 1, 12, 0, 0),
        key_facts=["Fact 1", "Fact 2"],
    )


def test_get_company_details_returns_company_model():
    """
    Tests that get_company_details returns a CompanyModel when the company ID is found.

    Uses mocking to simulate the database returning a CompanyModel.
    Asserts that the response status is 200 and the returned data matches the expected company.
    """
    with patch(
        "app.services.mongo.DatabaseManager.read_company_db_model_from_cid"
    ) as mock_db:
        mock_company = create_mock_company()
        mock_db.return_value = mock_company

        response = client.get(
            "/data/company/details?cid=6e4434d0-4204-4a8b-a057-1184d3b4d65a"
        )

        assert response.status_code == status.HTTP_200_OK
        response_data = response.json()
        assert response_data["cid"] == "6e4434d0-4204-4a8b-a057-1184d3b4d65a"
        assert response_data["name"] == "Test Company GmbH"
        assert response_data["tax_no"] == "123456789"


def test_get_company_details_returns_404_when_not_found():
    """
    Tests that get_company_details returns 404 when no company matches the given ID.

    Uses mocking to simulate the database raising a ValueError when the company is not found.
    Asserts that the response status is 404 and contains an appropriate error message.
    """
    with patch(
        "app.services.mongo.DatabaseManager.read_company_db_model_from_cid"
    ) as mock_db:
        mock_db.side_effect = ValueError("Company with cid nonexistent-id not found")

        response = client.get("/data/company/details?cid=nonexistent-id")

        assert response.status_code == status.HTTP_404_NOT_FOUND
        response_data = response.json()
        assert "Company with cid nonexistent-id not found" in response_data["detail"]


def test_get_company_details_returns_500_on_database_error():
    """
    Tests that get_company_details returns 500 when an unexpected database error occurs.

    Uses mocking to simulate the database raising a generic Exception.
    Asserts that the response status is 500 and contains an appropriate error message.
    """
    with patch(
        "app.services.mongo.DatabaseManager.read_company_db_model_from_cid"
    ) as mock_db:
        mock_db.side_effect = Exception("Database connection error")

        response = client.get("/data/company/details?cid=test-id")

        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        response_data = response.json()
        assert (
            "Internal server error: Database connection error"
            in response_data["detail"]
        )
