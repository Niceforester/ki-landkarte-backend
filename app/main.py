import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError

from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse

from app.api.data.routes import router as data_router
from app.api.user.routes import router as user_router
import app.services.rabbitmq as rmq
import app.services.mongo as db
import logging
from app.services.backend_logger import setup_logger


@asynccontextmanager
async def lifespan(_):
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
    channel = await connection.channel()

    queue_names = rmq.get_consumer_queues()

    for queue in queue_names:
        await channel.declare_queue(queue, durable=True)
        asyncio.create_task(rmq.consume_queue(channel, queue))

    dbm = db.DatabaseManager()
    setup_logger()

    yield

    del dbm
    await connection.close()


app = FastAPI(lifespan=lifespan)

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
async def validation_exception_handler(request: Request, exc: RequestValidationError):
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
async def root():
    return {"message": "Hello World"}
