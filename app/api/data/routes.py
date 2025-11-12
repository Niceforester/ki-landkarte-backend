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
from app.services.geocoder import Geocoder
from .crawl import validate_urls
from app.services.extractor_result_merger import ExtractorResultMerger
from app.services.rabbitmq import (
    publish_message,
    Queues,
    updater_result_to_company_db_model,
    company_db_model_to_overview_db_model,
)
from app.shared.data.company_db_model import CompanyDBModel
from app.shared.data.company_overview_db_model import CompanyOverviewDBModel
from app.shared.data.reference_object import ReferenceObject
from app.shared.data.shared_models import CoordinatesModel
from app.shared.data.tax_no_model import TaxNoModel
from app.api.data.company.details import get_company_details_by_cid
from app.shared.data.company_details_model import CompanyDetails
from app.services.mongo import DatabaseManager
from app.shared.data.updater_result import UpdaterResult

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


@router.delete("/crawl_result/{reference}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_crawl_result_endpoint(reference: str):
    """endpoint to delete crawl result from database with the given reference
    Args:
        reference: The UUID of the crawl result
    """
    try:
        db_manager.delete_crawl_result_db_model(reference)
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)


@router.get("/crawl_result/{reference}", response_model=CrawlResult)
async def get_crawl_result_endpoint(reference: str):
    """
    endpoint to get crawl result from database with the given reference
    Args:
        reference: The UUID of the crawl result

    Returns:
        A CrawlResult object
    """
    try:
        db_result = db_manager.read_company_crawl_result_db_model_from_reference(
            reference
        )
        if not db_result:
            return Response(status_code=status.HTTP_404_NOT_FOUND)
        return db_result
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)


@router.post("/crawl_result")
async def post_crawl_result_endpoint(request: CrawlResult):
    """endpoint for inserting a new crawl result into the Database
    Args:
        request: CrawlResult object

    Returns:
        A CrawlResult object
    """
    success, reference = db_manager.insert_crawl_result_db_model(request)
    if success and reference is not None:
        return ReferenceObject(id=str(reference))
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)


@router.post("/updater_result")
async def post_updater_result_endpoint(request: UpdaterResult):
    """endpoint for updating a CompanyDBModel & CompanyOverviewDBModel with a UpdaterResult
    Args:
        request: UpdaterResult object

    Returns:
        A CrawlResult object
    """
    try:
        coordinates: CoordinatesModel = Geocoder().lookup(
            street=request.contact.street,
            city=request.contact.city,
            zip=request.contact.zip,
            no=request.contact.no,
        )
    except LookupError:
        return Response(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY)
    company_db_model = updater_result_to_company_db_model(request, coordinates)
    company_overview_db_model = company_db_model_to_overview_db_model(company_db_model)
    if db_manager.update_company_db_model(
        company_db_model
    ) and db_manager.update_company_overview_db_model(company_overview_db_model):
        reference_object_json = ReferenceObject(
            id=str(company_db_model.cid)
        ).model_dump()
        return reference_object_json
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)


@router.get("/extractor_result/{reference}", response_model=ExtractorResult)
async def get_extractor_result_endpoint(reference: str):
    """endpoint to get extractor_result from database with the given reference
    Args:
        reference: The UUID of the crawl result

    Returns:
        A ExtractorResult object
    """
    try:
        db_result = db_manager.read_extractor_db_result_from_cid(reference)
        if not db_result:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
        return db_result

    except HTTPException:
        raise


@router.post("/extractor_result")
async def post_extractor_result_endpoint(request: ExtractorResult):
    """endpoint for updating a ExtractorResult in the Database
    Args:
        request: ExtractorResult object

    Returns:
        the reference of the ExtractorResult object
    """
    try:
        extractor_result = ExtractorResultMerger.process_extractor_result(
            db_manager, request
        )
        if not extractor_result:
            return HTTPException(status_code=status.HTTP_400_BAD_REQUEST)
        reference_object_json = ReferenceObject(
            id=str(extractor_result.cid)
        ).model_dump()
        return reference_object_json
    except HTTPException:
        raise
