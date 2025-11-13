import logging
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
    logging.info("GET data/ called")
    return {"message": "Hello Data"}


@router.post("/update")
async def update(extractor_result: ExtractorResult):
    logging.info(
        "POST data/update called with cid: %s",
        extractor_result.cid,
    )
    return await validation(extractor_result)


@router.post("/crawl")
async def crawl_urls(urls: Urls):
    """
    Providing an API for submitting URLs to the crawler
    List of valid urls: HTTP_200_OK
    else: HTTP_422_UNPROCESSABLE_ENTITY
    :param urls: Urls
    """
    logging.info("POST data/crawl called")
    validate_urls(urls)
    await publish_message(Queues.CRAWLER_INPUT.value, urls.model_dump_json())
    logging.info("Successfully sent crawl URLs to queue")
    return {""}


@router.post("/extract")
async def extract(crawl_result: CrawlResult):
    logging.info(
        "POST data/extract called with tld: %s",
        crawl_result.tld,
    )
    return await extract_data(crawl_result)


@router.get("/company/search", response_model=CompaniesOverviewUASModel)
async def searchcompanies(tags: List[str] = Query(default=[])):
    """
    search for companies with tags

    :param tags: filter arguments
    :return: list of filtered companies
    """
    logging.info("GET data/company/search called with tags: %s", tags)
    return search_companies(tags)


@router.get("/company/details", response_model=CompanyDetails)
async def get_company_details(cid: str = Query(..., description="Company ID")):
    """
    Get detailed information about a specific company (CompanyDetails)

    :param cid: Company ID
    :return: CompanyDetails
    """
    logging.info("GET data/company/details called with cid=%s", cid)
    return get_company_details_by_cid(cid)


@router.post("/company/search/id_by_tax_no")
async def company_id_by_tax_no(request: TaxNoModel):
    """
    search for a cid by tax number

    :param request (TaxNoModel): Request body containing the tax number.
    :raises: HTTPException status_code 422 if no company found with given tax_no
    :return: cid
    """
    logging.info(
        "POST data/company/search/id_by_tax_no called with taxno: %s", request.tax_no
    )
    cid = id_by_tax_no(request.tax_no)
    if cid is None:
        logging.warning("No company found for tax_no=%s", request.tax_no)
        raise HTTPException(
            status_code=204, detail="No company found for the given tax number"
        )
    logging.info("Found company cid=%s for tax_no=%s", cid, request.tax_no)
    return {"cid": cid}


@router.get(
    "/read/all_company_overview_db_model", response_model=List[CompanyOverviewDBModel]
)
async def read_all_company_overview_db_model_endpoint():
    """
    endpoint for testing read_all_company_overview_db_model()
    :return: List[CompanyOverviewDBModel]
    """
    logging.info("GET data/read/all_company_overview_db_model called")
    try:
        result = db_manager.read_all_company_overview_db_model()

        if not result:
            logging.warning("No company overview models found")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="not found"
            )

        logging.info("Fetched %d company overview models", len(result))
        return result

    except HTTPException:
        raise
    except Exception as e:
        logging.error("Error reading company overview models: %s", e)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="not found")


@router.get("/read/company_db_model_from_cid/{cid}", response_model=CompanyDBModel)
async def read_company_db_model_from_cid_endpoint(cid: str):
    """
    endpoint for testing read_company_db_model_from_cid(cid)
    :param cid: str
    :return: CompanyDBModel
    """
    logging.info("GET data/read/company_db_model_from_cid called with cid=%s", cid)
    try:
        result = db_manager.read_company_db_model_from_cid(cid)

        if not result:
            logging.warning("CompanyDBModel not found for cid=%s", cid)
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="not found"
            )

        logging.info("Successfully fetched CompanyDBModel for cid=%s", cid)
        return result

    except HTTPException:
        raise
    except Exception as e:
        logging.error("Error reading CompanyDBModel for cid=%s: %s", cid, e)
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
    logging.info(
        "GET data/read/extractor_db_result_from_tax_no called with tax_no=%s", tax_no
    )
    try:
        result = db_manager.read_extractor_db_result_from_tax_no(tax_no)

        if not result:
            logging.warning("ExtractorResult not found for tax_no=%s", tax_no)
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="not found"
            )

        logging.info("Successfully fetched ExtractorResult for tax_no=%s", tax_no)
        return result

    except HTTPException:
        raise
    except Exception as e:
        logging.error("Error reading ExtractorResult for tax_no=%s: %s", tax_no, e)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="not found")


