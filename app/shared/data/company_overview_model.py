from pydantic import BaseModel
from typing import List


class Location(BaseModel):
    street: str
    no: str
    zip: str
    city: str


class CompanyOverviewModel(BaseModel):
    _id: str
    logo: str
    name: str
    description: str
    location: Location
    tags: List[str]
