from pydantic import BaseModel


class BlacklistDBModel(BaseModel):
    url: str