@router.get("/read/extractor_db_result_from_cid/{cid}", response_model=ExtractorResult)
async def read_extractor_db_result_from_cid_endpoint(cid: str):
    """
    endpoint for testing read_extractor_db_result_from_cid(cid)
    :param cid: str
    :return: ExtractorResult
    """
    logging.info("GET data/read/extractor_db_result_from_cid called with cid=%s", cid)
    try:
        result = db_manager.read_extractor_db_result_from_cid(cid)

        if not result:
            logging.warning("ExtractorResult not found for cid=%s", cid)
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="not found"
            )

        logging.info("Successfully fetched ExtractorResult for cid=%s", cid)
        return result

    except HTTPException:
        raise
    except Exception as e:
        logging.error("Error reading ExtractorResult for cid=%s: %s", cid, e)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="not found")


@router.post("/insert/extractor_db_result", status_code=status.HTTP_200_OK)
async def insert_extractor_db_result_endpoint(extractor_result: ExtractorResult):
    """
    endpoint for testing insert_extractor_db_result(extractor_result)
    :param extractor_result: ExtractorResult
    :return: status.HTTP_200_OK
    """
    logging.info(
        "POST data/insert/extractor_db_result called with cid: %s",
        extractor_result.cid,
    )
    db_manager.insert_extractor_db_result(extractor_result)
    return Response(status_code=status.HTTP_200_OK)


@router.post("/insert/company_db_model", status_code=status.HTTP_200_OK)
async def insert_company_db_model_endpoint(company_db_model: CompanyDBModel):
    """
    endpoint for testing insert_company_db_model(company_model)
    :param company_db_model: CompanyDBModel
    :return: status.HTTP_200_OK
    """
    logging.info(
        "POST data/insert/company_db_model called with cid: %s",
        company_db_model.cid,
    )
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
    logging.info(
        "POST data/insert/company_overview_db_model called with cid: %s",
        company_overview_db_model.cid,
    )
    db_manager.insert_company_overview_db_model(company_overview_db_model)
    return Response(status_code=status.HTTP_200_OK)


@router.put("/update/extractor_db_result", status_code=status.HTTP_200_OK)
async def update_extractor_db_result_endpoint(extractor_result: ExtractorResult):
    """
    endpoint for testing update_extractor_db_result(extractor_result)
    :param extractor_result: ExtractorResult
    :return: status.HTTP_200_OK
    """
    logging.info(
        "PUT data/update/extractor_db_result called with cid (sanitized): %s",
        extractor_result.cid,
    )
    db_manager.update_extractor_db_result(extractor_result)
    return Response(status_code=status.HTTP_200_OK)


@router.put("/update/company_db_model", status_code=status.HTTP_200_OK)
async def update_company_db_model_endpoint(company_model: CompanyDBModel):
    """
    endpoint for testing update_company_db_model(company_model)
    :param company_model: CompanyDBModel
    :return: status.HTTP_200_OK
    """
    logging.info(
        "PUT data/update/company_db_model called with cid: %s",
        company_model.cid,
    )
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
    logging.info(
        "PUT data/update/company_overview_db_model called with cid: %s",
        company_overview_db_model.cid,
    )
    db_manager.update_company_overview_db_model(company_overview_db_model)
    return Response(status_code=status.HTTP_200_OK)


@router.delete("/delete/extractor_db_result/{cid}", status_code=status.HTTP_200_OK)
async def delete_extractor_db_result_endpoint(cid: str):
    """
    endpoint for testing delete_extractor_db_result(cid)
    :param cid: str
    :return: status.HTTP_200_OK
    """
    logging.info("DELETE data/delete/extractor_db_result called with cid=%s", cid)
    db_manager.delete_extractor_db_result(cid)
    return Response(status_code=status.HTTP_200_OK)


@router.delete("/delete/company_db_model/{cid}", status_code=status.HTTP_200_OK)
async def delete_company_db_model_endpoint(cid: str):
    """
    endpoint for testing delete_company_db_model(cid)
    :param cid: str
    :return: status.HTTP_200_OK
    """
    logging.info("DELETE data/delete/company_db_model called with cid=%s", cid)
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
    logging.info("DELETE data/delete/company_overview_db_model called with cid=%s", cid)
    db_manager.delete_company_overview_db_model(cid)
    return Response(status_code=status.HTTP_200_OK)


@router.delete("/delete/all_models/{cid}", status_code=status.HTTP_200_OK)
async def delete_all_models_endpoint(cid: str):
    """
    endpoint for testing delete_all_models_endpoint(cid)
    :param cid: str
    :return: status.HTTP_200_OK
    """
    logging.info("DELETE data/delete/all_models called with cid=%s", cid)
    db_manager.delete_all_models(cid)
    return Response(status_code=status.HTTP_200_OK)


