from typing import List

from pydantic import BaseModel


class MinLocation(BaseModel):
    """
    represents the location of a company

    Attributes:
         street (str): street name
         no (str): house number
         zip (str): postal code
         city (str): city name
    """

    street: str
    no: str
    zip: str
    city: str


class CompanyOverviewDBModel(BaseModel):
    cid: str
    logo: str
    name: str
    description: str
    location: MinLocation
    tags: List[str]


class CompanyOverview(BaseModel):
    """
    represents an overview of a company

    Attributes:
        cid: company ID
        logo: logo of the company
        name: name of the company
        description: description of the company
        location: location of company (from CompanyLocation)
        tags: list of tags
    """

    cid: str
    logo: str
    name: str
    description: str
    location: MinLocation
    tags: List[str]


class CompaniesOverview(BaseModel):
    """
    represents an overview of companies

    Attributes:
        companies (List[CompanyOverview]): list of companies
    """

    companies: List[CompanyOverview]
