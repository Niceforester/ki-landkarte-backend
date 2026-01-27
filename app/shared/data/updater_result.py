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

    def has_required_fields(self) -> bool:
        """
        Check if all required fields are not empty.

        Returns:
            bool: true if all required fields are present, false otherwise
        """
        if not self.cid or not self.tax_no or not self.name:
            return False
        if not self.urls.main:
            return False
        if not self.description_short or not self.description_long:
            return False
        if (
            not self.contact.street
            or not self.contact.no
            or not self.contact.zip
            or not self.contact.city
        ):
            return False
        if not self.last_update:
            return False

        return True
