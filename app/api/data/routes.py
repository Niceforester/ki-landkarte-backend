import logging
from typing import List

from fastapi import (
    APIRouter,
    Body,
    HTTPException,
    Query,
    Response,
    status,
)

import app.api.data.company.search as data_search
from app.api.data.company.details import get_company_details_by_cid
from app.api.data.company.search import id_by_tax_no
from app.api.data.data_services.crawl import (
    SEED,
    check_blacklist,
    collect_main_urls,
    extract_domain,
    normalize_url,
    validate_and_normalize_urls,
)
from app.api.data.data_services.extract import CrawlResult, extract_data
from app.api.data.data_services.update import ExtractorResult, process_extractor_result
from app.services.extractor_result_merger import ExtractorResultMerger
from app.services.geocoder import Geocoder
from app.services.mongo import DatabaseManager
from app.services.rabbitmq import (
    Queues,
    company_db_model_to_overview_db_model,
    publish_message,
    updater_result_to_company_db_model,
)
from app.shared.data.blacklist_db_model import BlacklistDBModel
from app.shared.data.blacklist_response import BlacklistResponse
from app.shared.data.company_db_model import CompanyDBModel
from app.shared.data.company_details_model import CompanyDetails
from app.shared.data.company_overview_db_model import (
    CompaniesOverviewUASModel,
    CompanyOverviewDBModel,
)
from app.shared.data.company_reference import CompanyReference
from app.shared.data.reference_object import ReferenceObject
from app.shared.data.shared_models import CoordinatesModel
from app.shared.data.tax_no_model import TaxNoModel
from app.shared.data.updater_result import UpdaterResult
from app.shared.data.urls import Urls

router = APIRouter()
db_manager = DatabaseManager()

__DATA_SERVICES_TAG = "Data API Service: Data Services"
__COMPANY_TAG = "Data API Service: Company"
__DATABASE_TESTING_TAG = "Data API Service: Database - Testing"
__DATABASE_DATA_SERVICES_TAG = "Data API Service: Database - Data Services"
__BLACKLIST_TAG = "Data API Service: Blacklist"


@router.post(
    path="/update",
    tags=[__DATA_SERVICES_TAG],
    summary="Insert company models from extractor result",
    description="Start update process for provided extractor result. "
    + "Writes extractor result into database and sends reference ID to Updater via RabbitMQ.\n\n"
    + "The backend will handle the result of the Updater which will be published on the output queue. This will"
    + "generate the company models.",
    responses={
        status.HTTP_400_BAD_REQUEST: {
            "description": "Bad Request",
            "content": {
                "application/json": {"example": {"detail": "Invalid page url: {url}"}}
            },
        },
        status.HTTP_422_UNPROCESSABLE_ENTITY: {
            "description": "Unprocessable Entity",
            "content": {
                "application/json": {
                    "example": {"detail": "Missing required fields for cid {cid}"}
                }
            },
        },
        status.HTTP_500_INTERNAL_SERVER_ERROR: {
            "description": "Internal Server Error",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Writing ExtractorResult with cid {cid} failed"
                    }
                }
            },
        },
    },
)
async def update(extractor_result: ExtractorResult) -> Response:
    """Update data from an ExtractorResult.

    Args:
        extractor_result: An ExtractorResult to update the data.

    Returns:
        A Response
    """
    logging.info(
        "POST data/update called with cid: %s",
        extractor_result.cid,
    )
    return await process_extractor_result(extractor_result)


@router.post(
    path="/crawl",
    tags=[__DATA_SERVICES_TAG],
    summary="Start crawl process",
    description="URLs are validated, filtered against the blacklist (ref. `GET  /data/blacklist`). Writes result into "
    + "database and sends reference ID to Crawler via RabbitMQ. The Crawler will crawl the HTML pages and all linked "
    + "pages for a certain depth.\n\n"
    + "The backend will handle the result of the Crawler which will be published on the output queue and trigger the "
    + "the extract process.",
    responses={
        status.HTTP_422_UNPROCESSABLE_ENTITY: {
            "description": "Unprocessable Entity",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "URL validation failed: invalid URLs found: {invalid_urls}"
                    }
                }
            },
        },
    },
)
async def crawl_urls(urls: Urls) -> Response:
    """
    Endpoint for submitting URLs to the crawler. Also validates and normalised URLS and filters for blacklist.
    Args:
        urls: A list of URLs to crawl
    Returns: response showing that either no URLs are left to crawl after pre-processing
             or for successful sending to RMQ
    """
    logging.info("POST data/crawl called")
    urls = validate_and_normalize_urls(urls)

    filtered_urls = check_blacklist(urls)
    if len(filtered_urls.urls) == 0:
        logging.info("No URL for crawling will be sent to RMQ")
        return Response(
            status_code=status.HTTP_200_OK,
            content="No URLs left to crawl after pre-processing",
            media_type="text/plain",
        )

    for url in filtered_urls.urls:
        await publish_message(
            Queues.CRAWLER_INPUT.value, Urls(urls=[url]).model_dump_json()
        )

    logging.info("Successfully sent crawl URLs to queue")
    return Response(
        status_code=status.HTTP_200_OK,
        content="Successfully sent URLs to queue",
        media_type="text/plain",
    )