@router.delete("/crawl_result/{reference}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_crawl_result_endpoint(reference: str):
    """endpoint to delete crawl result from database with the given reference
    Args:
        reference: The UUID of the crawl result
    """
    logging.info(
        "DELETE data/crawl_result/{reference} called with reference=%s", reference
    )
    try:
        db_manager.delete_crawl_result_db_model(reference)
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except Exception as e:
        logging.error("Error deleting CrawlResult for reference=%s: %s", reference, e)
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
    logging.info(
        "GET data/crawl_result/{reference} called with reference=%s", reference
    )
    try:
        db_result = db_manager.read_company_crawl_result_db_model_from_reference(
            reference
        )
        if not db_result:
            logging.error("CrawlResult for reference=%s not found", reference)
            return Response(status_code=status.HTTP_404_NOT_FOUND)
        return db_result
    except Exception as e:
        logging.error("Error reading CrawlResult for reference=%s: %s", reference, e)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)


@router.post("/crawl_result")
async def post_crawl_result_endpoint(request: CrawlResult):
    """endpoint for inserting a new crawl result into the Database
    Args:
        request: CrawlResult object

    Returns:
        A CrawlResult object
    """
    logging.info("POST data/crawl_result/{request} called with request=%s", request)
    success, reference = db_manager.insert_crawl_result_db_model(request)
    if success and reference is not None:
        return ReferenceObject(id=str(reference))
    else:
        logging.error("Error inserting CrawlResult for reference=%s", reference)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)


@router.post("/updater_result")
async def post_updater_result_endpoint(request: UpdaterResult):
    """endpoint for updating a CompanyDBModel & CompanyOverviewDBModel with a UpdaterResult
    Args:
        request: UpdaterResult object

    Returns:
        A CrawlResult object
    """
    logging.info("POST data/updater_result/{request} called with cid=%s", request.cid)
    try:
        coordinates: CoordinatesModel = Geocoder().lookup(
            street=request.contact.street,
            city=request.contact.city,
            zip=request.contact.zip,
            no=request.contact.no,
        )
    except LookupError:
        logging.error("LookupError: Geocoding failed")
        return Response(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY)
    company_db_model = updater_result_to_company_db_model(request, coordinates)
    logging.info(f"Processed company model: {company_db_model.cid}")
    company_overview_db_model = company_db_model_to_overview_db_model(company_db_model)
    if db_manager.update_company_db_model(
        company_db_model
    ) and db_manager.update_company_overview_db_model(company_overview_db_model):
        reference_object_json = ReferenceObject(
            id=str(company_db_model.cid)
        ).model_dump()
        logging.info(f"Updated company data in DB for: {company_db_model.cid}")
        return reference_object_json
    logging.error("Error updating company data in DB for: %s", company_db_model.cid)
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)


@router.get("/extractor_result/{reference}", response_model=ExtractorResult)
async def get_extractor_result_endpoint(reference: str):
    """endpoint to get extractor_result from database with the given reference
    Args:
        reference: The UUID of the crawl result

    Returns:
        A ExtractorResult object
    """
    logging.info(
        "GET data/extractor_result/{reference} called with reference=%s", reference
    )
    try:
        db_result = db_manager.read_extractor_db_result_from_cid(reference)
        if not db_result:
            logging.error("ExtractorResult for reference=%s not found", reference)
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
        return db_result

    except HTTPException as e:
        logging.error(
            "Error reading extractor_result for reference=%s: %s", reference, e
        )
        raise


@router.post("/extractor_result")
async def post_extractor_result_endpoint(request: ExtractorResult):
    """endpoint for updating a ExtractorResult in the Database
    Args:
        request: ExtractorResult object

    Returns:
        the reference of the ExtractorResult object
    """
    logging.info("POST data/extractor_result/{request} called with cid=%s", request.cid)
    try:
        extractor_result = ExtractorResultMerger.process_extractor_result(
            db_manager, request
        )
        if not extractor_result:
            logging.error(
                "Failed to process or persist ExtractorResult with cid=%s", request.cid
            )
            return HTTPException(status_code=status.HTTP_400_BAD_REQUEST)
        logging.info(f"ExtractorResult processed and persisted: {extractor_result.cid}")
        reference_object_json = ReferenceObject(
            id=str(extractor_result.cid)
        ).model_dump()
        return reference_object_json
    except HTTPException as e:
        logging.error("Error posting extractor_result:%s", e)
        raise
