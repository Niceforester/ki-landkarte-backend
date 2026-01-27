import logging
from typing import List

from fastapi import HTTPException
from starlette import status

from app.services.mongo import DatabaseManager
from app.shared.data.company_db_model import CompanyDBModel
from app.shared.data.company_overview_db_model import (
    CompaniesOverviewUASModel,
    CompanyOverviewDBModel,
    Location,
)


def search_companies(tags: List[str], q: str) -> CompaniesOverviewUASModel:
    """
    Searching for companies with given filters
    :param tags: list of given filters
    :param q: search query
    :return: CompaniesOverview: a list of companies under the given filters
    """
    try:
        db_manager = DatabaseManager()
        query_filtered_company_overviews: List[CompanyOverviewDBModel] = []
        tags = [tag.strip() for tag in tags if tag.strip() != ""]

        logging.info("Searching for companies with given search term %s", q)
        query_searched_company_db_models = db_manager.read_company_db_model_search(q)
        query_filtered_company_overviews += company_db_model_to_company_overviews(
            query_searched_company_db_models
        )

        logging.info(
            "Fetched %d companies from database", len(query_filtered_company_overviews)
        )

        query_filtered_companies_overview = CompaniesOverviewUASModel(
            companies=query_filtered_company_overviews
        )

        if not tags:
            logging.info(
                "No tags provided; returning %d companies searched companies",
                len(query_filtered_company_overviews),
            )

            return query_filtered_companies_overview

        tag_filtered_companies_overview = [
            company
            for company in query_filtered_companies_overview.companies
            if all(tag in company.tags for tag in tags)
        ]
        logging.info(
            "Filtered companies by tags %s: %d match(es) found",
            tags,
            len(tag_filtered_companies_overview),
        )

        return CompaniesOverviewUASModel(companies=tag_filtered_companies_overview)

    except Exception as e:
        logging.error("Error during company search - Database not reachable: %s", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database access failed",
        )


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


def company_db_model_to_company_overviews(
    company_db_models: List[CompanyDBModel],
) -> List[CompanyOverviewDBModel]:
    """
    Convert company DB models to company overviews
    Args:
        company_db_models: list of company DB models

    Returns: List of CompanyOverviewDBModels

    """

    company_overviews: List[CompanyOverviewDBModel] = []
    for company_db_model in company_db_models:
        company_overviews.append(
            CompanyOverviewDBModel(
                cid=company_db_model.cid,
                logo=company_db_model.logo,
                name=company_db_model.name,
                description=company_db_model.description_short,
                location=Location(
                    street=company_db_model.contact.street,
                    no=company_db_model.contact.no,
                    zip=company_db_model.contact.zip,
                    city=company_db_model.contact.city,
                    coordinates=company_db_model.contact.coordinates,
                ),
                tags=company_db_model.tags,
            )
        )
    return company_overviews
