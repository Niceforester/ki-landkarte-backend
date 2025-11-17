import logging

from fastapi import HTTPException
from starlette.responses import Response

from app.services.rabbitmq import Queues, publish_message
from app.shared.data.crawl_result import CrawlResult


# ==API endpoint==
async def extract_data(crawl_result: CrawlResult) -> Response:
    """
    extract data from crawl result
    validation of received data:
        if tld is missing or not dot in tld, returns a 400 Bad Request
        if pages is empty or not at least one html in list, returns a 422 Unprocessable Content

    :param crawl_result: input data with domain and a list of crawled pages
    :return JSONResponse: message 'OK' and tld if input is valid
    """

    if not crawl_result.tld or "." not in crawl_result.tld:
        logging.error(
            "Validation failed (400): invalid or missing tld: %s",
            getattr(crawl_result, "tld", None),
        )
        raise HTTPException(status_code=400)
    if not crawl_result.pages or not any(page.content for page in crawl_result.pages):
        logging.error(
            "Validation failed (422): no valid pages found for tld=%s",
            getattr(crawl_result, "tld", None),
        )
        raise HTTPException(status_code=422)

    logging.info("Sending CrawlResult to ExtractorInputQueue: tld=%s", crawl_result.tld)
    await publish_message(Queues.EXTRACTOR_INPUT.value, crawl_result.model_dump_json())

    logging.info(
        "Successfully sent CrawlResult to queue. Responding 200 for tld=%s",
        crawl_result.tld,
    )
    return Response(status_code=200)