@router.post(
    path="/extract",
    tags=[__DATA_SERVICES_TAG],
    summary="Start extract process",
    description="Start extract process for provided crawl result.\n\n"
    + "Writes crawl result into database and sends reference ID to Extractor via RabbitMQ., which extracts the text "
    + "and removes HTML tags for easier processing.\n\n"
    + "The backend will handle the result of the Extractor which will be published on the output queue and trigger the "
    + "the update process.",
    responses={
        status.HTTP_400_BAD_REQUEST: {
            "description": "Bad Request",
            "content": {
                "application/json": {
                    "example": {"detail": "Invalid or missing domain: {domain}"}
                }
            },
        },
        status.HTTP_422_UNPROCESSABLE_ENTITY: {
            "description": "Unprocessable Entity",
            "content": {
                "application/json": {
                    "example": {"detail": "No valid pages found for domain {domain}"}
                }
            },
        },
    },
)
async def extract(crawl_result: CrawlResult) -> Response:
    """The endpoint to extract data from a CrawlResult.

    Args:
        crawl_result: A CrawlResult from where data should be extracted.

    Returns:
        The API response
    """
    logging.info(
        "POST data/extract called with tld: %s",
        crawl_result.tld,
    )
    return await extract_data(crawl_result)


@router.get(
    "/company/search",
    tags=[__COMPANY_TAG],
    summary="Search companies by query and tags",
    description="Search companies using a full-text query.\n\nNote that tag filters are **not** implemented, yet!.",
    response_model=CompaniesOverviewUASModel,
    responses={
        status.HTTP_500_INTERNAL_SERVER_ERROR: {
            "description": "Internal Server Error",
            "content": {
                "application/json": {"example": {"detail": "error description"}}
            },
        },
    },
)
async def search_companies(
    tag: List[str] = Query(default=[], description="Tags (not implemented, yet)"),
    q: str = Query(default="", description="Search query"),
) -> CompaniesOverviewUASModel:
    """
    Search for companies with tags and query

    :param tag: tags for filtering list, not implemented yet!
    :param q: search query to search for the companies description

    :return: company overview representing search results
    """
    logging.info(
        "GET data/company/search_companies called with tags=%s and query=%s", tag, q
    )
    return data_search.search_companies(tag, q)


@router.get(
    path="/company/details",
    tags=[__COMPANY_TAG],
    summary="Get company detail",
    description="Get details for the company represented by the given company id (`cid`)",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "description": "Not found",
            "content": {
                "application/json": {
                    "example": {"detail": "Company with cid {cid} not found"}
                }
            },
        },
    },
)
async def get_company_details(
    cid: str = Query(description="Company ID"),
) -> CompanyDetails:
    """
    Get detailed information about a specific company

    :param cid: company ID
    :return: company details
    """
    logging.info("GET data/company/details called with cid=%s", cid)
    company_details = get_company_details_by_cid(cid)
    if not company_details:
        logging.error("Company with cid=%s not found", cid)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Company with cid {cid} not found",
        )
    return company_details


