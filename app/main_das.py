import asyncio
import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator, cast

from aio_pika.abc import AbstractRobustChannel
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse

import app.services.rabbitmq as rmq
from app.api.data.routes import router
from app.services.backend_logger import setup_logger

background_tasks = set()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    """FastAPI lifespan function for Data API Service (DAS).

    Initializes RabbitMQ connection, channel, and consumers on application startup.
    Initializes MongoDB connection.
    On application shutdown, closes RabbitMQ and MongoDB connections.

    Args:
        _: The FastAPI App instance

    Yields:
        None
    """
    connection = await rmq.get_rabbitmq_connection()
    channel = cast(AbstractRobustChannel, await connection.channel())

    queue_names = rmq.get_consumer_queues()

    for queue in queue_names:
        await channel.declare_queue(queue, durable=True)
        task = asyncio.create_task(rmq.consume_queue(channel, queue))
        background_tasks.add(task)
        task.add_done_callback(background_tasks.discard)

    setup_logger()

    yield

    await connection.close()


app = FastAPI(lifespan=lifespan, title="Data API Service (DAS)")


# to make the API available for the Frontend with a different origin
# an origin includes a protocol, domain and port
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount only data router
app.include_router(router, prefix="/data")


# Log validation exceptions
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Handle and log FastAPI request validation errors.

    Logs details about the request and the validation issues,
    then returns a JSON response with HTTP status code 422 and the validation error details.

    Args:
        request (Request): The incoming HTTP request that failed validation.
        exc (RequestValidationError): The validation error raised by FastAPI.

    Returns:
        JSONResponse: A JSON response containing the validation error details with HTTP status code 422.
    """
    logging.error(
        "422 on %s %s: %s",
        request.method,
        request.url.path,
        exc.errors(),
    )
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()},
    )
