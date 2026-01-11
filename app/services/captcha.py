import datetime
import json
import logging

from altcha import (  # type: ignore
    ChallengeOptions,
    create_challenge,
    verify_solution,
)


def generate_altcha_challenge() -> str:
    """
    Generate a challenge for the ALTCHA captcha system.
    Returns a JSON string with the challenge data.
    """

    # options for new challenge
    options = ChallengeOptions(
        expires=datetime.datetime.now() + datetime.timedelta(hours=1),
        max_number=100000,
    )

    # create challenge with set options
    challenge = create_challenge(options)
    return json.dumps(challenge.to_dict())


def verify_altcha_response(payload: dict) -> bool:
    """
    Verifies the ALTCHA captcha response from the client.

    Args:
        payload (dict): The captcha response payload from the client. Must be a dict with primitive values.

    Returns:
        bool: True if the solution is valid, False otherwise.
    """

    # Verify the solution with altcha
    ok, err = verify_solution(payload, hmac_key="", check_expires=True)  # type: ignore

    if err:
        # There was an error during verification
        logging.error(f"ALTCHA captcha verification error: {err}")
        return False
    if ok:
        # The solution is valid
        logging.info("ALTCHA captcha verification successful")
        return True
    # The solution is invalid
    logging.error("ALTCHA captcha: invalid solution")
    return False