@router.post(
    path="/company/search/id_by_tax_no",
    tags=[__COMPANY_TAG],
    summary="Search for company id by tax number",
    description="Search for stored company in the database by tax number. Returns corresponding company id.",
    responses={
        status.HTTP_204_NO_CONTENT: {
            "description": "No Content",
            "content": {
                "application/json": {
                    "example": {"detail": "No company found for the given tax number"}
                }
            },
        },
    },
)
async def company_id_by_tax_no(request: TaxNoModel) -> CompanyReference:
    """
    search for a cid by tax number

    :param request: Request body containing the tax number.
    :raises: HTTPException status_code 204 if no company found with given tax_no
    :return: company id matching to tax number
    """
    logging.info(
        "POST data/company/search/id_by_tax_no called with tax no: %s", request.tax_no
    )
    cid = id_by_tax_no(request.tax_no)
    if cid is None:
        logging.warning("No company found for tax_no=%s", request.tax_no)
        raise HTTPException(
            status_code=status.HTTP_204_NO_CONTENT,
            detail="No company found for the given tax number",
        )
    logging.info("Found company cid=%s for tax_no=%s", cid, request.tax_no)
    return CompanyReference(cid=cid)


@router.get(
    path="/read/all_company_overview_db_model",
    tags=[__DATABASE_TESTING_TAG],
    summary="Get all company overview db model",
    description="Read all stored companies, providing short overview models.",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "description": "Not found",
            "content": {
                "application/json": {
                    "example": {"detail": "No company overview models found"}
                }
            },
        },
    },
    response_model=List[CompanyOverviewDBModel],
)
async def read_all_company_overview_db_model_endpoint() -> List[CompanyOverviewDBModel]:
    """
    Read all stored companies, providing the short overview model.

    :return: List[CompanyOverviewDBModel]
    """
    logging.info("GET data/read/all_company_overview_db_model called")
    try:
        result = db_manager.read_all_company_overview_db_model()

        if not result:
            logging.warning("No company overview models found")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No company overview models found",
            )

        logging.info("Fetched %d company overview models", len(result))
        return result

    except HTTPException:
        raise
    except Exception as e:
        logging.error("Error reading company overview models: %s", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error reading company overview models: {e}",
        )


@router.get(
    path="/read/all_company_db_model",
    tags=[__DATABASE_TESTING_TAG],
    summary="Get all company db models",
    description="Read all stored companies, providing full models.",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "description": "Not found",
            "content": {
                "application/json": {
                    "example": {"detail": "No company overview models found"}
                }
            },
        },
    },
    response_model=List[CompanyDBModel],
)
async def read_all_company_db_model_endpoint() -> List[CompanyDBModel]:
    """
    endpoint for testing read_all_company_db_model()

    Returns:
         List[CompanyDBModel]
    Raises:
        HTTPException status_code 404 if no all_company_db_models found
    """
    logging.info("GET data/read/read_all_company_db_model called")
    try:
        result = db_manager.read_all_company_db_model()

    except Exception as e:
        logging.error("Error reading company_db_model: %s", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error reading company_db_model: {e}",
        )

    if not result:
        logging.warning("No company_db_model found")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No company overview models found",
        )

    logging.info("Fetched %d company_db_model", len(result))
    return result


@router.get(
    path="/read/company_db_model_from_cid/{cid}",
    tags=[__DATABASE_TESTING_TAG],
    summary="Read company model from cid",
    description="Read company model from company ID, providing long model.",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "description": "Not found",
            "content": {
                "application/json": {
                    "example": {"detail": "CompanyDBModel not found for {cid}"}
                }
            },
        },
    },
)
async def read_company_db_model_from_cid_endpoint(cid: str) -> CompanyDBModel:
    """
    Read company model from company ID, providing long model

    :param cid: company id
    :return: long company model
    """
    logging.info("GET data/read/company_db_model_from_cid called with cid=%s", cid)
    try:
        result = db_manager.read_company_db_model_from_cid(cid)

        if not result:
            logging.warning("CompanyDBModel not found for cid=%s", cid)
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"CompanyDBModel not found for {cid}",
            )

        logging.info("Successfully fetched CompanyDBModel for cid=%s", cid)
        return result

    except HTTPException:
        raise
    except Exception as e:
        logging.error("Error reading CompanyDBModel for cid=%s: %s", cid, e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error reading CompanyDBModel for cid {cid}: {e}",
        )


