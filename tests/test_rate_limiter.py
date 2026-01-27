from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock, patch

from fastapi import status
from fastapi.testclient import TestClient

from app.main import app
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
    """Should return 429 when /user/captcha/challenge is called 3x quickly (2/second)."""
    _reset_rate_limiter()
    mock_generate.return_value = '{"challenge":"ok"}'

    r1 = client.get("/user/captcha/challenge")
    assert r1.status_code == status.HTTP_200_OK

    r2 = client.get("/user/captcha/challenge")
    assert r2.status_code == status.HTTP_200_OK  # still allowed (2/second)

    r3 = client.get("/user/captcha/challenge")
    assert r3.status_code == status.HTTP_429_TOO_MANY_REQUESTS


def test_rate_limit_captcha_submit_third_call_is_429() -> None:
    """Should return 429 when /user/captcha/submit is called 3x quickly (2/second)."""
    _reset_rate_limiter()

    test_payload = SubmitAltchaPayload(
        algorithm="SHA-256",
        challenge="97fda2afe0b06fd158053c53505f6612a972d525b4104d87d21f6ab245635bc8",
        number=123,
        salt="c4cb7c0c86e1aeaadfa04bb0?expires=1768505049",
        signature="4ff8c69b95af5910b7eec84a83efee16ab74aae6d8388d8f387319874a3b8e2f",
    )

    r1 = client.post("/user/captcha/submit", json=test_payload.model_dump())
    assert r1.status_code == status.HTTP_400_BAD_REQUEST  # solution invalid

    r2 = client.post("/user/captcha/submit", json=test_payload.model_dump())
    assert r2.status_code == status.HTTP_400_BAD_REQUEST  # still allowed (2/second)

    r3 = client.post("/user/captcha/submit", json=test_payload.model_dump())
    assert r3.status_code == status.HTTP_429_TOO_MANY_REQUESTS


@patch("app.api.user.routes.process_company_register", new_callable=AsyncMock)
def test_rate_limit_company_register_second_call_is_429(
    mock_process: AsyncMock,
) -> None:
    """Should return 429 when /user/company/register is called twice quickly (10s window)."""
    _reset_rate_limiter()
    mock_process.return_value = None

    r1 = client.post("/user/company/register", json={"urls": ["https://example.com"]})
    assert r1.status_code == status.HTTP_200_OK

    r2 = client.post("/user/company/register", json={"urls": ["https://example.com"]})
    assert r2.status_code == status.HTTP_429_TOO_MANY_REQUESTS
