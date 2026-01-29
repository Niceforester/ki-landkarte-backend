import logging
from typing import List

import httpx
from altcha import Challenge, verify_solution
from fastapi import APIRouter, Body, HTTPException, Query, Request, Response, status
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.api.data.data_services.crawl import validate_and_normalize_urls
from app.api.user.company.register import filter_and_mark_debounced
from app.api.user.security import remove_dollar_prefix
from app.services.captcha import generate_altcha_challenge
from app.shared.data.company_details_model import CompanyDetails
from app.shared.data.company_overview_db_model import CompaniesOverviewUASModel
from app.shared.data.submit_altcha_payload import SubmitAltchaPayload
from app.shared.data.urls import Urls

router = APIRouter()

__COMPANY_TAG = "User API Service: Company"
__CAPTCHA_TAG = "User API Service: Captcha"

__SUBMIT_ALTCHA_PAYLOAD_EXAMPLE = {
    "algorithm": "SHA-256",
    "challenge": "52eb48b9e6db072b1cd7eff313ebd89432e1289977843360de6eaabf90228d26",
    "number": 23981,
    "salt": "bb33119a0c5e348cd5439449?expires=1768506627",
    "signature": "ffe1e22cf3f806e76cc12c588f6ed8cd8618d9e06ac9e81466e0f5ee59ced26b",
}


REQUEST_TIMEOUT = 10
DEFAULT_LIMITER = "10/second"
limiter = Limiter(key_func=get_remote_address)


@router.get(
    path="/captcha/challenge",
    tags=[__CAPTCHA_TAG],
    summary="Get captcha challenge",
    description="Get a challenge for the ALTCHA captcha system",
    responses={
        status.HTTP_200_OK: {
            "description": "Successful Response",
            "content": {
                "application/json": {
                    "example": {
                        "algorithm": "SHA-256",
                        "challenge": "97fda2afe0b06fd158053c53505f6612a972d525b4104d87d21f6ab245635bc8",
                        "max_number": 100000,
                        "salt": "c4cb7c0c86e1aeaadfa04bb0?expires=1768505049",
                        "signature": "4ff8c69b95af5910b7eec84a83efee16ab74aae6d8388d8f387319874a3b8e2f",
                    }
                }
            },
        }
    },
    response_model=None,
)
@limiter.limit(DEFAULT_LIMITER)
async def get_altcha_challenge(request: Request) -> Challenge:  # noqa: ARG001
    """Provides a challenge for the ALTCHA captcha system.

    Returns:
        Response: JSON string with the challenge data.

    Raises:
        HTTPException: If the challenge generation fails (HTTP 500).
    """
    try:
        challenge = generate_altcha_challenge()
        return challenge
    except Exception as e:
        logging.error(f"Error generating ALTCHA challenge: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate captcha challenge: {e}",
        )


@router.post(
    path="/captcha/submit",
    tags=[__CAPTCHA_TAG],
    summary="Check solution to challenge",
    description="Check solution for ALTCHA challenge. Endpoint returns 200 if solution is correct and 400 otherwise.",
    responses={
        status.HTTP_400_BAD_REQUEST: {
            "description": "Invalid solution",
        },
    },
)
@limiter.limit(DEFAULT_LIMITER)
async def submit_altcha_captcha(
    request: Request,  # noqa: ARG001
    payload: SubmitAltchaPayload = Body(..., example=__SUBMIT_ALTCHA_PAYLOAD_EXAMPLE),
) -> Response:
    """Verifies the ALTCHA captcha response from the client.

    Args:
        payload: The captcha response payload from the client.

    Returns:
        Response: 200 if validation was successful, 400 if solution is invalid

    Raises:
        HTTPException: If verification fails due to a server error (HTTP 500).
    """
    ok, error = verify_solution(payload.to_payload(), hmac_key="", check_expires=True)

    if error == "Altcha payload expired":
        logging.warning("ALTCHA payload expired")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Altcha payload expired",
        )

    if error:
        # There was an error during verification
        logging.warning(f"ALTCHA captcha verification error: {error}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"ALTCHA captcha verification error: {error}",
        )

    if ok:
        # The solution is valid
        logging.debug("ALTCHA captcha verification successful")
        return Response(
            "ALTCHA captcha verification successful",
            media_type="text/plain",
            status_code=status.HTTP_200_OK,
        )

    # The solution is invalid
    logging.error("ALTCHA captcha: invalid solution")
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Invalid solution",
    )


