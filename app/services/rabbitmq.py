import os
from enum import Enum
from typing import List

import aio_pika
from aio_pika import connect_robust
from aio_pika.abc import AbstractRobustConnection, AbstractRobustChannel

from pydantic import ValidationError

from app.services.extractor_result_merger import ExtractorResultMerger
from app.shared.data.crawl_result import CrawlResult
from app.shared.data.extractor_result import ExtractorResult

from app.services.mongo import DatabaseManager
import json as jsonlib
from app.services.geocoder import Geocoder
from app.shared.data.company_db_model import CompanyDBModel
from app.shared.data.company_db_model import ContactDBModel
from app.shared.data.company_overview_db_model import CompanyOverviewDBModel, Location
from app.shared.data.shared_models import CoordinatesModel
from app.shared.data.updater_result import UpdaterResult

RABBITMQ_USERNAME = os.getenv("RABBITMQ_USERNAME", "guest")
RABBITMQ_PASSWORD = os.getenv("RABBITMQ_PASSWORD", "guest")
RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBITMQ_URL = f"amqp://{RABBITMQ_USERNAME}:{RABBITMQ_PASSWORD}@{RABBITMQ_HOST}:5672/"


class Queues(Enum):
    CRAWLER_INPUT = "CRAWLER_INPUT_QUEUE"
    CRAWLER_OUTPUT = "CRAWLER_OUTPUT_QUEUE"
    EXTRACTOR_INPUT = "EXTRACTOR_INPUT_QUEUE"
    EXTRACTOR_OUTPUT = "EXTRACTOR_OUTPUT_QUEUE"
    UPDATER_INPUT = "UPDATER_INPUT_QUEUE"
    UPDATER_OUTPUT = "UPDATER_OUTPUT_QUEUE"


def get_consumer_queues() -> List[str]:
    """
    Create and return a list of queues the backend needs to consume.

    :return: A list of the consumer queue names.
    """
    return [
        Queues.CRAWLER_OUTPUT.value,
        Queues.EXTRACTOR_OUTPUT.value,
        Queues.UPDATER_OUTPUT.value,
    ]


async def get_rabbitmq_connection() -> AbstractRobustConnection:
    """
    Establish and return a robust connection to RabbitMQ.

    :return: A robust aio_pika connection instance.
    """
    return await connect_robust(RABBITMQ_URL)


async def consume_queue(channel: AbstractRobustChannel, queue_name: str) -> None:
    """
    Consume messages from a queue asynchronously.

    :param channel: The name of the channel to consume from.
    :param queue_name: The name of the queue to consume messages from.
    :return: None
    """
    queue = await channel.declare_queue(queue_name, durable=True)

    async with queue.iterator() as queue_iter:
        async for message in queue_iter:
            async with message.process():
                print(f"Received from {queue_name}: {message.body.decode()}")
                body = message.body.decode()

                try:
                    if queue_name == Queues.CRAWLER_OUTPUT.value:
                        await handle_crawler_output(body)
                    elif queue_name == Queues.EXTRACTOR_OUTPUT.value:
                        await handle_extractor_output(body)
                    elif queue_name == Queues.UPDATER_OUTPUT.value:
                        data = jsonlib.loads(body)

                        contact = data.get("contact")
                        if not contact:
                            raise ValueError("No contact found")

                        coordinates: CoordinatesModel = Geocoder().lookup(
                            street=contact.get("street"),
                            city=contact.get("city"),
                            zip=contact.get("zip"),
                            no=contact.get("no"),
                        )
                        if coordinates is None:
                            raise ValueError("No coordinates found")

                        updater_result: UpdaterResult = UpdaterResult(**data)
                        company_db_model = updater_result_to_company_db_model(
                            updater_result, coordinates
                        )

                        print(company_db_model)
                        await handle_updater_output(company_db_model)
                    else:
                        print(f"Unknown queue: {queue_name}")
                except ValidationError as e:
                    print(f"Validation error in queue {queue_name}: {e}")
                except Exception as e:
                    print(f"Unexpected error in queue {queue_name}: {e}")


def company_db_model_to_overview_db_model(
    company_db_model: CompanyDBModel,
) -> CompanyOverviewDBModel:
    result = CompanyOverviewDBModel(
        cid=company_db_model.cid,
        logo=company_db_model.logo,
        name=company_db_model.name,
        description=company_db_model.description_short,
        location=Location(
            street=company_db_model.contact.street,
            no=company_db_model.contact.no,
            zip=company_db_model.contact.zip,
            city=company_db_model.contact.city,
            coordinates=company_db_model.contact.coordinates,
        ),
        tags=company_db_model.tags,
    )
    return result


