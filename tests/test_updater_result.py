from datetime import datetime

from app.shared.data.shared_models import UrlsModel, UseCaseModel
from app.shared.data.updater_result import UpdaterResult, UpdaterResultContactModel


def test_has_required_fields_valid() -> None:
    """
    Test that validation function returns correct value when all required fields are present.
    """
    updater_result = __create_valid_updater_result()
    assert updater_result.has_required_fields() == True


def test_has_required_fields_missing_cid() -> None:
    """
    Test that validation function returns False when cid is missing.
    """
    updater_result = __create_valid_updater_result()
    updater_result.cid = ""
    assert updater_result.has_required_fields() == False


def test_has_required_fields_missing_tax_no() -> None:
    """
    Test that validation function returns False when tax number is missing.
    """
    updater_result = __create_valid_updater_result()
    updater_result.tax_no = ""
    assert updater_result.has_required_fields() == False


def test_has_required_fields_missing_name() -> None:
    """
    Test that validation function returns False when name is missing.
    """
    updater_result = __create_valid_updater_result()
    updater_result.name = ""
    assert updater_result.has_required_fields() == False


def test_has_required_fields_missing_urls() -> None:
    """
    Test that validation function returns False when main URL is missing.
    """
    updater_result = __create_valid_updater_result()
    updater_result.urls.main = ""
    assert updater_result.has_required_fields() == False


def test_has_required_fields_missing_description_short() -> None:
    """
    Test that validation function returns False when short description is missing.
    """
    updater_result = __create_valid_updater_result()
    updater_result.description_short = ""
    assert updater_result.has_required_fields() == False


def test_has_required_fields_missing_description_long() -> None:
    """
    Test that validation function returns False when long description is missing.
    """
    updater_result = __create_valid_updater_result()
    updater_result.description_long = ""
    assert updater_result.has_required_fields() == False


def test_has_required_fields_missing_contact_street() -> None:
    """
    Test that validation function returns False when street is missing.
    """
    updater_result = __create_valid_updater_result()
    updater_result.contact.street = ""
    assert updater_result.has_required_fields() == False


def test_has_required_fields_missing_contact_no() -> None:
    """
    Test that validation function returns False when house number is missing.
    """
    updater_result = __create_valid_updater_result()
    updater_result.contact.no = ""
    assert updater_result.has_required_fields() == False


def test_has_required_fields_missing_contact_zip() -> None:
    """
    Test that validation function returns False when zip code is missing.
    """
    updater_result = __create_valid_updater_result()
    updater_result.contact.zip = ""
    assert updater_result.has_required_fields() == False


def test_has_required_fields_missing_contact_city() -> None:
    """
    Test that validation function returns False when city is missing.
    """
    updater_result = __create_valid_updater_result()
    updater_result.contact.city = ""
    assert updater_result.has_required_fields() == False


def test_has_required_fields_missing_last_update() -> None:
    """
    Test that validation function returns False when last update is missing.
    """
    updater_result = __create_valid_updater_result()
    updater_result.last_update = None  # type: ignore
    assert updater_result.has_required_fields() == False


def __create_valid_updater_result() -> UpdaterResult:
    """
    Create valid UpdaterResult for testing used for tests.
    """
    return UpdaterResult(
        cid="bc9e9a42-1a9e-45ff-8978-d50e64ed6693",
        tax_no="DE123456789",
        urls=UrlsModel(
            main="https://www.example.com/",
            career="https://www.example.com/carrer",
            news="https://www.kupper-it.com/news",
        ),
        logo="",
        name="Example Company AG",
        tags=["Tag 1, Tag 2"],
        description_long="Long description",
        description_short="Short description",
        use_cases=[
            UseCaseModel(
                title="Example UseCase 1",
                description="Example Use Case 1 description",
                references=[],
            ),
            UseCaseModel(
                title="Example Use Case 2",
                description="Example Use Case 2 description",
                references=[],
            ),
        ],
        references=[],
        contact=UpdaterResultContactModel(
            contact_partner="Contact Partner",
            street="Example Street",
            no="123",
            zip="01234",
            city="Example City",
            phone="+49123456789",
            email="info@example.com",
        ),
        last_update=datetime.fromisoformat("2025-07-17T13:03:32"),
        key_facts=[
            "Key Fact 1",
            "Key Fact 2",
        ],
    )