@router.get(
    path="/read/extractor_db_result_from_tax_no/{tax_no}",
    tags=[__DATABASE_TESTING_TAG],
    summary="Read extractor result from tax number",
    description="Read extractor result from tax number",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "description": "Not found",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "ExtractorResult not found for tax_no {tax_no}"
                    }
                }
            },
        },
    },
    response_model=ExtractorResult,
)
async def read_extractor_db_result_from_tax_no_endpoint(tax_no: str) -> ExtractorResult:
    """
    Read extractor result from tax number

    :param tax_no: tax number
    :return: extractor result
    """
    logging.info(
        "GET data/read/extractor_db_result_from_tax_no called with tax_no=%s", tax_no
    )
    try:
        result: ExtractorResult | None = db_manager.read_extractor_result_from_tax_no(
            tax_no
        )

        if not result:
            logging.warning("ExtractorResult not found for tax_no=%s", tax_no)
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"ExtractorResult not found for tax_no {tax_no}",
            )

        logging.info("Successfully fetched ExtractorResult for tax_no=%s", tax_no)
        return result

    except HTTPException:
        raise
    except Exception as e:
        logging.error("Error reading ExtractorResult for tax_no=%s: %s", tax_no, e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error reading ExtractorResult for tax_no {tax_no}: {e}",
        )


@router.get(
    path="/read/extractor_db_result_from_cid/{cid}",
    tags=[__DATABASE_TESTING_TAG],
    summary="Read extractor result from cid",
    description="Read extractor result from extractor company ID.",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "description": "Not found",
            "content": {
                "application/json": {
                    "example": {"detail": "ExtractorResult not found for cid {cid}"}
                }
            },
        },
    },
    response_model=ExtractorResult,
)
async def read_extractor_db_result_from_cid_endpoint(cid: str) -> ExtractorResult:
    """
    Read extractor result from cid

    :param cid: company ID
    :return: extractor result
    """
    logging.info("GET data/read/extractor_db_result_from_cid called with cid=%s", cid)
    try:
        result = db_manager.read_extractor_result_from_cid(cid)

        if not result:
            logging.warning("ExtractorResult not found for cid=%s", cid)
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"ExtractorResult not found for cid {cid}",
            )

        logging.info("Successfully fetched ExtractorResult for cid=%s", cid)
        return result

    except HTTPException:
        raise
    except Exception as e:
        logging.error("Error reading ExtractorResult for cid=%s: %s", cid, e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error reading ExtractorResult for cid {cid}: {e}",
        )


@router.post(
    path="/insert/extractor_db_result",
    tags=[__DATABASE_TESTING_TAG],
    summary="Insert extractor result into database",
    description="Insert extractor result into database",
)
async def insert_extractor_db_result_endpoint(
    extractor_result: ExtractorResult,
) -> Response:
    """
    endpoint for testing insert_extractor_db_result(extractor_result)
    :param extractor_result: ExtractorResult
    :return: status.HTTP_200_OK
    """
    try:
        logging.info(
            "POST data/insert/extractor_db_result called with cid: %s",
            extractor_result.cid,
        )
        db_manager.insert_extractor_result_db_model(extractor_result)
        return Response(status_code=status.HTTP_200_OK)
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error inserting ExtractorDBResult: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error inserting ExtractorDBResult: {e}",
        )


@router.post(
    path="/insert/company_db_model",
    tags=[__DATABASE_TESTING_TAG],
    summary="Insert company model into database",
    description="Insert company model into database",
)
async def insert_company_db_model_endpoint(
    company_db_model: CompanyDBModel,
) -> Response:
    """
    endpoint for testing insert_company_db_model(company_model)
    :param company_db_model: CompanyDBModel
    :return: status.HTTP_200_OK
    """
    try:
        logging.info(
            "POST data/insert/company_db_model called with cid: %s",
            company_db_model.cid,
        )
        db_manager.insert_company_db_model(company_db_model)
        return Response(status_code=status.HTTP_200_OK)
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error inserting CompanyDBModel: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error inserting CompanyDBModel: {e}",
        )


@router.post(
    path="/insert/company_overview_db_model",
    tags=[__DATABASE_TESTING_TAG],
    summary="Insert company overview result into database",
    description="Insert company overview result into database",
)
async def insert_company_overview_db_model_endpoint(
    company_overview_db_model: CompanyOverviewDBModel,
) -> Response:
    """
    endpoint for testing insert_company_overview_db_model(company_overview_model)
    :param company_overview_db_model: CompanyOverviewDBModel
    :return: status.HTTP_200_OK
    """
    try:
        logging.info(
            "POST data/insert/company_overview_db_model called with cid: %s",
            company_overview_db_model.cid,
        )
        db_manager.insert_company_overview_db_model(company_overview_db_model)
        return Response(status_code=status.HTTP_200_OK)
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error inserting CompanyOverviewDBModel: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error inserting CompanyOverviewDBModel: {e}",
        )


