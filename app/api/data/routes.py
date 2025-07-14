from typing import List

from app.api.data.company.search import (
    CompaniesOverviewUASModel,
    search_companies,
    id_by_tax_no,
)
from fastapi import APIRouter, Query, status, Response, HTTPException
from app.api.data.extract import CrawlResult, extract_data
from app.api.data.update import validation, ExtractorResult
from app.shared.data.urls import Urls
from .crawl import validate_urls
from ...services.rabbitmq import publish_message, Queues
from ...shared.data.company_db_model import CompanyDBModel
from ...shared.data.company_overview_db_model import CompanyOverviewDBModel
from ...shared.data.tax_no_model import TaxNoModel
from app.api.data.company.details import get_company_details_by_cid
from app.shared.data.company_details_model import CompanyDetails
from ...services.mongo import DatabaseManager

router = APIRouter()
db_manager = DatabaseManager()


@router.get("/")
async def root():
    return {"message": "Hello Data"}


@router.post("/update")
async def update(extractor_result: ExtractorResult):
    return await validation(extractor_result)


@router.post("/crawl")
async def crawl_urls(urls: Urls):
    """
    Providing an API for submitting URLs to the crawler
    List of valid urls: HTTP_200_OK
    else: HTTP_422_UNPROCESSABLE_ENTITY
    :param urls: Urls
    """
    validate_urls(urls)
    await publish_message(Queues.CRAWLER_INPUT.value, urls.model_dump_json())
    return {""}


@router.post("/extract")
async def extract(crawl_result: CrawlResult):
    return await extract_data(crawl_result)


@router.get("/company/search", response_model=CompaniesOverviewUASModel)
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
    return get_company_details_by_cid(cid)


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


@router.get(
    "/read/all_company_overview_db_model", response_model=List[CompanyOverviewDBModel]
)
async def read_all_company_overview_db_model_endpoint():
    """
    endpoint for testing read_all_company_overview_db_model()
    :return: List[CompanyOverviewDBModel]
    """
    try:
        result = db_manager.read_all_company_overview_db_model()

        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="not found"
            )

        return result

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="not found")


@router.get("/read/company_db_model_from_cid/{cid}", response_model=CompanyDBModel)
async def read_company_db_model_from_cid_endpoint(cid: str):
    """
    endpoint for testing read_company_db_model_from_cid(cid)
    :param cid: str
    :return: CompanyDBModel
    """
    try:
        result = db_manager.read_company_db_model_from_cid(cid)

        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="not found"
            )

        return result

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="not found")


@router.get(
    "/read/extractor_db_result_from_tax_no/{tax_no}", response_model=ExtractorResult
)
async def read_extractor_db_result_from_tax_no_endpoint(tax_no: str):
    """
    endpoint for testing read_extractor_db_result_from_tax_no(tax_no)
    :param tax_no: str
    :return: ExtractorResult
    """
    try:
        result = db_manager.read_extractor_db_result_from_tax_no(tax_no)

        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="not found"
            )

        return result

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="not found")


@router.get("/read/extractor_db_result_from_cid/{cid}", response_model=ExtractorResult)
async def read_extractor_db_result_from_cid_endpoint(cid: str):
    """
    endpoint for testing read_extractor_db_result_from_cid(cid)
    :param cid: str
    :return: ExtractorResult
    """
    try:
        result = db_manager.read_extractor_db_result_from_cid(cid)

        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="not found"
            )

        return result

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="not found")


@router.post(
    "/insert/extractor_db_result",
    status_code=status.HTTP_200_OK,
)
async def insert_extractor_db_result_endpoint(extractor_result: ExtractorResult):
    """
    endpoint for testing insert_extractor_db_result(extractor_result)
    :param extractor_result: ExtractorResult
    :return: status.HTTP_200_OK
    """
    db_manager.insert_extractor_db_result(extractor_result)
    return Response(status_code=status.HTTP_200_OK)


