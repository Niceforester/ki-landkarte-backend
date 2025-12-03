import logging
from urllib.parse import urlparse

import validators
from fastapi import HTTPException, status

from app.services.mongo import DatabaseManager
from app.shared.data.urls import Urls


def is_valid_http_url(url: str) -> bool:
    """
    Check if string is a valid http(s) URL.
    :param url: URL as string
    :return: True if string is a valid http(s) URL
    """
    if not validators.url(url):
        logging.warning("Invalid URL format detected: %s", url)
        return False
    return url.startswith("http://") or url.startswith("https://")


def validate_urls(urls: Urls) -> None:
    """
    takes list of urls and throw 422, when one of them invalid
    :param urls: Urls
    """
    invalid_urls = [url for url in urls.urls if not is_valid_http_url(url)]
    if invalid_urls:
        logging.error("URL validation failed: invalid URLs found: %s", invalid_urls)
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="One or more URLs are invalid.",
        )
    logging.info("All URLs validated successfully: %s", urls.urls)


def check_black_list(urls: Urls) -> Urls:
    """Removes URLs that are blacklisted or whose domain is blacklisted.

    Args:
      urls: An Urls object containing a list of URLs to be checked.

    Returns:
      A new Urls object containing only URLs that are not blacklisted.
    """
    db = DatabaseManager()
    blacklist = db.read_all_black_list_model()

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