@router.put(
    path="/update/extractor_db_result",
    tags=[__DATABASE_TESTING_TAG],
    summary="Update extractor result in database",
    description="Update extractor result in database",
)
async def update_extractor_db_result_endpoint(
    extractor_result: ExtractorResult,
) -> Response:
    """
    endpoint for testing update_extractor_db_result(extractor_result)
    :param extractor_result: ExtractorResult
    :return: status.HTTP_200_OK
    """
    try:
        logging.info(
            "PUT data/update/extractor_db_result called with cid (sanitized): %s",
            extractor_result.cid,
        )
        db_manager.update_extractor_result_db_model(extractor_result)
        return Response(status_code=status.HTTP_200_OK)
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error updating ExtractorDBResult: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error inserting ExtractorDBResult: {e}",
        )


@router.put(
    path="/update/company_db_model",
    tags=[__DATABASE_TESTING_TAG],
    summary="Update company result in database",
    description="Update company result in database",
)
async def update_company_db_model_endpoint(company_model: CompanyDBModel) -> Response:
    """
    endpoint for testing update_company_db_model(company_model)
    :param company_model: CompanyDBModel
    :return: status.HTTP_200_OK
    """
    try:
        logging.info(
            "PUT data/update/company_db_model called with cid: %s",
            company_model.cid,
        )
        db_manager.update_company_db_model(company_model)
        return Response(status_code=status.HTTP_200_OK)
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error updating CompanyDBModel: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating CompanyDBModel: {e}",
        )


@router.put(
    path="/update/company_overview_db_model",
    tags=[__DATABASE_TESTING_TAG],
    summary="Update company overview result in database",
    description="Update company overview result in database",
)
async def update_company_overview_db_model_endpoint(
    company_overview_db_model: CompanyOverviewDBModel,
) -> Response:
    """
    endpoint for testing update_company_overview_db_model(company_overview_model)
    :param company_overview_db_model: CompanyOverviewDBModel
    :return: status.HTTP_200_OK
    """
    try:
        logging.info(
            "PUT data/update/company_overview_db_model called with cid: %s",
            company_overview_db_model.cid,
        )
        db_manager.update_company_overview_db_model(company_overview_db_model)
        return Response(status_code=status.HTTP_200_OK)
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error updating CompanyOverviewDBModel: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating CompanyOverviewDBModel: {e}",
        )


@router.delete(
    path="/delete/extractor_db_result/{cid}",
    tags=[__DATABASE_TESTING_TAG],
    summary="Delete extractor result from database",
    description="Delete extractor result from database",
)
async def delete_extractor_db_result_endpoint(cid: str) -> Response:
    """
    endpoint for testing delete_extractor_db_result(cid)
    :param cid: str
    :return: status.HTTP_200_OK
    """
    try:
        logging.info("DELETE data/delete/extractor_db_result called with cid=%s", cid)
        db_manager.delete_extractor_result_db_model(cid)
        return Response(status_code=status.HTTP_200_OK)
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error deleting ExtractorDBResult for cid {cid}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting ExtractorDBResult for cid {cid}: {e}",
        )


@router.delete(
    path="/delete/company_db_model/{cid}",
    tags=[__DATABASE_TESTING_TAG],
    summary="Delete company result from database",
    description="Delete company result from database",
)
async def delete_company_db_model_endpoint(cid: str) -> Response:
    """
    endpoint for testing delete_company_db_model(cid)
    :param cid: str
    :return: status.HTTP_200_OK
    """
    try:
        logging.info("DELETE data/delete/company_db_model called with cid=%s", cid)
        db_manager.delete_company_db_model(cid)
        return Response(status_code=status.HTTP_200_OK)
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error deleting CompanyDBModel for cid {cid}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting CompanyDBModel for cid {cid}: {e}",
        )


@router.delete(
    path="/delete/company_overview_db_model/{cid}",
    tags=[__DATABASE_TESTING_TAG],
    summary="Delete company overview result from database",
    description="Delete company overview result from database",
)
async def delete_company_overview_db_model_endpoint(cid: str) -> Response:
    """
    endpoint for testing delete_company_overview_db_model(cid)
    :param cid: str
    :return: status.HTTP_200_OK
    """
    try:
        logging.info(
            "DELETE data/delete/company_overview_db_model called with cid=%s", cid
        )
        db_manager.delete_company_overview_db_model(cid)
        return Response(status_code=status.HTTP_200_OK)
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error deleting CompanyOverviewDBModel for cid {cid}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting CompanyOverviewDBModel for cid {cid}: {e}",
        )


