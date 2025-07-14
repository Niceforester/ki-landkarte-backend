from fastapi import HTTPException
from app.services.mongo import DatabaseManager


def get_company_details_by_cid(cid: str):
    """
    Fetch company details by company ID (cid).
    :param cid: Company ID
    :return: CompanyDetails or raises HTTPException if not found
    """
    result = DatabaseManager().read_company_details_db_model_from_cid(cid)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Company with cid {cid} not found")
    return result
