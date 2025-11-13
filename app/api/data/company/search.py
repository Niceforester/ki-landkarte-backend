import logging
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
        logging.info("Fetched %d companies from database", len(company_models))

        for company in company_models:
            company_dump = company.model_dump()
            all_companies.companies.append(CompanyOverviewDBModel(**company_dump))

        if not tags:
            logging.info(
                "No tags provided; returning all %d companies",
                len(all_companies.companies),
            )
            return all_companies

        filtered = [
            company
            for company in all_companies.companies
            if any(tag in company.tags for tag in tags)
        ]
        logging.info(
            "Filtered companies by tags %s: %d match(es) found", tags, len(filtered)
        )

        return CompaniesOverviewUASModel(companies=filtered)

    except Exception as e:
        logging.error("Error during company search - Database not reachable: %s", e)
        raise HTTPException(status_code=500, detail="Error: Database not reachable.")


def id_by_tax_no(tax_no: str) -> str | None:
    """
    Helper function to query the database for a company document by tax number.

    Args:
        tax_no (str): The tax number to search for.

    Returns:
        cid of company or None if company is not found.
    """
    logging.info("Received request to resolve company id by tax_no=%s", tax_no)

    db = DatabaseManager()
    result = db.read_extractor_db_result_from_tax_no(tax_no)

    if result is None:
        logging.warning("No company found for tax_no=%s", tax_no)
        return None

    logging.info("Found company for tax_no=%s with cid=%s", tax_no, result.cid)
    return result.cid
