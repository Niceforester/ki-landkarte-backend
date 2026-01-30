from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
from fastapi import status
from fastapi.testclient import TestClient

from app.main_uas import app
from app.shared.data.company_db_model import CompanyDBModel, ContactDBModel
from app.shared.data.company_details_model import CompanyDetails
from app.shared.data.shared_models import (
    CoordinatesModel,
    ReferenceModel,
    UrlsModel,
    UseCaseModel,
)

client = TestClient(app)


def create_mock_company_db_model() -> CompanyDBModel:
    """A builder function for a mock CompanyDBModel object

    Returns:
        A mock CompanyDBModel object for testing.
    """
    return CompanyDBModel(
        cid="123",
        tax_no="123456789",
        urls=UrlsModel(
            main="https://company.com",
            career="https://company.com/careers",
            news="https://company.com/news",
        ),
        logo="https://company.com/logo.png",
        name="Mock Company",
        tags=["IT", "AI"],
        description_long="A detailed description of the company, including its mission, vision, and products.",
        description_short="Short desc",
        use_cases=[
            UseCaseModel(
                title="Use Case 1",
                description="How the company uses AI to automate workflows.",
                references=[
                    ReferenceModel(url="https://ref.com", company_name="RefCo")
                ],
            )
        ],
        references=[ReferenceModel(url="https://ref-main.com", company_name="MainRef")],
        contact=ContactDBModel(
            contact_partner="John Doe",
            street="Main St",
            no="42",
            zip="12345",
            city="Leipzig",
            phone="+49 123 4567890",
            email="contact@example.com",
            coordinates=CoordinatesModel(lat=51.313188, lon=12.373792),
        ),
        last_update=datetime.utcnow(),
        key_facts=["Founded 2020", "100+ employees"],
    )


def test_user_company_details_success() -> None:
    """
    Should return 200 and correct company details if found.
    """
    mock_client = AsyncMock(spec=httpx.AsyncClient)
    mock_client.get.return_value = httpx.Response(
        status_code=200,
        json=CompanyDetails.from_db_model(create_mock_company_db_model()).model_dump(
            mode="json"
        ),
        request=httpx.Request("GET", "http://das/data/company/details"),
    )

    app.state.http_client = mock_client
    app.state.limiter = MagicMock()

    with patch(
        "app.services.mongo.DatabaseManager.read_company_db_model_from_cid",
    ) as mock_db:
        mock_db.return_value = create_mock_company_db_model()
        response = client.get("/user/company/details?cid=123")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["cid"] == "123"
        assert data["name"] == "Mock Company"
        assert data["contact"]["contact_partner"] == "John Doe"
        assert data["contact"]["coordinates"]["lat"] == 51.313188
        assert data["contact"]["coordinates"]["lon"] == 12.373792


def test_user_company_details_not_found() -> None:
    """
    Should return 404 if company is not found.
    """
    mock_client = AsyncMock(spec=httpx.AsyncClient)
    mock_client.get.return_value = httpx.Response(
        status_code=404, request=httpx.Request("GET", "http://das/data/company/details")
    )

    app.state.http_client = mock_client
    app.state.limiter = MagicMock()

    with patch(
        "app.services.mongo.DatabaseManager.read_company_db_model_from_cid",
    ) as mock_db:
        mock_db.return_value = None
        response = client.get("/user/company/details?cid=notfound")
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "" in response.json()["detail"]
