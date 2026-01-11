import logging

from fastapi import HTTPException, status

from app.services.mongo import DatabaseManager
from app.shared.data.company_details_model import CompanyDetails


def get_company_details_by_cid(cid: str) -> CompanyDetails:
    """
    Fetch company details by company ID (cid).
    :param cid: Company ID
    :return: CompanyDetails or raises HTTPException if not found
    """

    result = DatabaseManager().read_company_details_db_model_from_cid(cid)
    if result is None:
        logging.error("Company with cid=%s not found", cid)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Company with cid {cid} not found",
        )

    logging.info("Successfully fetched company details for cid=%s", cid)
    return result
