import os
import logging
from enum import Enum
from typing import List

import aio_pika
from aio_pika import connect_robust
from aio_pika.abc import AbstractRobustConnection, AbstractRobustChannel

from pydantic import ValidationError


import json as jsonlib
from app.shared.data.company_db_model import CompanyDBModel
from app.shared.data.company_db_model import ContactDBModel
from app.shared.data.company_overview_db_model import CompanyOverviewDBModel, Location
from app.shared.data.reference_object import ReferenceObject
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
                body = message.body.decode()
                logging.info("Received message from %s", queue_name)

                try:
                    if queue_name == Queues.CRAWLER_OUTPUT.value:
                        await handle_crawler_output(body)
                    elif queue_name == Queues.EXTRACTOR_OUTPUT.value:
                        await handle_extractor_output(body)
                    elif queue_name == Queues.UPDATER_OUTPUT.value:
                        await handle_updater_output(body)
                    else:
                        logging.warning(f"Unknown queue: {queue_name}")
                except ValidationError as e:
                    logging.error(f"Validation error in queue {queue_name}: {e}")
                except Exception as e:
                    logging.error(f"Unexpected error in queue {queue_name}: {e}")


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
    """Publish a message to a RabbitMQ queue.

    Args:
        queue_name: The name of the queue to publish to
        message: The message to publish

    Returns:
        None
    """
    connection = await aio_pika.connect_robust(RABBITMQ_URL)
    async with connection:
        channel = await connection.channel()
        await channel.declare_queue(queue_name, durable=True)
        await channel.default_exchange.publish(
            aio_pika.Message(body=message.encode()),
            routing_key=queue_name,
        )
        logging.info("Published to queue %s", queue_name)


async def handle_crawler_output(body: str):
    """Handles the crawler output from RabbitMQ.

    Args:
        body: The ID of the crawler output.

    Returns:
        The CrawlResult with the matching refernence

    """
    try:
        data = jsonlib.loads(body)
        for reference in data:
            reference_object = ReferenceObject.model_validate(reference)
            logging.info(f"Forwarding ReferenceObject: {reference_object.id}")
            await publish_message(
                Queues.EXTRACTOR_INPUT.value, reference_object.model_dump_json()
            )
    except Exception as e:
        logging.error(f"Invalid Json: {e}")


async def handle_extractor_output(body: str):
    """
    Send the Message from the Extractor Output Queue to Updater Input Queue,
    and persist the result to the database.

    Args:
        body: Message from the Extractor Output Queue (ReferenceObject).

    Returns:
        None

    Raises:
           Exception: If an unexpected error occurs during validation or message publishing.
    """
    try:
        reference_object = ReferenceObject.model_validate_json(body)
        logging.info(f"Forwarding ReferenceObject: {reference_object.id}")

        await publish_message(
            Queues.UPDATER_INPUT.value, reference_object.model_dump_json()
        )
    except Exception as e:
        logging.error(f"Invalid Json: {e}")


async def handle_updater_output(body: str):
    """
    Handle the Output from the Updater
    :param body: Message from the Updater Output Queue (CompanyDBModel).
    """
    try:
        _ = ReferenceObject.model_validate_json(body)
        # if reference object is received, Updater has finished
    except Exception as e:
        logging.error(f"Error converting or updating DB model: {e}")


async def start_consumers():
    """
    Build Connection to RabbitMQ and start consumers.
    """
    connection = await get_rabbitmq_connection()
    channel = await connection.channel()

    consumers = [
        (Queues.CRAWLER_OUTPUT.value, handle_crawler_output),
        (Queues.EXTRACTOR_OUTPUT.value, handle_extractor_output),
        (Queues.UPDATER_OUTPUT.value, handle_updater_output),
    ]

    for queue_name, handler in consumers:
        queue = await channel.declare_queue(queue_name, durable=True)

        async def consumer_wrapper(msg):
            async with msg.process():
                logging.info(f"Consuming message from {queue_name}")
                await handler(msg.body.decode())

        await queue.consume(consumer_wrapper)
        logging.info(f"Started consumer for {queue_name}")
