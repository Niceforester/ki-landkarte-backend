from datetime import datetime
from typing import List

from pydantic import BaseModel

from app.shared.data.company_db_model import CompanyDBModel, ContactDBModel
from app.shared.data.shared_models import ReferenceModel, UrlsModel, UseCaseModel


class CompanyDetails(BaseModel):
    cid: str
    name: str
    logo: str
    urls: UrlsModel
    tags: List[str]
    description: str
    use_cases: List[UseCaseModel]
    references: List[ReferenceModel]
    contact: ContactDBModel
    last_update: datetime
    key_facts: List[str]

    @classmethod
    def from_db_model(self, db_model: CompanyDBModel) -> "CompanyDetails":
        """
        Convert a CompanyDBModel to a CompanyDetails model.
        :param db_model: The CompanyDBModel instance
        :return: An instance of CompanyDetails
        """

        return CompanyDetails(
            cid=db_model.cid,
            name=db_model.name,
            logo=db_model.logo,
            urls=db_model.urls,
            tags=db_model.tags,
            description=db_model.description_long,
            use_cases=db_model.use_cases,
            references=db_model.references,
            contact=db_model.contact,
            last_update=db_model.last_update,
            key_facts=db_model.key_facts,
        )
