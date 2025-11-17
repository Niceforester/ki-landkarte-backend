from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


valid_updater_result = {
    "cid": "12345",
    "tax_no": "DE123456789",
    "urls": {
        "main": "https://example.com",
        "career": "https://example.com/careers",
        "news": "https://example.com/news",
    },
    "logo": "https://example.com/logo.png",
    "name": "Example GmbH",
    "tags": ["AI", "Automation"],
    "description_long": "Example GmbH ist ein führendes Unternehmen für KI.",
    "description_short": "Führend in KI",
    "use_cases": [
        {
            "title": "Chatbot",
            "description": "Automatisierte Kundenkommunikation",
            "references": [
                {"url": "https://example.com/case1", "company_name": "Partner AG"}
            ],
        }
    ],
    "references": [{"url": "https://example.com/ref1", "company_name": "Client GmbH"}],
    "contact": {
        "contact_partner": "Max Mustermann",
        "street": "Hauptstrasse",
        "no": "10A",
        "zip": "12345",
        "city": "Berlin",
        "phone": "+49 30 123456",
        "email": "info@example.com",
    },
    "last_update": "2025-10-29T12:00:00Z",
    "key_facts": ["100 Mitarbeiter", "Gründung 2015"],
}


invalid_updater_result_missing_contact = {
    **{k: v for k, v in valid_updater_result.items() if k != "contact"}
}

invalid_updater_result_bad_contact_type = {
    **valid_updater_result,
    "contact": "not a dict",
}

empty_updater_result = [""]


@patch("app.api.data.routes.db_manager.update_company_overview_db_model")
@patch("app.api.data.routes.db_manager.update_company_db_model")
@patch("app.api.data.routes.updater_result_to_company_db_model")
@patch("app.api.data.routes.company_db_model_to_overview_db_model")
@patch("app.api.data.routes.Geocoder")
def test_post_updater_result_success(
    mock_geocoder: MagicMock,
    mock_to_overview: MagicMock,
    mock_to_company: MagicMock,
    mock_update_company: MagicMock,
    mock_update_overview: MagicMock,
) -> None:
    """
    Successful post updater result
    Returns: status code 200
    """
    mock_geocoder.return_value.lookup.return_value = {"lat": 52.52, "lon": 13.405}
    mock_to_company.return_value = MagicMock()
    mock_to_overview.return_value = MagicMock()
    mock_update_company.return_value = True
    mock_update_overview.return_value = True

    response = client.post("/data/updater_result", json=valid_updater_result)

    assert response.status_code == 200
    assert valid_updater_result["cid"]
    mock_geocoder.return_value.lookup.assert_called_once()
    mock_update_company.assert_called_once()
    mock_update_overview.assert_called_once()


@patch("app.api.data.routes.db_manager.update_company_overview_db_model")
@patch("app.api.data.routes.db_manager.update_company_db_model")
@patch("app.api.data.routes.updater_result_to_company_db_model")
@patch("app.api.data.routes.company_db_model_to_overview_db_model")
@patch("app.api.data.routes.Geocoder")
def test_post_updater_result_db_failure(
    mock_geocoder: MagicMock,
    mock_to_overview: MagicMock,
    mock_to_company: MagicMock,
    mock_update_company: MagicMock,
    mock_update_overview: MagicMock,
) -> None:
    """
    Failure post updater result - one DB update fails
    Returns: status code 400
    """
    mock_geocoder.return_value.lookup.return_value = {"lat": 52.52, "lon": 13.405}
    mock_to_company.return_value = MagicMock()
    mock_to_overview.return_value = MagicMock()
    mock_update_company.return_value = True
    mock_update_overview.return_value = False

    response = client.post("/data/updater_result", json=valid_updater_result)

    assert response.status_code == 400
    mock_update_company.assert_called_once()
    mock_update_overview.assert_called_once()


def test_post_updater_result_missing_contact() -> None:
    """
    Failure post updater result - missing contact field
    Returns: status code 422
    """
    response = client.post(
        "/data/updater_result", json=invalid_updater_result_missing_contact
    )

    assert response.status_code == 422
    errors = response.json()["detail"]
    assert any(e["loc"][-1] == "contact" for e in errors)


def test_post_updater_result_invalid_contact_type() -> None:
    """
    Failure post updater result - invalid contact type
    Returns: status code 422
    """
    response = client.post(
        "/data/updater_result", json=invalid_updater_result_bad_contact_type
    )

    assert response.status_code == 422
    errors = response.json()["detail"]
    assert any(e["loc"][-1] == "contact" for e in errors)


def test_post_updater_result_empty_body() -> None:
    """
    Failure post updater result - empty body
    Returns: status code 422
    """
    response = client.post("/data/updater_result", json=empty_updater_result)

    assert response.status_code == 422
    assert "detail" in response.json()


def test_post_updater_result_non_json() -> None:
    """
    Failure post updater result - non-JSON body
    Returns: status code 400/422
    """
    response = client.post("/data/updater_result", json="not a json")

    assert response.status_code in (400, 422)
