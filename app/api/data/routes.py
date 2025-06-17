from fastapi import APIRouter
from .crawl import validate_urls
from app.shared.data.urls import Urls

from app.api.data.update import validation, ExtractorResult
from app.api.data.extract import CrawlResult, extract_data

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
