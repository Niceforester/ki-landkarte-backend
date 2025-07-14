import threading
import time
from typing import Final

import httpx
from pydantic import ValidationError

from app.shared.data.shared_models import CoordinatesModel


class Geocoder:
    """
    service-class for fetching coordinates from nominatim with max 1 request per second
    """

    _SEARCH_URL: Final = "https://nominatim.openstreetmap.org/search"
    _RATE_LIMIT_SECONDS: Final = 1.0

    _lock = threading.Lock()
    _last_call_ts: float = 0.0

    def __init__(self, *, timeout: float = 10.0):
        self._timeout = timeout

    def lookup(
        self,
        *,
        street: str,
        no: str,
        zip: str,
        city: str,
    ) -> CoordinatesModel:
        """
        This function returns the coordinates of a company from its address through https://nominatim.openstreetmap.org/search.
        A rate limit of one request per second is kept via a mutex.
        :param street: street name
        :param no: street number
        :param zip: zip code
        :param city: city name
        :return: CoordinatesModel: coordinates
        """
        params: dict[str, str | int] = {
            "format": "json",
            "limit": 1,
            "street": f"{street} {no}",
            "postalcode": zip,
            "city": city,
        }

        # Secure rate limit
        with Geocoder._lock:
            now = time.monotonic()
            delta = now - Geocoder._last_call_ts
            if delta < Geocoder._RATE_LIMIT_SECONDS:
                time.sleep(Geocoder._RATE_LIMIT_SECONDS - delta)
            Geocoder._last_call_ts = time.monotonic()

        try:
            response = httpx.get(
                self._SEARCH_URL,
                params=params,
                headers={"User-Agent": "KI-Landkarte Mitteldeutschland"},
                timeout=self._timeout,
            )
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise ConnectionError(
                f"HTTP error while talking to Nominatim: {exc}"
            ) from exc

        results = response.json()
        if not results:
            raise LookupError("No matching coordinates found")

        hit = results[0]
        try:
            return CoordinatesModel(lat=float(hit["lat"]), lon=float(hit["lon"]))
        except (KeyError, TypeError, ValidationError) as exc:
            raise ValueError("Unexpected payload from Nominatim") from exc


def _demo() -> None:
    """
    a function to test geocoder service -> replace street, no, zip, city
    """
    svc = Geocoder()

    street = "Karl-Heine-Straße"
    no = "99"
    zip = "04229"
    city = "Leipzig"

    coords = svc.lookup(street=street, no=no, zip=zip, city=city)
    print(f"{street} {no}, {zip} {city}: {coords}")


if __name__ == "__main__":
    _demo()
    _demo()
    _demo()
