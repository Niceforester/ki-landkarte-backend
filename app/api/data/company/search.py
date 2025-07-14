from typing import List


from app.services.mongo import DatabaseManager
from app.shared.data.company_overview_db_model import (
    CompaniesOverviewUASModel,
    CompanyOverviewDBModel,
    Location,
)

from app.shared.data.shared_models import CoordinatesModel


def search_companies(tags: List[str]) -> CompaniesOverviewUASModel:
    """
    Searching for companies with given filters

    :param tags: list of given filters
    :return: CompaniesOverview: a list of companies under the given filters
    """
    db_manager = DatabaseManager()
    all_companies = CompaniesOverviewUASModel(companies=[])
    tags = [tag.strip() for tag in tags if tag.strip() != ""]
    try:
        company_models = db_manager.read_all_company_overview_db_model()
        if not company_models:
            raise ValueError("no data found")

        for company in company_models:
            company_dump = company.model_dump()

            all_companies.companies.append(CompanyOverviewDBModel(**company_dump))
    except Exception:
        all_companies = CompaniesOverviewUASModel(
            companies=[
                CompanyOverviewDBModel(
                    cid="1",
                    logo="https://example.com/logo1.png",
                    name="KI GmbH",
                    description="Ein innovatives KI-Unternehmen",
                    location=Location(
                        street="Musterstraße",
                        no="1",
                        zip="12345",
                        city="Leipzig",
                        coordinates=CoordinatesModel(lat=51.3336335, lon=12.3934552),
                    ),
                    tags=["KI"],
                ),
                CompanyOverviewDBModel(
                    cid="2",
                    logo="https://example.com/logo2.png",
                    name="IT GmbH",
                    description="Ein innovatives IT-Unternehmen",
                    location=Location(
                        street="Musterstraße",
                        no="2",
                        zip="12345",
                        city="Leipzig",
                        coordinates=CoordinatesModel(lat=51.357626, lon=12.389944),
                    ),
                    tags=["KI", "Leipzig"],
                ),
                CompanyOverviewDBModel(
                    cid="3",
                    logo="https://example.com/logo3.png",
                    name="ClusterIT GmbH",
                    description="Cluster-Systemhaus",
                    location=Location(
                        street="Infrastrukturweg",
                        no="3",
                        zip="54321",
                        city="Dresden",
                        coordinates=CoordinatesModel(lat=51.366831, lon=12.470244),
                    ),
                    tags=["ClusterIT"],
                ),
            ]
        )

    if not tags:
        return all_companies

    filtered = [
        company
        for company in all_companies.companies
        if any(tag in company.tags for tag in tags)
    ]

    return CompaniesOverviewUASModel(companies=filtered)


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
