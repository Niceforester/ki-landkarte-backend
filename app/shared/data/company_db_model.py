from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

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
    cid: str = Field(validation_alias="_id", serialization_alias="_id")
    tax_no: str
    urls: UrlsModel
    logo: str
    name: str
    tags: list[str]
    description_long: str
    description_short: str
    use_cases: list[UseCaseModel]
    references: list[ReferenceModel]
    contact: ContactDBModel
    last_update: datetime
    key_facts: list[str]

    model_config = ConfigDict(
        validate_by_alias=True, validate_by_name=True, serialize_by_alias=True
    )
