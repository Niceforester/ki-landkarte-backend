from datetime import datetime
from unittest.mock import MagicMock, patch

from fastapi import status
from fastapi.testclient import TestClient

from app.main_das import app
from app.shared.data.company_db_model import CompanyDBModel, ContactDBModel
from app.shared.data.extractor_result import ExtractorResult
from app.shared.data.page import Page
from app.shared.data.shared_models import (
    CoordinatesModel,
    ReferenceModel,
    UrlsModel,
    UseCaseModel,
)

client = TestClient(app)


@patch("app.api.data.routes.db_manager.read_extractor_result_from_tax_no")
def test_read_extractor_result_success(mock_read: MagicMock) -> None:
    """Tests successful retrieval of an ExtractorResult by tax number.

    Args:
        mock_read (MagicMock): Mock object for the db_manager.read_extractor_result_from_tax_no function.
    """
    tax_no: str = "123"
    mock_extractor_result = ExtractorResult(cid="123", tax_no=tax_no, pages=[])

    mock_read.return_value = mock_extractor_result
    response = client.get(
        f"/data/read/extractor_db_result_from_tax_no/{tax_no}",
    )

    assert ExtractorResult.model_validate(response.json()) == mock_extractor_result


@patch("app.api.data.routes.db_manager.read_extractor_result_from_tax_no")
def test_read_extractor_result_not_found(mock_read: MagicMock) -> None:
    """Tests the scenario where an ExtractorResult is not found for a given tax number.

    Args:
        mock_read (MagicMock): Mock object for the db_manager.read_extractor_result_from_tax_no function.
    """
    tax_no = "999"

    # DB returns nothing
    mock_read.return_value = None

    response = client.get(f"/data/read/extractor_db_result_from_tax_no/{tax_no}")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"] == f"ExtractorResult not found for tax_no {tax_no}"

    mock_read.assert_called_once_with(tax_no)


@patch("app.api.data.routes.db_manager.read_extractor_result_from_tax_no")
def test_read_extractor_result_internal_error(mock_read: MagicMock) -> None:
    """Tests error handling when an internal server error occurs during ExtractorResult retrieval.

    Args:
        mock_read (MagicMock): Mock object for the db_manager.read_extractor_result_from_tax_no function.
    """
    tax_no = "123"

    # Simulate DB crash
    mock_read.side_effect = Exception("DB exploded")

    response = client.get(f"/data/read/extractor_db_result_from_tax_no/{tax_no}")

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert "Error reading ExtractorResult for tax_no" in response.json()["detail"]

    mock_read.assert_called_once_with(tax_no)


mock_company_db_model = CompanyDBModel(
    cid="company_001",
    tax_no="123456789",
    urls=UrlsModel(
        main="https://company.com",
        career="https://company.com/careers",
        news="https://company.com/news",
    ),
    logo="https://company.com/logo.png",
    name="Example Corp",
    tags=["IT", "AI"],
    description_long="A detailed description of the company, including its mission, vision, and products.",
    description_short="Short desc",
    use_cases=[
        UseCaseModel(
            title="Use Case 1",
            description="How the company uses AI to automate workflows.",
            references=[ReferenceModel(url="https://ref.com", company_name="RefCo")],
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
        coordinates=CoordinatesModel(lat=51.3397, lon=12.3731),
    ),
    last_update=datetime.utcnow(),
    key_facts=["Founded 2020", "100+ employees"],
)
mock_extractor_result = ExtractorResult(
    cid="result_001",
    tax_no="123456789",
    pages=[
        Page(
            url="https://example.com/page1",
            date=datetime(2024, 1, 1, 12, 0, 0),
            content="<html><body>Sample page content here...</body></html>",
        )
    ],
)


@patch("app.api.data.routes.db_manager.read_company_db_model_from_cid")
def test_read_company_db_model_success(mock_read: MagicMock) -> None:
    """Tests successful retrieval of a CompanyDBModel by CID.

    Args:
        mock_read (MagicMock): Mock object for the db_manager.read_company_db_model_from_cid function.
    """
    cid = "CID-123"

    mock_read.return_value = mock_company_db_model

    response = client.get(f"/data/read/company_db_model_from_cid/{cid}")

    assert response.status_code == status.HTTP_200_OK
    assert CompanyDBModel.model_validate(response.json()) == mock_company_db_model

    mock_read.assert_called_once_with(cid)


@patch("app.api.data.routes.db_manager.read_company_db_model_from_cid")
def test_read_company_db_model_not_found(mock_read: MagicMock) -> None:
    """Tests the scenario where a CompanyDBModel is not found for a given CID.

    Args:
        mock_read (MagicMock): Mock object for the db_manager.read_company_db_model_from_cid function.
    """
    cid = "MISSING-CID"

    mock_read.return_value = None

    response = client.get(f"/data/read/company_db_model_from_cid/{cid}")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"] == f"CompanyDBModel not found for {cid}"

    mock_read.assert_called_once_with(cid)


@patch("app.api.data.routes.db_manager.read_company_db_model_from_cid")
def test_read_company_db_model_internal_error(mock_read: MagicMock) -> None:
    """Tests error handling when an internal server error occurs during CompanyDBModel retrieval.

    Args:
        mock_read (MagicMock): Mock object for the db_manager.read_company_db_model_from_cid function.
    """
    cid = "CID-123"

    mock_read.side_effect = Exception("Database unavailable")

    response = client.get(f"/data/read/company_db_model_from_cid/{cid}")

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert "Error reading CompanyDBModel for cid" in response.json()["detail"]

    mock_read.assert_called_once_with(cid)
