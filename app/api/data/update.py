import logging

from fastapi import HTTPException
from starlette.responses import Response

from app.services.rabbitmq import handle_extractor_output
from app.shared.data.extractor_result import ExtractorResult


async def validation(data: ExtractorResult) -> Response:
    """
    Updates the company data with the extracted data.
    Publishes the ExtractorResult to Updater after inserting it into the database.

    :param data: ExtractorResult with company information.
    """

    if (
        not data.pages or not data.tax_no or not data.cid
    ):  # Testing if anything is emtpy
        logging.error(
            "Validation failed (422): missing required fields (pages/tax_no/cid). cid=%s",
            getattr(data, "cid", None),
        )
        raise HTTPException(
            status_code=422,
        )

    for page in data.pages:  # Checking if the Url is correct
        if not page.url or "." not in page.url:
            logging.error(
                "Validation failed (400): invalid page url: %s",
                getattr(page, "url", None),
            )
            raise HTTPException(status_code=400)

    logging.info(
        "Sending ExtractorResult to Updater: cid=%s",
        data.cid,
    )
    await handle_extractor_output(data.model_dump_json())

    logging.info("Validation and send successful. Responding 200 for cid=%s", data.cid)
    return Response(status_code=200)
