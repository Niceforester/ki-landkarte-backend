from pydantic import BaseModel


class CompanyReference(BaseModel):
    cid: str
