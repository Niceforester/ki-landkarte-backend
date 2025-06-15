from fastapi import APIRouter

from app.api.data.extract import CrawlResult, extract_data

router = APIRouter()


@router.get("/")
async def root():
    return {"message": "Hello Data"}


@router.post("/extract")
async def extract(crawl_result: CrawlResult):
    return extract_data(crawl_result)
