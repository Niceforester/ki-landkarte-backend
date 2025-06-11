from pydantic import BaseModel
from typing import List
from datetime import date
from fastapi import HTTPException
from starlette.responses import JSONResponse



class Page(BaseModel):
    """
      Represents a snapshot of a website at a specific time.

    Attributes:
        url (str): The URL of the website.
        date (str): The timestamp when the page was fetched, in ISO 8601 format (YYYY-MM-DDThh:mm:ss).
        content (str): The HTML content of the fetched page.
     """
    url: str
    date: str
    content: str


class ExtractorResult(BaseModel):
    """
       Represents a company with tax information and associated web pages.

      Attributes:
        cid (str): Company ID of the company.
        tax_no (str): Tax number of the company.
        pages (list[Page]): A list of Page objects associated with the company.
            Refer to the Page class for details.
    """
    cid: str
    tax_no: str
    pages: List[Page]


def update_company(data: ExtractorResult):
    """
    Here belongs Code for the real function.
    :param: data
    """
    testing(data)

    return JSONResponse(status_code=200, content={"message": "OK", "data": data.dict()}) # Replying with the Status Code 200 if the Function is done


def testing(data: ExtractorResult):
    """
    Testing the Data of the Extractor Result for Errors.
    :param data:
    :return:
    """
    if not data.pages or not data.tax_no or not data.cid:       #Testing if anything is emtpy
        raise HTTPException(
            status_code=422,
        )

    for page in data.pages:                                     #Checking if the Url is correct
        if not page.url or "." not in page.url:
            raise HTTPException(status_code=400)
