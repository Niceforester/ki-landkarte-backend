from pydantic import BaseModel
from typing import List
from datetime import datetime
from app.shared.data.shared_models import (
    ReferenceModel,
    UseCaseModel,
    UrlsModel,
    CoordinatesModel,
)


class ContactModel(BaseModel):
    contact_partner: str
    street: str
    no: str
    zip: str
    city: str
    phone: str
    email: str
    coordinates: CoordinatesModel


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
