from fastapi import APIRouter, Query, HTTPException
from typing import List

from starlette import status
from starlette.responses import Response

from app.shared.data.company_overview_db_model import CompaniesOverviewUASModel
import app.api.data.company.search as data_search


router = APIRouter()


@router.get("/")
async def root():
    return {"message": "Hello User"}


@router.get("/company/search")
async def search_companies(
    tags: List[str] = Query(default=[]),
):
    """
    Providing GET-Endpoint for List of Companies for FE
    List of companies: HTTP_200_OK
    empty List: HTTP_204_NO_CONTENT
    Exception: HTTP_400_BAD_REQUEST
    tags can be added to url but don't do anything right now
    :param tags: tags for filtering list -> don't do anything right now
    :return: CompaniesOverview or HTTP_400_BAD_REQUEST
    """
    try:
        overviews: CompaniesOverviewUASModel = data_search.search_companies(tags=tags)
        if not overviews.companies:
            return Response(status_code=status.HTTP_204_NO_CONTENT)
        return overviews
    except Exception:
        raise HTTPException(status_code=400, detail="Error while loading companies")
