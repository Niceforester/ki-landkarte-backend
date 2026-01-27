import datetime

from altcha import (  # type: ignore
    Challenge,
    ChallengeOptions,
    create_challenge,
)


def generate_altcha_challenge() -> Challenge:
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
    return challenge