@router.get(
    path="/company/search",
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
@limiter.limit(DEFAULT_LIMITER)
async def search_companies(
    request: Request,  # noqa: ARG001
    tag: List[str] = Query(default=[], description="Tags (not implemented, yet)"),
    q: str = Query(default="", description="Search query"),
) -> CompaniesOverviewUASModel:
    """
    Providing GET-endpoint to search for companies

    :param tag: tags for filtering list, not implemented yet!
    :param q: search query to search for the companies description

    :return: company overview representing search results
    """
    search_term: str = remove_dollar_prefix(q)
    logging.info(
        "GET user/company/search called with tags=%s and query=%s", tag, search_term
    )
    try:
        url: str = "/data/company/search"
        client: httpx.AsyncClient = request.app.state.http_client

        res = await client.get(url, params={"q": search_term, "tags": tag})
        res.raise_for_status()
        overviews: CompaniesOverviewUASModel = CompaniesOverviewUASModel.model_validate(
            res.json()
        )
        if not overviews.companies:
            logging.info(
                "GET user/company/search returned empty CompanyOverviewUASModel"
            )
        return overviews
    except httpx.HTTPStatusError as e:
        logging.error(
            f"DAS returned error {e.response.status_code} for search_term: {search_term} and tags: {tag}"
        )
        raise HTTPException(status_code=e.response.status_code, detail=e.response.text)
    except (httpx.ConnectError, httpx.TimeoutException) as e:
        logging.error(f"Could not connect to DAS: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Data API Service unreachable",
        )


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
        }
    },
)
@limiter.limit(DEFAULT_LIMITER)
async def user_company_details(
    request: Request,  # noqa: ARG001
    cid: str = Query(description="Company ID"),
) -> CompanyDetails:
    """
    Get detailed information about a specific company

    :param cid: company ID
    :return: company details
    """
    logging.info("GET user/company/details called with cid=%s", cid)

    try:
        url: str = "/data/company/details"
        client: httpx.AsyncClient = request.app.state.http_client

        res = await client.get(url, params={"cid": cid})
        res.raise_for_status()

        return CompanyDetails.model_validate(res.json())
    except httpx.HTTPStatusError as e:
        logging.error(f"DAS returned error {e.response.status_code} for {cid}")
        raise HTTPException(status_code=e.response.status_code, detail=e.response.text)
    except (httpx.ConnectError, httpx.TimeoutException) as e:
        logging.error(f"Could not connect to DAS: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Data API Service unreachable",
        )


@router.post(
    path="/company/register",
    tags=[__COMPANY_TAG],
    summary="Register a new company",
    description="Crawl the provided URLs after validation to register new companies.\n\n"
    + "Note that the same URL will only be considered once within one hour after the first submission",
    responses={
        status.HTTP_200_OK: {"description": "Successful Response"},
        status.HTTP_422_UNPROCESSABLE_ENTITY: {
            "description": "Unprocessable Entity",
            "content": {
                "application/json": {
                    "example": {"detail": "One or more URLs are invalid"}
                }
            },
        },
    },
)
@limiter.limit("1/10 seconds")
async def register_company(
    request: Request,  # noqa: ARG001
    urls: Urls,
) -> Response:
    """
    Endpoint for submitting URLs to the crawler with debouncing.
    URLs that have been processed within the last hour are ignored (debounced)
    and will not be sent to the crawler queue

    Args:
        urls: Urls object containing the list of URLs to validate and submit

    Returns:
        Empty HTTP_200_OK response if the request was processed successfully.
        If validation of the remaining URLs fails, returns HTTP_422_UNPROCESSABLE_ENTITY.
    """
    logging.info("POST user/company/register called")
    urls = validate_and_normalize_urls(urls)
    urls.urls = filter_and_mark_debounced(urls.urls)

    if not urls.urls:
        logging.info("All submitted URLs are currently debounced; nothing sent to DAS")
        return Response(status_code=status.HTTP_200_OK)

    try:
        url: str = "/data/crawl"
        client: httpx.AsyncClient = request.app.state.http_client
        res = await client.post(
            url, json=urls.model_dump(mode="json"), timeout=REQUEST_TIMEOUT
        )
        res.raise_for_status()
    except httpx.HTTPStatusError as e:
        logging.error(f"DAS returned error {e.response.status_code}")
        raise HTTPException(status_code=e.response.status_code, detail=e.response.text)
    except (httpx.ConnectError, httpx.TimeoutException) as e:
        logging.error(f"Could not connect to DAS: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Data API Service unreachable",
        )
    return Response(status_code=status.HTTP_200_OK)
