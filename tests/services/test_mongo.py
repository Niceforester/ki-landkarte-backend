import random
from datetime import datetime

import mongomock
from fastapi.testclient import TestClient

from app.main_das import app
from app.services.mongo import DatabaseManager, remove_dollars_from_params
from app.shared.data.company_db_model import CompanyDBModel, ContactDBModel
from app.shared.data.company_overview_db_model import CompanyOverviewDBModel, Location
from app.shared.data.extractor_page import ExtractorPage
from app.shared.data.extractor_result import ExtractorResult
from app.shared.data.shared_models import (
    CoordinatesModel,
    ReferenceModel,
    UrlsModel,
    UseCaseModel,
)

db = DatabaseManager()
client = TestClient(app)

mock_company_db_model = CompanyDBModel(
    cid="company_001",
    tax_no="123456789",
    urls=UrlsModel(
        main="https://company.com",
        career="https://company.com/careers",
        news="https://company.com/news",
    ),
    logo="https://company.com/logo.png",
    name="Example Corp",
    tags=["IT", "AI"],
    description_long="A detailed description of the company, including its mission, vision, and products.",
    description_short="Short desc",
    use_cases=[
        UseCaseModel(
            title="Use Case 1",
            description="How the company uses AI to automate workflows.",
            references=[ReferenceModel(url="https://ref.com", company_name="RefCo")],
        )
    ],
    references=[ReferenceModel(url="https://ref-main.com", company_name="MainRef")],
    contact=ContactDBModel(
        contact_partner="John Doe",
        street="Main St",
        no="42",
        zip="12345",
        city="Leipzig",
        phone="+49 123 4567890",
        email="contact@example.com",
        coordinates=CoordinatesModel(lat=51.3397, lon=12.3731),
    ),
    last_update=datetime.utcnow(),
    key_facts=["Founded 2020", "100+ employees"],
)
mock_extractor_result = ExtractorResult(
    cid="result_001",
    tax_no="123456789",
    pages=[
        ExtractorPage(
            url="https://example.com/page1",
            date=datetime(2024, 1, 1, 12, 0, 0),
            content="<html><body>Sample page content here...</body></html>",
        )
    ],
)

mock_company_overview = CompanyOverviewDBModel(
    cid="overview_001",
    logo="https://company.com/logo.png",
    name="Example Corp",
    description="Innovative tech company.",
    location=Location(
        street="Main St",
        no="42",
        zip="12345",
        city="Leipzig",
        coordinates=CoordinatesModel(lat=51.3397, lon=12.3731),
    ),
    tags=["AI", "Automation"],
)


