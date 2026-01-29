import logging
from threading import Lock
from typing import Any, List

from cachetools import TTLCache

URL_DEBOUNCE_CACHE: TTLCache[str, Any] = TTLCache(
    maxsize=10_000, ttl=3600
)  # 3600s = 1h
URL_DEBOUNCE_LOCK = Lock()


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
