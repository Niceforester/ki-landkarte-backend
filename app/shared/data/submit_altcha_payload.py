from typing import Literal, cast

import altcha
from pydantic import BaseModel


class SubmitAltchaPayload(BaseModel):
    algorithm: str
    challenge: str
    number: int
    salt: str
    signature: str

    def to_payload(self) -> altcha.Payload:
        """
        Convert this class to altcha.Payload class
        """
        algorithm = cast(Literal["SHA-1", "SHA-256", "SHA-512"], self.algorithm)
        return altcha.Payload(
            algorithm=algorithm,
            challenge=self.challenge,
            number=self.number,
            salt=self.salt,
            signature=self.signature,
        )
