from pydantic import BaseModel
from typing import List
from datetime import datetime


class CompanyUrls(BaseModel):
    main: str
    career: str
    news: str


class CompanyReference(BaseModel):
    url: str
    company_name: str


class CompanyUseCase(BaseModel):
    title: str
    description: str
    references: List[CompanyReference]


class CompanyContact(BaseModel):
    contact_partner: str
    street: str
    no: str
    zip: str
    city: str
    phone: str
    email: str


class CompanyDBModel(BaseModel):
    _id: str
    tax_no: str
    urls: CompanyUrls
    logo: str
    name: str
    tags: List[str]
    description_long: str
    description_short: str
    use_cases: List[CompanyUseCase]
    references: List[CompanyReference]
    contact: CompanyContact
    last_update: datetime
    key_facts: List[str]

    class Config:
        # can accept _id as well as id
        populate_by_name = True
        # JSON doesnt know datetime --> convert it to ISO format
        json_encoders = {datetime: lambda v: v.isoformat()}
