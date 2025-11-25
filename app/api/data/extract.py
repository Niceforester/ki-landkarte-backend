import logging

from fastapi import HTTPException
from starlette.responses import Response

from app.services.mongo import DatabaseManager
from app.services.rabbitmq import Queues, publish_message
from app.shared.data.crawl_result import CrawlResult
from app.shared.data.reference_object import ReferenceObject


# ==API endpoint==
async def extract_data(crawl_result: CrawlResult) -> Response:
    """Extract the content from a CrawlResult if the validation succeeds.

    Args:
        crawl_result: input data with domain and a list of crawled pages

    Returns
        A Response to the HTTP Request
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

    dbm = DatabaseManager()
    success, reference = dbm.insert_crawl_result_db_model(
        crawl_result=crawl_result,
    )

    if not success:
        logging.error(
            f"Writing CrawlResult with tld {crawl_result.tld} to database failed."
        )
        raise HTTPException(status_code=500)

    reference_object: ReferenceObject = ReferenceObject(id=str(reference))

    logging.info("Sending CrawlResult to ExtractorInputQueue: tld=%s", crawl_result.tld)
    await publish_message(
        Queues.EXTRACTOR_INPUT.value, reference_object.model_dump_json()
    )

    logging.info(
        "Successfully sent CrawlResult to queue. Responding 200 for tld=%s",
        crawl_result.tld,
    )
    return Response(status_code=200)
