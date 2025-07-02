from fastapi import APIRouter, HTTPException, status
from .crawl import validate_urls
from app.shared.data.urls import Urls

from app.api.data.update import validation, ExtractorResult
from app.api.data.extract import CrawlResult, extract_data
from app.services.mongo import mongo_service
from app.shared.data.company_model import CompanyModel

router = APIRouter()


@router.get("/")
async def root():
    return {"message": "Hello Data"}


@router.get("/company/details/{company_id}", response_model=CompanyModel)
async def get_company_details(company_id: str):
    """
    Get company details by company ID

    Args:
        company_id: The unique identifier of the company

    Returns:
        CompanyModel: Complete company information

    Raises:
        HTTPException: 404 if company not found
    """
    company = mongo_service.read_company_db_model_from_cid(company_id)

    if company is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Company with ID '{company_id}' not found",
        )

    return company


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
