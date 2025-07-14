import os
from enum import Enum
from typing import List

import aio_pika
from aio_pika import connect_robust
from aio_pika.abc import AbstractRobustConnection, AbstractRobustChannel
from pydantic import ValidationError

from app.services.geocoder import Geocoder
from app.shared.data.company_model import CompanyModel
from app.shared.data.shared_models import CoordinatesModel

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

                if queue.name == Queues.UPDATER_OUTPUT.value:
                    try:
                        cm: CompanyModel = CompanyModel.model_validate_json(
                            message.body.decode()
                        )
                    except ValidationError as exc:
                        print("ValidationError: " + str(exc))
                    coords: CoordinatesModel = Geocoder().lookup(
                        street=cm.contact.street,
                        city=cm.contact.city,
                        zip=cm.contact.zip,
                        no=cm.contact.no,
                    )
                    print(f"Coordinates: {coords}")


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