@router.delete(
    path="/delete/all_models/{cid}",
    tags=[__DATABASE_TESTING_TAG],
    summary="Delete all models from database",
    description="Delete all models with the passed `cid` from database, i.e. `ExtractorDBResult`, `CompandDBModel` "
    + "`CompanyOverviewDBModel`",
)
async def delete_all_models_endpoint(cid: str) -> Response:
    """
    endpoint for testing delete_all_models_endpoint(cid)
    :param cid: str
    :return: status.HTTP_200_OK
    """
    try:
        logging.info("DELETE data/delete/all_models called with cid=%s", cid)
        db_manager.delete_all_models(cid)
        return Response(status_code=status.HTTP_200_OK)
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error deleting all models for cid {cid}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting all models for cid {cid}: {e}",
        )


@router.delete(
    path="/crawl_result/{reference}",
    tags=[__DATABASE_DATA_SERVICES_TAG],
    summary="Delete crawl result from database",
    description="Delete crawl result with the passed reference from database",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_crawl_result_endpoint(reference: str) -> Response:
    """endpoint to delete crawl result from database with the given reference
    Args:
        reference: The UUID of the crawl result
    """
    try:
        logging.info(
            "DELETE data/crawl_result/{reference} called with reference=%s", reference
        )
        db_manager.delete_crawl_result_db_model(reference)
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except HTTPException:
        raise
    except Exception as e:
        logging.error("Error deleting CrawlResult for reference=%s: %s", reference, e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting CrawlResult for reference {reference}: {e}",
        )


@router.get(
    path="/crawl_result/{reference}",
    tags=[__DATABASE_TESTING_TAG],
    summary="Read crawl result from database",
    description="Read crawl result with the passed reference from database",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "description": "Not found",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "CrawlResult for reference {reference} not found"
                    }
                }
            },
        }
    },
    response_model=CrawlResult,
)
async def get_crawl_result_endpoint(reference: str) -> Response | CrawlResult:
    """
    endpoint to get crawl result from database with the given reference
    Args:
        reference: The UUID of the crawl result

    Returns:
        A CrawlResult object
    """
    try:
        logging.info(
            "GET data/crawl_result/{reference} called with reference=%s", reference
        )
        db_result = db_manager.read_crawl_result_db_model_from_reference(reference)
        if not db_result:
            logging.error("CrawlResult for reference=%s not found", reference)
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"CrawlResult for reference {reference} not found",
            )
        return db_result
    except HTTPException:
        raise
    except Exception as e:
        logging.error("Error reading CrawlResult for reference=%s: %s", reference, e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error reading CrawlResult for reference {reference}: {e}",
        )


@router.post(
    path="/crawl_result",
    tags=[__DATABASE_DATA_SERVICES_TAG],
    summary="Insert crawl result in database",
    description="Update crawl result with the passed reference in database",
)
async def post_crawl_result_endpoint(request: CrawlResult) -> ReferenceObject:
    """endpoint for inserting a new crawl result into the Database
    Args:
        request: CrawlResult object

    Returns:
        A CrawlResult object
    """
    try:
        logging.info(
            "POST data/crawl_result/{request} called with request tld=%s", request.tld
        )
        success, reference = db_manager.insert_crawl_result_db_model(request)
        if success and reference is not None:
            return ReferenceObject(id=str(reference))
        else:
            logging.error(f"Error inserting CrawlResult with tld {request.tld}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error inserting CrawlResult with tld {request.tld}",
            )
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error inserting CrawlResult with tld {request.tld}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error inserting CrawlResult with tld {request.tld}: {e}",
        )


