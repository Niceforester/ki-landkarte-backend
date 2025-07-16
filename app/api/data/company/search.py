from typing import List

from fastapi import HTTPException

from app.services.mongo import DatabaseManager
from app.shared.data.company_overview_db_model import (
    CompaniesOverviewUASModel,
    CompanyOverviewDBModel,
)


def search_companies(tags: List[str]) -> CompaniesOverviewUASModel:
    """
    Searching for companies with given filters

    :param tags: list of given filters
    :return: CompaniesOverview: a list of companies under the given filters
    """
    try:
        db_manager = DatabaseManager()
        all_companies = CompaniesOverviewUASModel(companies=[])
        tags = [tag.strip() for tag in tags if tag.strip() != ""]

        company_models: list[CompanyOverviewDBModel] = (
            db_manager.read_all_company_overview_db_model()
        )

        for company in company_models:
            company_dump = company.model_dump()

            all_companies.companies.append(CompanyOverviewDBModel(**company_dump))

        if not tags:
            return all_companies

        filtered = [
            company
            for company in all_companies.companies
            if any(tag in company.tags for tag in tags)
        ]

        return CompaniesOverviewUASModel(companies=filtered)

    except Exception:
        raise HTTPException(status_code=500, detail="Error: Database not reachable.")


def id_by_tax_no(tax_no: str) -> str | None:
    """
    Helper function to query the database for a company document by tax number.

    Args:
        tax_no (str): The tax number to search for.

    Returns:
        cid of company or None if company is not found.
    """

    db = DatabaseManager()
    result = db.read_extractor_db_result_from_tax_no(tax_no)

    if result is None:
        return None

    return result.cid
