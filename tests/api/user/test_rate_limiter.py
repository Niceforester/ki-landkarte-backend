from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock, patch

import httpx
from fastapi import status
from fastapi.testclient import TestClient

from app.main_uas import app
from app.shared.data.submit_altcha_payload import SubmitAltchaPayload

client = TestClient(app)


def _reset_rate_limiter() -> None:
    """Reset SlowAPI in-memory counters so tests don't influence each other."""
    limiter: Any = app.state.limiter  # SlowAPI Limiter is stored here
    storage: Any = getattr(limiter, "_storage", None) or getattr(
        limiter, "storage", None
    )
    if storage is not None and hasattr(storage, "reset"):
        storage.reset()


@patch("app.api.user.routes.generate_altcha_challenge")
def test_rate_limit_captcha_challenge_third_call_is_429(
    mock_generate: Any,
) -> None:
    """Should return 429 when /user/captcha/challenge is called 11x quickly (10/second).

    The rate limit was increased to 10 requests/second, so we send 10 allowed
    requests first and expect the 11th to be rejected with 429.
    """
    _reset_rate_limiter()
    mock_generate.return_value = '{"challenge":"ok"}'

    # first 10 calls should be allowed
    for i in range(10):
        r = client.get("/user/captcha/challenge")
        assert r.status_code == status.HTTP_200_OK, f"call {i + 1} should be allowed"

    # 11th call should be rate limited
    r11 = client.get("/user/captcha/challenge")
    assert r11.status_code == status.HTTP_429_TOO_MANY_REQUESTS


def test_rate_limit_captcha_submit_third_call_is_429() -> None:
    """Should return 429 when /user/captcha/submit is called 11x quickly (10/second).

    The rate limit was increased to 10 requests/second, so we send 10 allowed
    requests first and expect the 11th to be rejected with 429.
    """
    _reset_rate_limiter()

    test_payload = SubmitAltchaPayload(
        algorithm="SHA-256",
        challenge="97fda2afe0b06fd158053c53505f6612a972d525b4104d87d21f6ab245635bc8",
        number=123,
        salt="c4cb7c0c86e1aeaadfa04bb0?expires=1768505049",
        signature="4ff8c69b95af5910b7eec84a83efee16ab74aae6d8388d8f387319874a3b8e2f",
    )

    # first 10 calls should be allowed (they will return 400 because the solution
    # is invalid, but not rate-limited)
    for i in range(10):
        r = client.post("/user/captcha/submit", json=test_payload.model_dump())
        assert r.status_code == status.HTTP_400_BAD_REQUEST, (
            f"call {i + 1} should be allowed but invalid"
        )

    # 11th call should be rate limited
    r11 = client.post("/user/captcha/submit", json=test_payload.model_dump())
    assert r11.status_code == status.HTTP_429_TOO_MANY_REQUESTS


def test_rate_limit_company_register_second_call_is_429() -> None:
    """Should return 429 when /user/company/register is called twice quickly (10s window)."""
    _reset_rate_limiter()

    dummy_request = httpx.Request("POST", "http://backend_das/data/crawl")
    mock_http_client = AsyncMock(spec=httpx.AsyncClient)
    mock_response = httpx.Response(
        status_code=200, content=b"{}", request=dummy_request
    )
    mock_http_client.post.return_value = mock_response

    app.state.http_client = mock_http_client

    r1 = client.post("/user/company/register", json={"urls": ["https://example.com"]})
    assert r1.status_code == status.HTTP_200_OK

    r2 = client.post("/user/company/register", json={"urls": ["https://example.com"]})
    assert r2.status_code == status.HTTP_429_TOO_MANY_REQUESTS