@router.post(
    path="/updater_result",
    tags=[__DATABASE_DATA_SERVICES_TAG],
    summary="Insert company models in database",
    description="Update existing CompanyDBModel and CompanyOverviewDBModel based on updater result.\n\n"
    + "Note that the following fields are required and must not be empty: cid, tax_no, urls.main, name, descriptions "
    + "(short and long), address and last_update.",
    responses={
        status.HTTP_422_UNPROCESSABLE_ENTITY: {
            "description": "Unprocessable Entity",
            "content": {
                "application/json": {
                    "example": {"detail": "LookupError: Geocoding failed: {error}"}
                }
            },
        },
    },
)
async def post_updater_result_endpoint(request: UpdaterResult) -> ReferenceObject:
    """endpoint for updating a CompanyDBModel & CompanyOverviewDBModel with a UpdaterResult
    Args:
        request: UpdaterResult object

    Returns:
        A CrawlResult object

    Raises:
        status.HTTP_422_UNPROCESSABLE_ENTITY when LookupError or result not in central germany
        status.HTTP_400_BAD_REQUEST on error updating company data
    """
    logging.info("POST data/updater_result/{request} called with cid=%s", request.cid)

    if not request.has_required_fields():
        logging.error("POST /data/updater_result called with missing required fields")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Not all required fields are provided (required fields: cid, tax_no, urls.main, name, "
            + "descriptions, address, last_update)",
        )

    geocoder: Geocoder = Geocoder()
    dbm: DatabaseManager = DatabaseManager()

    try:
        coordinates: CoordinatesModel = geocoder.lookup(
            street=request.contact.street,
            city=request.contact.city,
            zip=request.contact.zip,
            no=request.contact.no,
        )
    except LookupError as e:
        logging.error(f"LookupError: Geocoding failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"LookupError: Geocoding failed: {e}",
        )
    except Exception as e:
        logging.error(f"Geocoding failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error geocoding failed: {e}",
        )

    result = geocoder.does_contain_central_germany_zip(request.contact.zip)
    if not result:
        logging.warning("ZIP code not in central germany")
        try:
            dbm.delete_extractor_result_db_model(request.cid)
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="ZIP code not in central germany",
            )
        except HTTPException:
            raise
        except Exception as e:
            logging.error(f"Error deleting ExtractorDBResult: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error deleting ExtractorDBResult: {e}",
            )
    company_db_model = updater_result_to_company_db_model(request, coordinates)
    logging.info(f"Processed company model: {company_db_model.cid}")

    company_overview_db_model = company_db_model_to_overview_db_model(company_db_model)

    try:
        if db_manager.update_company_db_model(
            company_db_model
        ) and db_manager.update_company_overview_db_model(company_overview_db_model):
            logging.info(f"Updated company data in DB for: {company_db_model.cid}")
            return ReferenceObject(id=str(company_db_model.cid))
    except HTTPException:
        raise
    except Exception as e:
        logging.error(
            f"Error updating company data in DB for {company_db_model.cid}: {e}",
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating company data in DB for {company_db_model.cid}: {e}",
        )

    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=f"Error updating company data in database for {company_db_model.cid}",
    )


@router.get(
    path="/extractor_result/{reference}",
    tags=[__DATABASE_DATA_SERVICES_TAG],
    summary="Get extractor result from database",
    description="Get extractor result with passed reference from database",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "description": "Not found",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "ExtractorResult for reference {reference} not found"
                    }
                }
            },
        },
    },
    response_model=ExtractorResult,
)
async def get_extractor_result_endpoint(reference: str) -> ExtractorResult | None:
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
        db_result = db_manager.read_extractor_result_from_cid(reference)
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error reading extractor result for reference {reference}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error reading extractor result for reference {reference}: {e}",
        )

    if not db_result:
        logging.error("ExtractorResult for reference=%s not found", reference)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ExtractorResult for reference {reference} not found",
        )

    return db_result


@router.post(
    path="/extractor_result",
    tags=[__DATABASE_DATA_SERVICES_TAG],
    summary="Insert extractor result in database",
    description="Update extractor result with the passed reference in database",
    responses={
        status.HTTP_208_ALREADY_REPORTED: {
            "description": "Already Reported",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "ExtractorResult for cid {request.cid} already up to date"
                    }
                }
            },
        },
    },
    response_model=ReferenceObject,
)
async def post_extractor_result_endpoint(
    request: ExtractorResult,
) -> Response | ReferenceObject:
    """endpoint for updating a ExtractorResult in the Database
    Args:
        request: ExtractorResult object

    Returns:
        - 200 + ReferenceObject(id=<cid>) on success when changes were made
        - 208 when no content changes were made
        - 500 when processing or persisting the data fails
    """
    try:
        logging.info(
            "POST data/extractor_result/{request} called with cid=%s", request.cid
        )
        ref_id, changed = ExtractorResultMerger.process_extractor_result(
            db_manager, request
        )

        if not ref_id:
            logging.error(
                "Failed to process or persist ExtractorResult with cid=%s", request.cid
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to process or persist ExtractorResult with cid {request.cid}",
            )

        if not changed:
            logging.info(
                "ExtractorResult for cid=%s already up to date; returning 208.",
                request.cid,
            )
            raise HTTPException(
                status_code=status.HTTP_208_ALREADY_REPORTED,
                detail=f"ExtractorResult for cid {request.cid} already up to date",
            )

        logging.info("ExtractorResult processed and persisted with cid=%s", request.cid)
        return ReferenceObject(id=str(ref_id))
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error updating extractor result for cid {request.cid}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating extractor result for cid {request.cid}: {e}",
        )


