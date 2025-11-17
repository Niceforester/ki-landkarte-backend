from datetime import datetime
from typing import List

from pydantic import BaseModel

from app.shared.data.shared_models import (
    CoordinatesModel,
    ReferenceModel,
    UrlsModel,
    UseCaseModel,
)


class ContactDBModel(BaseModel):
    contact_partner: str
    street: str
    no: str
    zip: str
    city: str
    phone: str
    email: str
    coordinates: CoordinatesModel


class CompanyDBModel(BaseModel):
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
    contact: ContactDBModel
    last_update: datetime
    key_facts: List[str]
