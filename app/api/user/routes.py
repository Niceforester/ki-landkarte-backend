import logging
from typing import List

from fastapi import APIRouter, HTTPException, Query, Request, Response, status

import app.api.data.company.search as data_search
from app.api.data.company.details import get_company_details_by_cid
from app.api.user.company.register import process_company_register
from app.api.user.security import remove_dollar_prefix
from app.rate_limiter import limiter
from app.services.captcha import generate_altcha_challenge, verify_altcha_response
from app.shared.data.company_details_model import CompanyDetails
from app.shared.data.company_overview_db_model import CompaniesOverviewUASModel
from app.shared.data.urls import Urls

router = APIRouter()


@router.get("/captcha/challenge", response_class=Response)
@limiter.limit("2/second")
async def get_altcha_challenge(request: Request) -> Response:  # noqa: ARG001
    """Provides a challenge for the ALTCHA captcha system.

    Returns:
        Response: JSON string with the challenge data.

    Raises:
        HTTPException: If the challenge generation fails (HTTP 500).
    """
    try:
        challenge = generate_altcha_challenge()
        return Response(
            content=challenge,
            media_type="application/json",
            status_code=status.HTTP_200_OK,
        )
    except Exception as e:
        logging.error(f"Error generating ALTCHA challenge: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate captcha challenge",
        )


@router.post("/captcha/submit", response_class=Response)
@limiter.limit("2/second")
async def submit_altcha_captcha(request: Request, payload: dict) -> Response:  # noqa: ARG001
    """Verifies the ALTCHA captcha response from the client.

    Args:
        payload (dict): The captcha response payload from the client.

    Returns:
        Response: JSON indicating success (true/false).

    Raises:
        HTTPException: If verification fails due to a server error (HTTP 500).
    """
    try:
        is_valid = verify_altcha_response(payload)
        if is_valid:
            return Response(
                status_code=status.HTTP_200_OK,
            )
        else:
            return Response(
                status_code=status.HTTP_400_BAD_REQUEST,
            )
    except Exception as e:
        logging.error(f"Error verifying ALTCHA captcha: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to verify captcha response",
        )


@router.get("/company/search", response_model=CompaniesOverviewUASModel)
@limiter.limit("2/second")
async def search_companies(
    request: Request,  # noqa: ARG001
    tag: List[str] = Query(default=[]),
    q: str = Query(default=""),
) -> CompaniesOverviewUASModel:
    """
    Providing GET-Endpoint for List of Companies for FE
    List of companies: HTTP_200_OK
    empty List: HTTP_204_NO_CONTENT
    Exception: HTTP_400_BAD_REQUEST
    tags and a Search Query can be added to url
    :param tag: tags for filtering list
    :param q: search query to search for the companies description
    :return: CompaniesOverview or HTTP_400_BAD_REQUEST
    """
    logging.info("GET user/company/search called with tags=%s and query=%s", tag, q)
    try:
        overviews: CompaniesOverviewUASModel = data_search.search_companies(
            tags=tag, q=remove_dollar_prefix(q)
        )
        if not overviews.companies:
            logging.info(
                "GET user/company/search returned empty CompanyOverviewUASModel"
            )
        return overviews
    except Exception as e:
        logging.error("Error while loading companies: %s", e)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error while loading companies",
        )


@router.get("/company/details")
@limiter.limit("2/second")
async def user_company_details(request: Request, cid: str) -> CompanyDetails:  # noqa: ARG001
    """
    Providing GET-Endpoint for company details for FE
    Company details: HTTP_200_OK
    Not found: HTTP_404_NOT_FOUND
    Exception: HTTP_400_BAD_REQUEST
    :param cid: Company ID
    :return: CompanyDetails or HTTP_400_BAD_REQUEST
    """
    logging.info("GET user/company/details called with cid=%s", cid)
    return get_company_details_by_cid(cid)


@router.post("/company/register")
@limiter.limit("1/10 seconds")
async def crawl_urls(request: Request, urls: Urls) -> Response:  # noqa: ARG001
    """Endpoint for submitting URLs to the crawler with debouncing

    Args:
        urls: Urls object containing the list of URLs to validate and submit

    Returns:
        Empty HTTP_200_OK response if the request was processed successfully.
        URLs that have been processed within the last hour are ignored (debounced)
        and will not be sent to the crawler queue. If validation of the remaining
        URLs fails, FastAPI returns HTTP_422_UNPROCESSABLE_ENTITY.
    """
    logging.info("POST user/company/register called")
    await process_company_register(urls)
    return Response(status_code=status.HTTP_200_OK)
