from fastapi import HTTPException, status
from app.shared.data.urls import Urls
import validators


def is_valid_http_url(url: str) -> bool:
    """
    Check if string is a valid http(s) URL.
    :param url: URL as string
    :return: True if string is a valid http(s) URL
    """
    if not validators.url(url):
        return False
    return url.startswith("http://") or url.startswith("https://")


def validate_urls(urls: Urls):
    """
    takes list of urls and throw 422, when one of them invalid
    :param urls: Urls
    """
    invalid_urls = [url for url in urls.urls if not is_valid_http_url(url)]
    if invalid_urls:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="One or more URLs are invalid.",
        )
