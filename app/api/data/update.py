import logging

from fastapi import HTTPException
from starlette.responses import Response

from app.services.mongo import DatabaseManager
from app.services.rabbitmq import handle_extractor_output
from app.shared.data.extractor_result import ExtractorResult
from app.shared.data.reference_object import ReferenceObject


async def validation(extractor_result: ExtractorResult) -> Response:
    """Writes the ExtractorResult in the DB, creates a ReferenceObject to the Entry and publishes it to the Updater Input Queue.

    Args:
        extractor_result: An ExtractorResult object with company information

    Returns:
        A Response to the HTTP Request
    """

    if (
        not extractor_result.pages
        or not extractor_result.tax_no
        or not extractor_result.cid
    ):  # Testing if anything is emtpy
        logging.error(
            "Validation failed (422): missing required fields (pages/tax_no/cid). cid=%s",
            getattr(extractor_result, "cid", None),
        )
        raise HTTPException(
            status_code=422,
        )

    for page in extractor_result.pages:  # Checking if the Url is correct
        if not page.url or "." not in page.url:
            logging.error(
                "Validation failed (400): invalid page url: %s",
                getattr(page, "url", None),
            )
            raise HTTPException(status_code=400)

    logging.info(
        "Sending ExtractorResult to Updater: cid=%s",
        extractor_result.cid,
    )

    dbm = DatabaseManager()
    success, reference = dbm.insert_extractor_db_result(
        extractor_result=extractor_result,
    )

    if not success:
        logging.error(
            f"Writing ExtractorResult with cid {extractor_result.cid} to database failed."
        )
        raise HTTPException(status_code=500)

    reference_object: ReferenceObject = ReferenceObject(id=str(reference))

    await handle_extractor_output(reference_object.model_dump_json())

    logging.info(
        "Validation and send successful. Responding 200 for cid=%s",
        extractor_result.cid,
    )
    return Response(status_code=200)
