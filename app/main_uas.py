import logging
import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Awaitable, Callable, cast

import httpx
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from starlette.responses import JSONResponse, Response

from app.api.user.routes import limiter, router
from app.services.backend_logger import setup_logger

BASE_URL = os.getenv("BACKEND_DAS_URL", "http://127.0.0.1:8001")


@asynccontextmanager
async def lifespan(fastapi_app: FastAPI) -> AsyncGenerator[None, None]:
    """FastAPI lifespan function for User API Service (UAS).

    Initializes MongoDB connection and logger on startup.
    No RabbitMQ consumers (those run in DAS only).

    Args:
        _: The FastAPI App instance

    Yields:
        None
    """
    setup_logger()

    fastapi_app.state.http_client = httpx.AsyncClient(base_url=BASE_URL)

    yield

    await fastapi_app.state.http_client.aclose()


app = FastAPI(lifespan=lifespan, title="User API Service (UAS)")
app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    cast(
        Callable[[Request, Exception], Response | Awaitable[Response]],
        _rate_limit_exceeded_handler,
    ),
)

# CORS middleware for public-facing API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount only user router
app.include_router(router, prefix="/user")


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
