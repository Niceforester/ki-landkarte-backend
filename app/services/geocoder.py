import logging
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

    # known central german beginning of zip codes
    CENTRAL_GERMANY_ZIP_CODE_PATTERN = {
        "01",
        "02",
        "03",
        "04",
        "06",
        "07",
        "08",
        "09",
        "14",
        "29",
        "37",
        "38",
        "39",
        "98",
        "99",
    }

    def __init__(self, timeout: float = 10.0) -> None:
        """Creates an instance of Geocoder.

        Args:
            timeout: A maximum number of seconds to wait for a response.
        """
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
                wait_time = Geocoder._RATE_LIMIT_SECONDS - delta
                logging.info(f"Rate limiting active, sleeping for {wait_time:.2f}s")
                time.sleep(wait_time)
            Geocoder._last_call_ts = time.monotonic()

        logging.info(
            f"Sending request to Nominatim for address: {street} {no}, {zip} {city}"
        )

        try:
            response = httpx.get(
                self._SEARCH_URL,
                params=params,
                headers={"User-Agent": "KI-Landkarte Mitteldeutschland"},
                timeout=self._timeout,
            )
            response.raise_for_status()
        except httpx.HTTPError as exc:
            logging.error(f"HTTP error while talking to Nominatim: {exc}")
            raise ConnectionError(
                f"HTTP error while talking to Nominatim: {exc}"
            ) from exc

        results = response.json()
        logging.info(f"Received response from Nominatim: {results}")

        if not results:
            logging.warning("No matching coordinates found")
            raise LookupError("No matching coordinates found")

        hit = results[0]
        try:
            coords = CoordinatesModel(lat=float(hit["lat"]), lon=float(hit["lon"]))
            logging.info(f"Parsed coordinates: lat={coords.lat}, lon={coords.lon}")
            return coords
        except (KeyError, TypeError, ValidationError) as exc:
            logging.error(f"Unexpected payload from Nominatim: {exc}")
            raise ValueError("Unexpected payload from Nominatim") from exc

    def does_contain_central_germany_zip(self, zip_code: str) -> bool:
        """Checks if text contains a valid Central Germany zip code.

        Scans the given text for five-digit postal codes and determines whether
        any of them begin with known Central German prefixes.

        Args:
          zip_code: zip code as string.

        Returns:
          True if zip code is located in central germany.
        """
        result = zip_code[:2] in self.CENTRAL_GERMANY_ZIP_CODE_PATTERN
        if result:
            logging.info("zip_code sanity check successfull")
        return result


def _demo() -> None:
    """
    a function to test geocoder service -> replace street, no, zip, city
    """
    svc = Geocoder()

    street = "Karl-Heine-Straße"
    no = "99"
    zip = "04229"
    city = "Leipzig"

    logging.info(f"Demo lookup for: {street} {no}, {zip} {city}")
    coords = svc.lookup(street=street, no=no, zip=zip, city=city)
    logging.info(f"Result: {coords}")


if __name__ == "__main__":
    _demo()
    _demo()
    _demo()
