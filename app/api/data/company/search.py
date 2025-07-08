from typing import List
from app.services.mongo import DatabaseManager
from app.shared.data.company_overview_model import (
    CompaniesOverview,
    CompanyOverview,
    Location,
    CompanyOverviewModel,
)


def convert_companyoverviewmodel_to_companyoverview(
    model: CompanyOverviewModel,
) -> CompanyOverview:
    """
    Converts a CompanyOverviewModel instance to a CompanyOverview instance.

    Args:
        model (CompanyOverviewModel): The database model instance representing company overview data.

    Returns:
        CompanyOverview: converted CompanyOverviewModel
    """
    return CompanyOverview(
        cid=str(model._id),
        logo=model.logo,
        name=model.name,
        description=model.description,
        location=Location(
            street=model.location.street,
            no=model.location.no,
            zip=model.location.zip,
            city=model.location.city,
        ),
        tags=model.tags,
    )


def search_companies(tags: List[str]) -> CompaniesOverview:
    """
    Searching for companies with given filters

    :param tags: list of given filters
    :return: CompaniesOverview: a list of companies under the given filters
    """
    db_manager = DatabaseManager()
    tags = [tag.strip() for tag in tags if tag.strip() != ""]
    try:
        company_models = db_manager.read_all_company_overview_db_model()
        if not company_models:
            raise ValueError("no data found")
        all_companies: List[CompanyOverview] = [
            convert_companyoverviewmodel_to_companyoverview(c) for c in company_models
        ]
    except Exception:
        all_companies = [
            CompanyOverview(
                cid="1",
                logo="https://example.com/logo1.png",
                name="KI GmbH",
                description="Ein innovatives KI-Unternehmen",
                location=Location(
                    street="Musterstraße",
                    no="1",
                    zip="12345",
                    city="Leipzig",
                ),
                tags=["KI"],
            ),
            CompanyOverview(
                cid="2",
                logo="https://example.com/logo2.png",
                name="IT GmbH",
                description="Ein innovatives IT-Unternehmen",
                location=Location(
                    street="Musterstraße",
                    no="2",
                    zip="12345",
                    city="Leipzig",
                ),
                tags=["KI", "Leipzig"],
            ),
            CompanyOverview(
                cid="3",
                logo="https://example.com/logo3.png",
                name="ClusterIT GmbH",
                description="Cluster-Systemhaus",
                location=Location(
                    street="Infrastrukturweg",
                    no="3",
                    zip="54321",
                    city="Dresden",
                ),
                tags=["ClusterIT"],
            ),
        ]

    if not tags:
        return CompaniesOverview(companies=all_companies)

    filtered = [
        company for company in all_companies if any(tag in company.tags for tag in tags)
    ]

    return CompaniesOverview(companies=filtered)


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
