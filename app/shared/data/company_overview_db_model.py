from typing import List

from pydantic import BaseModel

from app.shared.data.shared_models import CoordinatesModel


class Location(BaseModel):
    """
    represents the location of a company

    Attributes:
         street (str): street name
         no (str): house number
         zip (str): postal code
         city (str): city name
         coordinates (List[CoordinatesModel]: coordinates
    """

    street: str
    no: str
    zip: str
    city: str
    coordinates: CoordinatesModel


class CompanyOverviewDBModel(BaseModel):
    cid: str
    logo: str
    name: str
    description: str
    location: Location
    tags: List[str]


class CompaniesOverviewUASModel(BaseModel):
    companies: List[CompanyOverviewDBModel]
