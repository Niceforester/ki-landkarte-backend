import logging

from app.services.mongo import DatabaseManager
from app.shared.data.company_details_model import CompanyDetails


def get_company_details_by_cid(cid: str) -> CompanyDetails | None:
    """
    Fetch company details by company ID (cid).

    :param cid: Company ID
    :return: company details or None if not found
    """
    result = DatabaseManager().read_company_db_model_from_cid(cid)
    if result is None:
        logging.error("No CompanyDBModel found with cid=%s", cid)
        return None

    logging.info("Successfully fetched CompanyDBModel with cid=%s", cid)
    return CompanyDetails.from_db_model(result)
