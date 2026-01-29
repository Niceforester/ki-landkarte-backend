from datetime import datetime

import mongomock

from app.api.data.company.search import search_companies
from app.services.mongo import DatabaseManager
from app.shared.data.company_db_model import CompanyDBModel, ContactDBModel, UrlsModel
from app.shared.data.shared_models import CoordinatesModel

# -------------------------- FACTORIES --------------------------


def create_ai_enterprise_company() -> CompanyDBModel:
    """AI-focused company for testing."""
    return CompanyDBModel(
        cid="company_ai",
        tax_no="123456789",
        urls=UrlsModel(main="url", career="url", news="url"),
        logo="logo",
        name="Deep AI Solutions GmbH",
        tags=["KI", "AI", "Machine Learning"],
        description_short="Enterprise AI solutions",
        description_long="End-to-end ML platforms for enterprises.",
        use_cases=[],
        references=[],
        contact=ContactDBModel(
            contact_partner="Alice AI",
            street="AI Street",
            no="1",
            zip="10115",
            city="Berlin",
            phone="",
            email="",
            coordinates=CoordinatesModel(lat=52.52, lon=13.405),
        ),
        last_update=datetime.utcnow(),
        key_facts=["ISO 9001 certified"],
    )


def create_generic_company() -> CompanyDBModel:
    """Generic company for broad search query."""
    return CompanyDBModel(
        cid="company_generic",
        tax_no="987654321",
        urls=UrlsModel(main="url", career="url", news="url"),
        logo="logo",
        name="Solutions GmbH",
        tags=["Consulting"],
        description_short="Business solutions",
        description_long="We offer various business solutions.",
        use_cases=[],
        references=[],
        contact=ContactDBModel(
            contact_partner="Bob Consultant",
            street="Business Street",
            no="42",
            zip="20095",
            city="Hamburg",
            phone="",
            email="",
            coordinates=CoordinatesModel(lat=53.551, lon=9.993),
        ),
        last_update=datetime.utcnow(),
        key_facts=[],
    )


def create_contact_company() -> CompanyDBModel:
    """Company with searchable contact fields."""
    return CompanyDBModel(
        cid="company_contact",
        tax_no="555555555",
        urls=UrlsModel(main="url", career="url", news="url"),
        logo="logo",
        name="Urban Mobility Labs",
        tags=["Mobility", "Smart City"],
        description_short="Smart urban mobility",
        description_long="Innovative mobility solutions for cities.",
        use_cases=[],
        references=[],
        contact=ContactDBModel(
            contact_partner="Julia Meier",
            street="Hafenstraße",
            no="7A",
            zip="20457",
            city="Hamburg",
            phone="+49 40 123456",
            email="contact@urban-mobility.de",
            coordinates=CoordinatesModel(lat=53.546, lon=9.966),
        ),
        last_update=datetime.utcnow(),
        key_facts=[],
    )


# -------------------------- TEST CLASS --------------------------


class TestSearchCompaniesMongo:
    """Integration-style tests for `search_companies` using mongomock."""

    def setup_method(self) -> None:
        """Setup in-memory MongoDB with multiple test companies."""
        mock_client = mongomock.MongoClient()
        mock_db = mock_client["mydb"]

        self.db = DatabaseManager()
        assert self.db._instance is not None
        self.db._instance.mydb = mock_db

        # Insert multiple test companies
        for company in [
            create_ai_enterprise_company(),
            create_generic_company(),
            create_contact_company(),
        ]:
            self.db.insert_company_db_model(company)

    # -------------------------- TESTS --------------------------

    def test_search_no_filters(self) -> None:
        """All companies should be returned if no filters are applied."""
        result = search_companies([], "")
        assert len(result.companies) == 3
        cids = [c.cid for c in result.companies]
        assert set(cids) == {"company_ai", "company_generic", "company_contact"}

    def test_search_by_name(self) -> None:
        """Text search filters across multiple fields (name, description, etc.)."""
        result = search_companies([], "solutions")
        # All three companies contain "solutions" in either name or description
        assert len(result.companies) == 3
        cids = [c.cid for c in result.companies]
        assert set(cids) == {"company_ai", "company_generic", "company_contact"}

    def test_search_by_tag(self) -> None:
        """Tag filtering returns only companies with that tag."""
        result = search_companies(["KI"], "")
        assert len(result.companies) == 1
        assert result.companies[0].cid == "company_ai"

    def test_search_by_tag_and_query(self) -> None:
        """Combination of tag filter and query works correctly."""
        result = search_companies(["KI"], "solutions")
        assert len(result.companies) == 1
        assert result.companies[0].cid == "company_ai"

    def test_search_contact_partner(self) -> None:
        """Search can match contact_partner fields."""
        result = search_companies([], "meier")
        assert len(result.companies) == 1
        assert result.companies[0].cid == "company_contact"

    def test_search_no_results(self) -> None:
        """Query with no matching companies returns empty list."""
        result = search_companies([], "nonexistent")
        assert len(result.companies) == 0

    def test_search_tag_no_match(self) -> None:
        """Tag filter with no matches returns empty list."""
        result = search_companies(["Finance"], "")
        assert len(result.companies) == 0
