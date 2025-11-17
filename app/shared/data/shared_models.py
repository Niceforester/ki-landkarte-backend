from typing import List

from pydantic import BaseModel


class CoordinatesModel(BaseModel):
    lat: float
    lon: float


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
