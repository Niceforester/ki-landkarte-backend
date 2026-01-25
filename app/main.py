import asyncio
import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Awaitable, Callable, cast

from aio_pika.abc import AbstractRobustChannel
from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from starlette.responses import JSONResponse

import app.services.mongo as db
import app.services.rabbitmq as rmq
from app.api.data.routes import router as data_router
from app.api.user.routes import router as user_router
from app.rate_limiter import limiter
from app.services.backend_logger import setup_logger

background_tasks = set()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    """
    FastAPI lifespan function that sets up and tears down RabbitMQ connections.
    Code before the yield will be executed on startup while code after the yield is executed right before shutdown.

    Initializes the RabbitMQ connection and channel on application startup,
    and begins consuming messages from all configured queues using background tasks.

    Initializes the MongoDB connection.

    On application shutdown, the RabbitMQ and MongoDB connection will be closed.

    :param _: The FastAPI App instance
    """
    connection = await rmq.get_rabbitmq_connection()
    channel = cast(AbstractRobustChannel, await connection.channel())
    # cast to AbstractRobustChannel to avoid mypy error:
    # "consume_queue" has incompatible type "AbstractChannel"; expected "AbstractRobustChannel"

    queue_names = rmq.get_consumer_queues()

    for queue in queue_names:
        await channel.declare_queue(queue, durable=True)
        task = asyncio.create_task(rmq.consume_queue(channel, queue))
        background_tasks.add(task)
        task.add_done_callback(background_tasks.discard)

    dbm = db.DatabaseManager()
    setup_logger()

    yield

    del dbm
    await connection.close()


app = FastAPI(lifespan=lifespan)

app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    cast(
        Callable[[Request, Exception], Response | Awaitable[Response]],
        _rate_limit_exceeded_handler,
    ),
)

# to make the API available for the Frontend with a different origin
# an origin includes a protocol, domain and port
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(user_router, prefix="/user")
app.include_router(data_router, prefix="/data")


# to log validation exceptions on endpoints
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


@app.get("/")
async def root() -> dict[str, str]:
    """This is a testing endpoint with no purpose.

    Returns:
        A Hello World message

    """
    return {"message": "Hello World"}