def updater_result_to_company_db_model(
    updater_result: UpdaterResult, coordinates: CoordinatesModel
) -> CompanyDBModel:
    db_dict = updater_result.model_dump()

    contact_dict = db_dict["contact"]
    contact_db = ContactDBModel(
        contact_partner=contact_dict["contact_partner"],
        street=contact_dict["street"],
        no=contact_dict["no"],
        zip=contact_dict["zip"],
        city=contact_dict["city"],
        phone=contact_dict["phone"],
        email=contact_dict["email"],
        coordinates=coordinates,
    )

    db_dict["contact"] = contact_db
    return CompanyDBModel(**db_dict)


async def publish_message(queue_name: str, message: str) -> None:
    """
    Publish a message to a RabbitMQ queue.

    :param queue_name: The name of the queue to publish to.
    :param message: The message to publish.
    :return: None
    """
    connection = await aio_pika.connect_robust(RABBITMQ_URL)
    async with connection:
        channel = await connection.channel()
        await channel.declare_queue(queue_name, durable=True)
        await channel.default_exchange.publish(
            aio_pika.Message(body=message.encode()),
            routing_key=queue_name,
        )


async def handle_crawler_output(body: str):
    """
    Send the Message from the Crawler Output Queue to Extractor Input Queue.
    :param body: Message from the Crawler Output Queue (Crawl_Result).
    """
    try:
        data = jsonlib.loads(body)
        for domain in data:
            crawl_result = CrawlResult(**domain)
            await publish_message(
                Queues.EXTRACTOR_INPUT.value, crawl_result.model_dump_json()
            )
    except Exception as e:
        print(f"Invalid Json: {e}")


async def handle_extractor_output(body: str):
    """Processes a message from the Extractor Output Queue.

    Loads the message, merges or persists the extractor result in the database,
    and publishes the merged result to the Updater Input Queue.

    Args:
        body: The message body from the Extractor Output Queue as a JSON string.

    Returns:
        None

    Raises:
        Exception: If an unexpected error occurs during database operations or message publishing.
    """
    try:
        data = jsonlib.loads(body)
        result = ExtractorResult(**data)
        db_manager = DatabaseManager()

        final_result = ExtractorResultMerger.process_extractor_result(
            db_manager, result
        )

        await publish_message(
            Queues.UPDATER_INPUT.value, final_result.model_dump_json()
        )

    except Exception as e:
        print(f"Error in handle_extractor_output: {e}")


async def handle_updater_output(company: CompanyDBModel):
    """
    Handle the Output from the Updater
    :param body: Message from the Updater Output Queue (CompanyDBModel).
    """
    try:
        update_company_db_model_in_db(company)
        update_company_overview_db_model_in_db(
            company_db_model_to_overview_db_model(company)
        )
    except Exception as e:
        print(f"Error converting or updating DB model: {e}")


def update_company_db_model_in_db(new_company: CompanyDBModel):
    db_manager = DatabaseManager()
    db_manager.update_company_db_model(new_company)


def update_company_overview_db_model_in_db(new_company: CompanyOverviewDBModel):
    db_manager = DatabaseManager()
    db_manager.update_company_overview_db_model(new_company)


async def handle_crawler_input(body: str):
    print("EXTRACTOR INPUT Received:", body)

    await publish_message(Queues.CRAWLER_INPUT.value, body)


async def start_consumers():
    """
    Build Connection to RabbitMQ and start consumers.
    """
    connection = await get_rabbitmq_connection()
    channel = await connection.channel()

    consumers = [
        (Queues.CRAWLER_INPUT.value, handle_crawler_input),
        (Queues.CRAWLER_OUTPUT.value, handle_crawler_output),
        (Queues.EXTRACTOR_OUTPUT.value, handle_extractor_output),
        (Queues.UPDATER_OUTPUT.value, handle_updater_output),
    ]

    for queue_name, handler in consumers:
        queue = await channel.declare_queue(queue_name, durable=True)

        async def consumer_wrapper(msg):
            async with msg.process():
                await handler(msg.body.decode())

        await queue.consume(consumer_wrapper)
