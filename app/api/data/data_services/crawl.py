import logging
from typing import List
from urllib.parse import urlparse

import validators
from fastapi import HTTPException, status

from app.services.mongo import DatabaseManager
from app.shared.data.company_db_model import CompanyDBModel
from app.shared.data.urls import Urls

SEED = Urls(
    urls=[
        "https://it-mitteldeutschland.de/mitglieder/",
        "https://www.silicon-saxony.de/mitglieder/",
        "https://www.cluster-thueringen.de/ikt-innovative-und-produktionsnahe-dienstleistungen/",
        "https://www.itnet-th.de/ueberuns/akteure/",
        "https://www.amz-sachsen.de/lieferantenportal/",
        "https://www.gruenderstadt-leipzig.de/unternehmen/",
        "https://thueringen-startups.de/",
        "https://www.hs-merseburg.de/transfer/gruendungsservice/start-ups/",
        "https://www.startups-saxony.de/",
        "https://startup-mitteldeutschland.de/startup-datenbank/",
        "https://www.ki-sachsen.de/",
        "https://www.proki-ilmenau.de/",
        "https://ki-kollektiv.info/",
        "https://www.smart-systems-hub.de/",
    ]
)


def validate_and_normalize_urls(urls: Urls) -> Urls:
    """Validate and normalize a list of URLs.

    Strips whitespace from each URL and ensures it begins with either
    http:// or https://. After normalization, all URLs are validated.
    If any URL is invalid, an HTTP 422 exception is raised.

    Args:
      urls (Urls): An object containing a list of URLs to validate and normalize.

    Returns:
      Urls: A new `Urls` object containing the normalized and validated URLs.

    Raises:
      HTTPException: If one or more URLs fail validation (HTTP 422).
    """
    result: list[str] = []
    for raw_url in urls.urls:
        normalized_url = raw_url.strip()
        if not normalized_url.startswith(("http://", "https://")):
            normalized_url = "http://" + normalized_url
            logging.info(f"Normalized URL: {raw_url} -> {normalized_url}")
        result.append(normalized_url)

    invalid_urls = [url for url in result if not validators.url(url)]

    if invalid_urls:
        logging.error("URL validation failed: invalid URLs found: %s", invalid_urls)
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"URL validation failed: invalid URLs found: {invalid_urls}",
        )
    logging.info("All URLs validated successfully: %s", result)

    return Urls(urls=result)


def check_blacklist(urls: Urls) -> Urls:
    """Removes URLs that are blacklisted or whose domain is blacklisted.

    Args:
      urls: An Urls object containing a list of URLs to be checked.

    Returns:
      A new Urls object containing only URLs that are not blacklisted.
    """
    db = DatabaseManager()
    blacklist = db.read_all_blacklist_model()

    # Separate blacklist into full URLs and domains
    blacklist_urls = set()
    blacklist_domains = set()

    for doc in blacklist:
        url = doc.url
        normalized_url = normalize_url(url)
        blacklist_urls.add(normalized_url)

        # Extract and add domain
        domain = extract_domain(url)
        if domain:
            blacklist_domains.add(domain)

    filtered_urls = []

    for url in urls.urls:
        normalized_url = normalize_url(url)
        domain = extract_domain(url)

        # Check if URL or its domain is blacklisted
        if normalized_url in blacklist_urls:
            logging.info("Not crawling blacklisted URL: %s", url)
            continue

        if domain and domain in blacklist_domains:
            logging.info("Not crawling URL from blacklisted domain %s: %s", domain, url)
            continue

        filtered_urls.append(url)

    return Urls(urls=filtered_urls)


def extract_domain(url: str) -> str:
    """Extracts the domain from a URL.

    Args:
      url: The URL string to extract the domain from.

    Returns:
      the domain or empty string if parsing fails
    """
    try:
        parsed = urlparse(url)

        if not parsed.scheme or not parsed.netloc:
            return ""

        hostname = parsed.netloc.lower()
        return f"{parsed.scheme}://{hostname}"

    except Exception as e:
        logging.warning("Failed to extract domain from URL %s: %s", url, e)
        return ""


def normalize_url(url: str) -> str:
    """Normalizes a URL for comparison purposes.

    Args:
      url: The URL string to normalize.

    Returns:
      Normalized URL string
    """
    try:
        parsed = urlparse(url)
        hostname = parsed.netloc.lower()

        # Normalize path (remove trailing slash, except for root)
        path = parsed.path.rstrip("/") if parsed.path != "/" else "/"

        # Reconstruct URL
        normalized = f"{parsed.scheme}://{hostname}{path}"

        # Add query string if present
        if parsed.query:
            normalized += f"?{parsed.query}"

        return normalized

    except Exception as e:
        logging.warning("Failed to normalize URL %s: %s", url, e)
        return url.lower()


def collect_main_urls(db_manager: DatabaseManager) -> Urls:
    """
    Fetches all CompanyDBModel entries from the database and collects
    their main URLs into a Urls object.

    Args:
        db_manager: DatabaseManager object

    Returns:
        Urls object with main URLs
    """
    companies: List[CompanyDBModel] = db_manager.read_all_company_db_model()

    main_urls: List[str] = [
        company.urls.main for company in companies if company.urls.main
    ]

    return Urls(urls=main_urls)
