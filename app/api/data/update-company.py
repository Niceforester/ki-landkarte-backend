

from pydantic import BaseModel
from typing import List
from datetime import date
from fastapi import FastAPI, HTTPException


app = FastAPI()


class SuccessResponse(BaseModel):
    success: bool
    message: str


class ErrorResponse(BaseModel):
    message: str
    error: str


class Page(BaseModel):
    url: str
    date: date
    content: str


class ExtractorResult(BaseModel):
    companyID: str
    tax_no: [str]
    pages: List[Page]


@app.post(
    "/data/update",
    response_model=SuccessResponse,
    status_code=200,
    responses={
        400: {"model": ErrorResponse, "description": "Bad Request – ungültige Anfrage"},
        422: {"model": ErrorResponse, "description": "Unprocessable Content – JSON-Struktur fehlerhaft"},
    }
)
def update_company(data: ExtractorResult):
    """
    Dummy für die eigentliche Methode

    """
    if not data.pages:
        raise HTTPException(
            status_code=422,
            detail="Das Feld 'pages' darf nicht leer sein."
        )

    return {
        "message": "400",
        "data_previw": data.dict()
    }
