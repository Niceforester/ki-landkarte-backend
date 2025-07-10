from app.services.mongo import DatabaseManager
from app.shared.data.company_details_model import CompanyDetails


def get_company_details_from_db(cid: str) -> CompanyDetails | None:
    """
    Retrieves detailed information about a specific company from the database.
    :param cid: Company ID
    :return: CompanyDetails instance or None if not found
    """

    return DatabaseManager().read_company_details_db_model_from_cid(cid)
