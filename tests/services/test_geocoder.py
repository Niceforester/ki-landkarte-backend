from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from app.services.geocoder import Geocoder
from app.shared.data.shared_models import CoordinatesModel


@pytest.fixture
def geocoder() -> Geocoder:
    """A builder method for a Geocoder.

    Returns:
        An instance of Geocoder
    """
    return Geocoder(timeout=5.0)


@patch("httpx.get")
def test_lookup_success(mock_get: AsyncMock, geocoder: Geocoder) -> None:
    """
    tests a successful geocoder lookup
    :param mock_get: mock-object of httpx.get
    :param geocoder: instance of Geocoder
    """
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = [{"lat": "51.0", "lon": "13.7"}]
    mock_get.return_value = mock_response

    result = geocoder.lookup(street="Teststraße", no="1", zip="01234", city="Teststadt")

    assert isinstance(result, CoordinatesModel)
    assert result.lat == 51.0
    assert result.lon == 13.7


@patch("httpx.get")
def test_lookup_no_result(mock_get: AsyncMock, geocoder: Geocoder) -> None:
    """
    tests a geocoder lookup with no result
    :param mock_get: mock-object of httpx.get
    :param geocoder: instance of Geocoder
    """
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = []
    mock_get.return_value = mock_response

    with pytest.raises(LookupError):
        geocoder.lookup(street="Unbekannt", no="999", zip="00000", city="Nirgendwo")


@patch("httpx.get")
def test_lookup_http_error(mock_get: AsyncMock, geocoder: Geocoder) -> None:
    """
    tests a geocoder lookup with an HTTP error
    :param mock_get: mock-object of httpx.get
    :param geocoder: instance of Geocoder
    """
    mock_get.side_effect = httpx.RequestError("Connection failed", request=None)

    with pytest.raises(ConnectionError):
        geocoder.lookup(street="Fehlerstraße", no="13", zip="00000", city="Errorcity")


@patch("httpx.get")
def test_lookup_invalid_json(mock_get: AsyncMock, geocoder: Geocoder) -> None:
    """
    tests a geocoder lookup with an invalid json
    :param mock_get: mock-object of httpx.get
    :param geocoder: instance of Geocoder
    """
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = [{}]  # Missing 'lat' and 'lon'
    mock_get.return_value = mock_response

    with pytest.raises(ValueError):
        geocoder.lookup(street="Broken", no="0", zip="12345", city="Nowhere")


def test_central_germany_zip_valid(geocoder: Geocoder) -> None:
    """
    tests a valid central germany zip code
    """
    result = geocoder.does_contain_central_germany_zip("04317")  # Leipzig
    assert result is True


def test_central_germany_zip_valid_other_prefix(geocoder: Geocoder) -> None:
    """
    tests another valid central germany zip code prefix
    """
    result = geocoder.does_contain_central_germany_zip("39104")  # Magdeburg
    assert result is True


def test_central_germany_zip_invalid(geocoder: Geocoder) -> None:
    """
    tests a non central germany zip code
    """
    result = geocoder.does_contain_central_germany_zip("38100")  # Braunschweig
    assert result is False


def test_central_germany_zip_too_short(geocoder: Geocoder) -> None:
    """
    tests zip code shorter than two digits
    """
    result = geocoder.does_contain_central_germany_zip("9")
    assert result is False


def test_central_germany_zip_empty_string(geocoder: Geocoder) -> None:
    """
    tests empty zip code string
    """
    result = geocoder.does_contain_central_germany_zip("")
    assert result is False
