from fastapi import status
from fastapi.testclient import TestClient

from app.main_uas import app

client = TestClient(app)


def test_altcha_captcha_wrong_solution() -> None:
    """Request an ALTCHA challenge and submit an intentionally wrong solution. Assert rejection."""
    # 1. request challenge
    resp = client.get("/user/captcha/challenge")
    assert resp.status_code == status.HTTP_200_OK, (
        f"Challenge request failed: {resp.text}"
    )
    challenge = resp.json()

    # 2. submit an intentionally wrong solution (e.g., -1)
    payload = {
        "algorithm": challenge["algorithm"],
        "challenge": challenge["challenge"],
        "number": -1,  # definitely wrong
        "salt": challenge["salt"],
        "signature": challenge["signature"],
    }

    # 3. submit solution
    resp = client.post("/user/captcha/submit", json=payload)

    # Assert that the wrong solution was rejected
    assert resp.status_code == status.HTTP_400_BAD_REQUEST, (
        f"Wrong captcha solution was unexpectedly accepted: {resp.text}"
    )
