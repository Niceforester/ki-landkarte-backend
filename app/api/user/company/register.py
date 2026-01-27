import logging
from threading import Lock
from typing import Any, List

from cachetools import TTLCache

from app.api.data.data_services.crawl import validate_and_normalize_urls
from app.api.data.routes import crawl_urls
from app.shared.data.urls import Urls

URL_DEBOUNCE_CACHE: TTLCache[str, Any] = TTLCache(
    maxsize=10_000, ttl=3600
)  # 3600s = 1h
URL_DEBOUNCE_LOCK = Lock()


async def process_company_register(urls: Urls) -> None:
    """Process submitted company URLs with normalization, debouncing and queue publishing.

    Args:
        urls: Urls object containing the list of URL strings to be normalized,
            filtered by debounce cache and validated before sending to the
            crawler queue.

    Returns:
        None. URLs that are not debounced are validated and published to the
        crawler input queue. If all URLs are currently debounced, nothing is
        sent to the queue.
    """
    urls = validate_and_normalize_urls(urls)
    urls.urls = filter_and_mark_debounced(urls.urls)

    if not urls.urls:
        logging.info(
            "All submitted URLs are currently debounced; nothing sent to queue"
        )
        return None

    await crawl_urls(urls)
    return None


def filter_and_mark_debounced(urls: List[str]) -> List[str]:
    """Filter URLs that have been processed recently and mark new ones as debounced.

    Args:
        urls: Iterable of normalized URL strings to check against the debounce cache

    Returns:
        A list of URL strings that are not currently debounced and are now
        marked as processed for the next TTL interval.
    """
    debounced: List[str] = []

    # TTLCache is not thread-safe → using Lock()
    with URL_DEBOUNCE_LOCK:
        for url in urls:
            if url in URL_DEBOUNCE_CACHE:
                logging.info(f"{url} is marked as debounced")
                continue

            URL_DEBOUNCE_CACHE[url] = True
            debounced.append(url)

    return debounced
