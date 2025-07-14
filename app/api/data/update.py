from fastapi import HTTPException
from starlette.responses import Response

from app.services.rabbitmq import handle_extractor_output
from app.shared.data.extractor_result import ExtractorResult


async def validation(data: ExtractorResult):
    """
    Updates the company data with the extracted data.
    Publishes the ExtractorResult to Updater after inserting it into the database.

    :param data: ExtractorResult with company information.
    """
    if (
        not data.pages or not data.tax_no or not data.cid
    ):  # Testing if anything is emtpy
        raise HTTPException(
            status_code=422,
        )

    for page in data.pages:  # Checking if the Url is correct
        if not page.url or "." not in page.url:
            raise HTTPException(status_code=400)

    await handle_extractor_output(data.model_dump_json())

    return Response(status_code=200)