@router.post(
    path="/blacklist",
    tags=[__BLACKLIST_TAG],
    summary="Add blacklist entry",
    description="Add URL to blacklist",
)
async def post_blacklist_urls_endpoint(
    url: str = Body(..., media_type="text/plain"),
) -> Response:
    """Adds a URL to the blacklist
    Args:
        url: The URL to add
    Returns:
        status.HTTP_200_OK if insert is successful
    Raises:
        status.HTTP_500_INTERNAL_SERVER_ERROR if insert failed
    """
    logging.info("POST data/blacklist/{url} called with url: url=%s", url)

    urls: Urls = validate_and_normalize_urls(Urls(urls=[url]))
    normalized = normalize_url(urls.urls[0])  # there is only one url in this list
    result = extract_domain(normalized)

    try:
        if any(entry.url == result for entry in db_manager.read_all_blacklist_model()):
            logging.info("URL already in blacklist: %s", result)
            return Response(status_code=status.HTTP_200_OK)

        model = BlacklistDBModel(url=result)
        success, reference = db_manager.insert_blacklist_db_model(model)
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error inserting blacklist entry {result}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error inserting blacklist entry {result}: {e}",
        )

    if not success:
        logging.error("Failed to insert blacklist URL: %s", result)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to insert blacklist URL: {result}",
        )

    logging.info("Successfully added URL to blacklist: %s", result)
    return Response(status_code=status.HTTP_200_OK)


@router.get(
    path="/blacklist",
    tags=[__BLACKLIST_TAG],
    summary="Read blacklist",
    description="Get all URLs stored in the blacklist",
    response_model=BlacklistResponse,
)
async def get_blacklist_urls_endpoint() -> BlacklistResponse:
    """Returns all URLs stored in the blacklist
    Returns:
        BlacklistResponse: A dictionary containing a list of blacklist entries.
        Returns a dictionary containing an empty list if no entries exist.

    Raises:
        status.HTTP_500_INTERNAL_SERVER_ERROR if the database read operation fails
    """
    logging.info("GET data/blacklist called")

    try:
        db_models = db_manager.read_all_blacklist_model()

        if not db_models:
            logging.warning("Blacklist is empty")
            return BlacklistResponse(urls=[])

        logging.info("Fetched %d blacklist entries", len(db_models))
        blacklist: BlacklistResponse = BlacklistResponse.from_db_model(db_models)
        return blacklist

    except HTTPException:
        raise
    except Exception as e:
        logging.error("Error reading blacklist entries: %s", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error reading blacklist entries: {e}",
        )


@router.post(
    path="/crawl/seed",
    tags=[__DATA_SERVICES_TAG],
    summary="Initiate crawl seed process",
    description="Crawl all seed URLs to find new relevant companies",
)
async def post_crawl_seed_endpoint() -> Response:
    """Endpoint for crawl from seed

    Returns:
        200(OK)
    """
    logging.info("POST data/crawl/seed called")
    await crawl_urls(SEED)
    return Response(status_code=status.HTTP_200_OK)


@router.post(
    path="/crawl/whitelist",
    tags=[__DATA_SERVICES_TAG],
    summary="Initiate re-crawl of whitelist",
    description="Re-Crawl all known companies that are already on the platform to update their details and "
    + "possibly find new ones",
)
async def post_crawl_whitelist_endpoint() -> Response:
    """Endpoint for crawl from whitelist

    Returns:
        200(OK)
    """
    logging.info("POST data/crawl/whitelist called")
    whitelist = collect_main_urls(db_manager)
    await crawl_urls(whitelist)
    return Response(status_code=status.HTTP_200_OK)
