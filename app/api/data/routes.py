from fastapi import APIRouter

from app.api.data.update import update_company, ExtractorResult

router = APIRouter()


@router.get("/")
async def root():
    return {"message": "Hello Data"}


@router.post("/update")
async def update(extractor_result: ExtractorResult):
    update_company(extractor_result)
