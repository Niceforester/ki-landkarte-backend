from datetime import datetime
from typing import List

from pydantic import BaseModel

from app.shared.data.shared_models import (
    ReferenceModel,
    UrlsModel,
    UseCaseModel,
)


class UpdaterResultContactModel(BaseModel):
    """
    Note that this class does **not** contain coordinates!
    """

    contact_partner: str
    street: str
    no: str
    zip: str
    city: str
    phone: str
    email: str


class UpdaterResult(BaseModel):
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
    contact: UpdaterResultContactModel
    last_update: datetime
    key_facts: List[str]
