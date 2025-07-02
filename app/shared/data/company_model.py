from pydantic import BaseModel, EmailStr
from typing import List
from datetime import datetime


class ReferenceModel(BaseModel):
    url: str
    company_name: str


class UseCaseModel(BaseModel):
    title: str
    description: str
    references: List[ReferenceModel]


class UrlsModel(BaseModel):
    main: str
    career: str
    news: str


class ContactModel(BaseModel):
    contact_partner: str
    street: str
    no: str
    zip: str
    phone: str
    email: EmailStr


class CompanyModel(BaseModel):
    cid: str
    tax_no: str
    urls: UrlsModel
    logo: str
    name: str
    tags: List[str]
    description_long: str
    description_short: str
    use_cases: List[UseCaseModel]
    references: List[ReferenceModel]
    contact: ContactModel
    last_update: datetime
    key_facts: List[str]
