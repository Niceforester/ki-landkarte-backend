from datetime import datetime
from unittest.mock import patch

from fastapi import status
from fastapi.testclient import TestClient

from app.main_das import app
from app.shared.data.company_db_model import ContactDBModel
from app.shared.data.company_details_model import CompanyDetails
from app.shared.data.shared_models import (
    CoordinatesModel,
    ReferenceModel,
    UrlsModel,
    UseCaseModel,
)

client = TestClient(app)


def create_mock_company_details() -> CompanyDetails:
    """
    Returns a mock CompanyDetails object for testing.
    """
    return CompanyDetails(
        cid="123",
        name="Mock Company",
        logo="https://example.com/logo.png",
        urls=UrlsModel(
            main="https://example.com",
            career="https://example.com/career",
            news="https://example.com/news",
        ),
        tags=["Tag 1", "Tag 2"],
        description="Mock description for use case",
        use_cases=[
            UseCaseModel(
                title="Mock Use Case",
                description="Mock description for use case",
                references=[
                    ReferenceModel(
                        url="https://example.com/reference", company_name="Mock Company"
                    )
                ],
            ),
            UseCaseModel(
                title="Mock Use Case 2",
                description="Mock description for use case 2",
                references=[
                    ReferenceModel(
                        url="https://example.com/reference2",
                        company_name="Mock Company 2",
                    )
                ],
            ),
        ],
        references=[
            ReferenceModel(
                url="https://example.com/reference", company_name="Mock Company"
            ),
            ReferenceModel(
                url="https://example.com/reference2", company_name="Mock Company 2"
            ),
        ],
        contact=ContactDBModel(
            contact_partner="John Doe",
            street="Karl-Liebknecht-Straße",
            no="145",
            zip="04277",
            city="Leipzig",
            phone="0123456789",
            email="info@example.com",
            coordinates=CoordinatesModel(lat=51.313188, lon=12.373792),
        ),
        last_update=datetime(1970, 1, 1),
        key_facts=["Key fact 1", "Key fact 2"],
    )


def test_get_company_details_success() -> None:
    """
    Should fail if response code isn't 200 or the returned company data is incorrect.
    """
    with patch(
        "app.services.mongo.DatabaseManager.read_company_details_db_model_from_cid"
    ) as mock_db:
        mock_db.return_value = create_mock_company_details()
        response = client.get("/data/company/details?cid=123")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["cid"] == "123"
        assert data["name"] == "Mock Company"
        assert data["contact"]["contact_partner"] == "John Doe"
        assert data["contact"]["coordinates"]["lat"] == 51.313188
        assert data["contact"]["coordinates"]["lon"] == 12.373792


def test_get_company_details_not_found() -> None:
    """
    Should fail if response code isn't 404 or the error message is incorrect when company is not found.
    """
    with patch(
        "app.services.mongo.DatabaseManager.read_company_details_db_model_from_cid"
    ) as mock_db:
        mock_db.return_value = None
        response = client.get("/data/company/details?cid=notfound")
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "notfound" in response.json()["detail"]
