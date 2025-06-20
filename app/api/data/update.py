import json

from aio_pika import message
from fastapi import HTTPException
from starlette.responses import JSONResponse

from app.services import rabbitmq
from app.services.rabbitmq import publish_message
from app.shared.data.extractorresult import ExtractorResult

Channel = rabbitmq.get_rabbitmq_connection()


def rmq_incoming_updater(message: message) -> ExtractorResult:
    try:
        body_str = message.body.decode("utf-8")
        print("Message.body -> :", body_str)
        decoded = json.loads(body_str)
        result = ExtractorResult.model_validate(decoded)
        print(result)
        return result
    except Exception as e:
        print(f"Fehler beim Parsen der Nachricht: {e}")
        return None


def rmq_outgoing_updater(extractor: ExtractorResult):
    publish_message("UPDATER_INPUT_QUEUE", extractor.to_dict())


def validation(data: ExtractorResult):
    """
    Compares the company data from the database with the extracted data.
    Updates the company data with the extracted data, if there is any new data.

    :param data: ExtractorResult with company information.
    """

    print("Validation started...")
    print(data)

    testing(data)

    return JSONResponse(
        status_code=200,
        content={"message": "OK", "cid": data.cid, "tax_no": data.tax_no},
    )  # Replying with the Status Code 200 if the Function is done


def testing(data: ExtractorResult):
    """
    Testing the Data of the Extractor Result for any empty values.
    :param data: ExtractorResult with company information.
    :return:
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
