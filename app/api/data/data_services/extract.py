import logging

from fastapi import HTTPException
from starlette import status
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

    Raises:
        HTTPException: 400 if validation fails, 422 if no valid pages found, 500 for database errors

    Returns:
        Response: HTTP response to send to the user
    """

    if not crawl_result.tld or "." not in crawl_result.tld:
        logging.error(
            "Validation failed (400): invalid or missing tld: %s",
            getattr(crawl_result, "tld", None),
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid or missing domain: {crawl_result.tld}",
        )

    if not crawl_result.pages or not any(page.content for page in crawl_result.pages):
        logging.error(
            "Validation failed (422): no valid pages found for tld=%s",
            getattr(crawl_result, "tld", None),
        )
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"No valid pages found for domain {crawl_result.tld}",
        )

    dbm = DatabaseManager()
    success, reference = dbm.insert_crawl_result_db_model(
        crawl_result=crawl_result,
    )

    if not success:
        logging.error(
            f"Writing CrawlResult with tld {crawl_result.tld} to database failed."
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error when writing CrawlResult into database",
        )

    reference_object: ReferenceObject = ReferenceObject(id=str(reference))

    logging.info("Sending CrawlResult to ExtractorInputQueue: tld=%s", crawl_result.tld)
    await publish_message(
        Queues.EXTRACTOR_INPUT.value, reference_object.model_dump_json()
    )

    logging.info(
        "Successfully sent CrawlResult to queue. Responding 200 for tld=%s",
        crawl_result.tld,
    )
    return Response(
        status_code=status.HTTP_200_OK,
        content="Successfully sent CrawlResult to queue",
        media_type="text/plain",
    )
