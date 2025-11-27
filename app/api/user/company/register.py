import logging
from threading import Lock
from typing import Any, Iterable, List

from cachetools import TTLCache

from app.api.data.crawl import validate_urls
from app.services.rabbitmq import Queues, publish_message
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
    normalized_urls = ensure_http_prefix(urls.urls)
    urls_to_process = filter_and_mark_debounced(normalized_urls)

    if not urls_to_process:
        logging.info(
            "All submitted URLs are currently debounced; nothing sent to queue"
        )
        return

    urls.urls = urls_to_process
    validate_urls(urls)
    await publish_message(Queues.CRAWLER_INPUT.value, urls.model_dump_json())
    logging.info("Successfully sent crawl URLs to queue")


def ensure_http_prefix(urls: Iterable[str]) -> List[str]:
    """helper function for normalizing url strings
    Args:
        urls: iterable of url strings to be checked and normalized

    Returns:
        a list of url strings where each entry starts with http:// or https://
    """
    result: List[str] = []
    for raw_url in urls:
        normalized_url = raw_url.strip()
        if not normalized_url.startswith(("http://", "https://")):
            normalized_url = "http://" + normalized_url
            logging.info(f"Normalized URL: {raw_url} -> {normalized_url}")
        result.append(normalized_url)
    return result


def filter_and_mark_debounced(urls: Iterable[str]) -> List[str]:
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
                logging.info(f": {url} is already marked as debounced")
                continue

            URL_DEBOUNCE_CACHE[url] = True
            debounced.append(url)

    return debounced
