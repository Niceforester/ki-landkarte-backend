from altcha import solve_challenge  # type: ignore
from fastapi import status
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_altcha_captcha() -> None:
    """Request an ALTCHA challenge, solve it, and submit the correct solution. Assert acceptance."""
    # 1. request challenge
    resp = client.get("/user/captcha/challenge")
    assert resp.status_code == status.HTTP_200_OK, (
        f"Challenge request failed: {resp.text}"
    )
    challenge = resp.json()

    # 2. calculate correct solution with altcha library
    number_obj = solve_challenge(
        challenge["challenge"],
        challenge["salt"],
        challenge["algorithm"],
        int(challenge["maxNumber"]),
    )
    # Ensure number is always int, raise if not valid
    if number_obj is not None and hasattr(number_obj, "number"):
        number = number_obj.number
    elif isinstance(number_obj, int):
        number = number_obj
    else:
        raise TypeError(
            "solve_challenge did not return a Solution object or int. Check the return type of the altcha library."
        )

    payload = {
        "algorithm": challenge["algorithm"],
        "challenge": challenge["challenge"],
        "number": number,
        "salt": challenge["salt"],
        "signature": challenge["signature"],
    }

    # 3. submit solution
    resp = client.post("/user/captcha/submit", json=payload)
    # Assert that the solution was accepted
    assert resp.status_code == status.HTTP_200_OK, (
        f"Captcha solution was not accepted: {resp.text}"
    )
