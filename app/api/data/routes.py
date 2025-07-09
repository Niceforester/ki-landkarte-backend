from typing import List

from fastapi import APIRouter, Query, HTTPException
from app.api.data.company.search import (
    CompaniesOverview,
    search_companies,
    id_by_tax_no,
)
from app.api.data.extract import CrawlResult, extract_data
from app.api.data.update import validation, ExtractorResult
from app.shared.data.urls import Urls
from .crawl import validate_urls
from ...shared.data.tax_no_model import TaxNoModel
from app.services.mongo import DatabaseManager
from app.shared.data.company_details_model import CompanyDetails

router = APIRouter()


@router.get("/")
async def root():
    return {"message": "Hello Data"}


@router.post("/update")
async def update(extractor_result: ExtractorResult):
    return validation(extractor_result)


@router.post("/crawl")
async def crawl_urls(urls: Urls):
    """
    Providing an API for submitting URLs to the crawler
    List of valid urls: HTTP_200_OK
    else: HTTP_422_UNPROCESSABLE_ENTITY
    :param urls: Urls
    """
    validate_urls(urls)
    return {}


@router.post("/extract")
async def extract(crawl_result: CrawlResult):
    return extract_data(crawl_result)


@router.get("/company/search", response_model=CompaniesOverview)
async def searchcompanies(tags: List[str] = Query(default=[])):
    """
    search for companies with tags

    :param tags: filter arguments
    :return: list of filtered companies
    """
    return search_companies(tags)


@router.get("/company/details", response_model=CompanyDetails)
async def get_company_details(cid: str = Query(..., description="Company ID")):
    """
    Get detailed information about a specific company (CompanyDetails)

    :param cid: Company ID
    :return: CompanyDetails
    """
    try:
        db_manager = DatabaseManager()
        company_details = db_manager.read_company_details_db_model_from_cid(cid)
        return company_details
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.post("/company/search/id_by_tax_no")
async def company_id_by_tax_no(request: TaxNoModel):
    """
    search for a cid by tax number

    :param request (TaxNoModel): Request body containing the tax number.
    :raises: HTTPException status_code 422 if no company found with given tax_no
    :return: cid
    """

    cid = id_by_tax_no(request.tax_no)
    if cid is None:
        raise HTTPException(
            status_code=204, detail="No company found for the given tax number"
        )
    return {"cid": cid}