@router.post(
    "/insert/company_db_model",
    status_code=status.HTTP_200_OK,
)
async def insert_company_db_model_endpoint(company_db_model: CompanyDBModel):
    """
    endpoint for testing insert_company_db_model(company_model)
    :param company_db_model: CompanyDBModel
    :return: status.HTTP_200_OK
    """
    db_manager.insert_company_db_model(company_db_model)
    return Response(status_code=status.HTTP_200_OK)


@router.post("/insert/company_overview_db_model", status_code=status.HTTP_200_OK)
async def insert_company_overview_db_model_endpoint(
    company_overview_db_model: CompanyOverviewDBModel,
):
    """
    endpoint for testing insert_company_overview_db_model(company_overview_model)
    :param company_overview_db_model: CompanyOverviewDBModel
    :return: status.HTTP_200_OK
    """
    db_manager.insert_company_overview_db_model(company_overview_db_model)
    return Response(status_code=status.HTTP_200_OK)


@router.put("/update/extractor_db_result", status_code=status.HTTP_200_OK)
async def update_extractor_db_result_endpoint(extractor_result: ExtractorResult):
    """
    endpoint for testing update_extractor_db_result(extractor_result)
    :param extractor_result: ExtractorResult
    :return: status.HTTP_200_OK
    """
    db_manager.update_extractor_db_result(extractor_result)
    return Response(status_code=status.HTTP_200_OK)


@router.put("/update/company_db_model", status_code=status.HTTP_200_OK)
async def update_company_db_model_endpoint(company_model: CompanyDBModel):
    """
    endpoint for testing update_company_db_model(company_model)
    :param company_model: CompanyDBModel
    :return: status.HTTP_200_OK
    """
    db_manager.update_company_db_model(company_model)
    return Response(status_code=status.HTTP_200_OK)


@router.put("/update/company_overview_db_model", status_code=status.HTTP_200_OK)
async def update_company_overview_db_model_endpoint(
    company_overview_db_model: CompanyOverviewDBModel,
):
    """
    endpoint for testing update_company_overview_db_model(company_overview_model)
    :param company_overview_db_model: CompanyOverviewDBModel
    :return: status.HTTP_200_OK
    """
    db_manager.update_company_overview_db_model(company_overview_db_model)
    return Response(status_code=status.HTTP_200_OK)


@router.delete("/delete/extractor_db_result/{cid}", status_code=status.HTTP_200_OK)
async def delete_extractor_db_result_endpoint(cid: str):
    """
    endpoint for testing delete_extractor_db_result(cid)
    :param cid: str
    :return: status.HTTP_200_OK
    """
    db_manager.delete_extractor_db_result(cid)
    return Response(status_code=status.HTTP_200_OK)


@router.delete("/delete/company_db_model/{cid}", status_code=status.HTTP_200_OK)
async def delete_company_db_model_endpoint(cid: str):
    """
    endpoint for testing delete_company_db_model(cid)
    :param cid: str
    :return: status.HTTP_200_OK
    """
    db_manager.delete_company_db_model(cid)
    return Response(status_code=status.HTTP_200_OK)


@router.delete(
    "/delete/company_overview_db_model/{cid}", status_code=status.HTTP_200_OK
)
async def delete_company_overview_db_model_endpoint(cid: str):
    """
    endpoint for testing delete_company_overview_db_model(cid)
    :param cid: str
    :return: status.HTTP_200_OK
    """
    db_manager.delete_company_overview_db_model(cid)
    return Response(status_code=status.HTTP_200_OK)


@router.delete("/delete/all_models/{cid}", status_code=status.HTTP_200_OK)
async def delete_all_models_endpoint(cid: str):
    """
    endpoint for testing delete_all_models_endpoint(cid)
    :param cid: str
    :return: status.HTTP_200_OK
    """
    db_manager.delete_all_models(cid)
    return Response(status_code=status.HTTP_200_OK)