class TestMongo:
    def setup_method(self) -> None:
        """
        Set up mongomock before each test
        """

        mock_client = mongomock.MongoClient()
        mock_db = mock_client["mydb"]

        self.db = DatabaseManager()

        assert self.db._instance is not None

        self.db._instance.mydb = mock_db

        self.db.insert_company_db_model(mock_company_db_model)
        self.db.insert_extractor_db_result(mock_extractor_result)
        self.db.insert_company_overview_db_model(mock_company_overview)

    def test_connection(self) -> None:
        """
        Testing the mongodb connection

        """
        assert db._instance is not None, "Connection to mongo failed"

    def test_read_all_from_collection(self) -> None:
        """
        Testing mongodb read all from collection
        """
        result = db.read_all_company_overview_db_model()
        assert isinstance(result, list), "Not a list"
        assert isinstance(result[0], CompanyOverviewDBModel), (
            "Not a CompanyOverviewModel"
        )

    def test_read_from_cid(self) -> None:
        """
        Testing mongodb read from cid
        """
        result = db.read_company_db_model_from_cid("company_001")
        assert isinstance(result, CompanyDBModel), "Not a CompanyDBModel"
        assert result.cid == "company_001", "Wrong CID"

    def test_read_from_tax_no(self) -> None:
        """
        Testing mongodb read from tax no
        """
        result = db.read_extractor_db_result_from_tax_no("123456789")
        assert isinstance(result, ExtractorResult), "Not a ExtractorResult"
        assert result.tax_no == "123456789", "Wrong tax no"

    def test_insert(self) -> None:
        """
        Testing mongodb insert into collection
        """
        test_company_db = db.read_company_db_model_from_cid("company_001")
        assert test_company_db is not None, "Update failed"
        rand = random.randint(10, 9999)
        test_company_db.cid = "company_" + str(rand)
        success, _ = db.insert_company_db_model(test_company_db)
        assert success is True, "Insert failed"
        result = db.read_company_db_model_from_cid("company_" + str(rand))
        assert isinstance(result, CompanyDBModel), "Not a CompanyModel"
        assert result.cid == "company_" + str(rand), "Wrong cid"

    def test_delete(self) -> None:
        """
        Testing mongodb delete from CompanyDBModel
        """
        test_company_db = db.read_company_db_model_from_cid("company_001")
        assert test_company_db is not None, "Update failed"
        test_company_db.cid = "company_0022"
        success, _ = db.insert_company_db_model(test_company_db)
        assert success is True, "Insert failed"
        db.delete_company_db_model(test_company_db.cid)
        assert db.read_company_db_model_from_cid(test_company_db.cid) is None, (
            "Delete failed"
        )

    def test_update(self) -> None:
        """
        Testing mongodb update from CompanyDBModel
        """
        db.insert_company_db_model(mock_company_db_model)
        test_company_db = db.read_company_db_model_from_cid("company_001")
        assert test_company_db is not None, "Update failed"
        test_company_db.cid = "company_69"
        success, _ = db.update_company_db_model(test_company_db)
        assert success is True, "Update failed"
        assert db.read_company_db_model_from_cid(test_company_db.cid) is not None, (
            "Read failed"
        )

    def test_sanitizes_dollar_in_cid(self) -> None:
        """
        Ensures '$' is removed from DBM parameters (cid) before querying.
        """
        result = db.read_company_db_model_from_cid("compa$ny_001")
        assert isinstance(result, CompanyDBModel), "Not a CompanyDBModel"
        assert result.cid == "company_001", "Wrong CID after sanitizing"

    def test_sanitizes_dollar_in_search_query(self) -> None:
        """
        Ensures '$' is removed from DBM parameters (search_query) before querying.
        """
        results = db.read_company_db_model_search("Exa$mple")
        assert isinstance(results, list), "Not a list"
        assert len(results) >= 1, "Expected at least one search result"
        assert isinstance(results[0], CompanyDBModel), "Not a CompanyDBModel"
        assert results[0].cid == "company_001", "Wrong result after sanitizing"

    def test_sanitizes_dollar_in_tax_no(self) -> None:
        """
        Ensures '$' is removed from DBM parameters (tax_no) before querying.
        """
        result = db.read_extractor_db_result_from_tax_no("123$456789")
        assert isinstance(result, ExtractorResult), "Not a ExtractorResult"
        assert result.tax_no == "123456789", "Wrong tax no after sanitizing"

    def test_sanitizes_dollar_on_insert_nested_fields(self) -> None:
        """
        Ensures '$' is removed from nested string fields during insert.
        """
        company_with_dollars = mock_company_db_model.model_copy(deep=True)
        company_with_dollars.cid = "company_999"
        company_with_dollars.name = "Exa$mple Corp"
        company_with_dollars.references[0].company_name = "Mai$nRef"
        company_with_dollars.contact.email = "con$tact@example.com"

        success, _ = db.insert_company_db_model(company_with_dollars)
        assert success is True, "Insert failed"

        stored = db.read_company_db_model_from_cid("company_999")
        assert stored is not None, "Inserted company not found"
        assert "$" not in stored.name, "Dollar not removed from name"
        assert "$" not in stored.references[0].company_name, (
            "Dollar not removed from nested reference"
        )
        assert "$" not in stored.contact.email, "Dollar not removed from nested contact"

    def test_sanitizes_dollar_on_update(self) -> None:
        """
        Ensures '$' is removed during update path (delete + insert).
        """
        company = db.read_company_db_model_from_cid("company_001")
        assert company is not None, "Company not found for update test"

        company.description_short = "Shor$t desc"
        success, _ = db.update_company_db_model(company)
        assert success is True, "Update failed"

        updated = db.read_company_db_model_from_cid("company_001")
        assert updated is not None, "Updated company not found"
        assert "$" not in updated.description_short, "Dollar not removed on update"

    def test_remove_dollars_from_params_removes_dict_keys_recursively(self) -> None:
        """
        Ensures helper removes '$' from dict keys and nested structures (important for Mongo operator-style injection).
        """
        payload = {
            "$or": [
                {"na$me": {"$ne": "x"}},
                {"desc$ription": {"$regex": "a$b", "$options": "i"}},
            ],
            "plain$": "va$lue",
        }

        sanitized = remove_dollars_from_params(payload)

        # top-level key
        assert "$or" not in sanitized, "Dollar not removed from top-level dict key"
        assert "or" in sanitized, "Sanitized top-level dict key missing"

        # nested keys
        assert "name" in sanitized["or"][0], "Dollar not removed from nested dict key"
        assert "description" in sanitized["or"][1], (
            "Dollar not removed from nested dict key"
        )

        # operator keys should be stripped too
        assert "ne" in sanitized["or"][0]["name"], (
            "Dollar not removed from nested operator key"
        )
        assert "regex" in sanitized["or"][1]["description"], (
            "Dollar not removed from nested operator key"
        )
        assert "options" in sanitized["or"][1]["description"], (
            "Dollar not removed from nested operator key"
        )

        # values
        assert sanitized["plain"] == "value", "Dollar not removed from string value"
        assert sanitized["or"][1]["description"]["regex"] == "ab", (
            "Dollar not removed from nested string value"
        )
