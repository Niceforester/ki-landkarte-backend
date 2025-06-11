from pydantic import BaseModel
from typing import List
from datetime import date
from fastapi import HTTPException
from starlette.responses import JSONResponse


class Page(BaseModel):
    url: str
    date: str
    content: str


class ExtractorResult(BaseModel):
    cid: str
    tax_no: str
    pages: List[Page]


def update_company(data: ExtractorResult):
    """
    Dummy für die eigentliche Methode

    """
    testing(data)

    return JSONResponse(status_code=200, content={"message": "OK", "data": data.dict()})


def testing(data: ExtractorResult):
    if not data.pages or not data.tax_no or not data.cid:
        raise HTTPException(
            status_code=422,
        )

    for page in data.pages:
        if not page.url or "." not in page.url:
            raise HTTPException(status_code=400)
