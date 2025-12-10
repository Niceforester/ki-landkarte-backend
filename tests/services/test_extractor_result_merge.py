from datetime import datetime, timezone
from typing import override

import pytest
from pytest import MonkeyPatch

from app.services.extractor_result_merger import ExtractorResultMerger
from app.services.mongo import DatabaseManager
from app.shared.data.extractor_page import ExtractorPage
from app.shared.data.extractor_result import ExtractorResult


def test_process_extractor_result_new_company(monkeypatch: MonkeyPatch) -> None:
    """Verifies handling of a new company in ExtractorResultMerger.process_extractor_result.

    Ensures that a new ExtractorResult is inserted and returned unchanged.
    """

    # --- Arrange ---
    new_page = ExtractorPage(
        url="https://example.com/about",
        date=datetime(2025, 10, 21, 17, 0, tzinfo=timezone.utc),
        content="About us content",
    )
    result = ExtractorResult(
        cid="cid-123",
        tax_no="DE123456789",
        pages=[new_page],
    )

    inserted: dict[str, ExtractorResult] = {}

    class DummyDB(DatabaseManager):
        @override
        def __new__(cls) -> "DummyDB":
            return object.__new__(cls)

        @override
        def __init__(self) -> None:
            pass

        @override
        def read_extractor_db_result_from_cid(self, cid: str) -> None:
            assert cid == "cid-123"

        @override
        def insert_extractor_db_result(
            self, res: ExtractorResult
        ) -> tuple[bool, str | None]:
            inserted["res"] = res
            return True, None

        @override
        def update_extractor_db_result(
            self, res: ExtractorResult
        ) -> tuple[bool, str | None]:
            pytest.fail(
                "update_extractor_db_result should not be called for new company"
            )
            return False, None

    db = DummyDB()

    # --- Act ---
    ref_id, changed = ExtractorResultMerger.process_extractor_result(db, result)

    # --- Assert ---
    assert changed is True
    assert ref_id is None

    assert "res" in inserted
    processed = inserted["res"]
    assert processed is result
    assert processed.cid == "cid-123"
    assert len(processed.pages) == 1
    assert processed.pages[0].url == "https://example.com/about"
    assert processed.pages[0].content == "About us content"


def test_process_extractor_result_existing_company() -> None:
    """Verifies merging behavior for an existing company in ExtractorResultMerger.process_extractor_result."""

    # --- Arrange ---
    existing_page = ExtractorPage(
        url="https://example.com/about",
        date=datetime(2025, 10, 20, 8, 0, tzinfo=timezone.utc),
        content="Old about",
    )
    existing_result = ExtractorResult(
        cid="cid-999",
        tax_no="DE999999999",
        pages=[existing_page],
    )

    incoming_same_url = ExtractorPage(
        url="https://example.com/about",
        date=datetime(2025, 10, 21, 17, 0, tzinfo=timezone.utc),
        content="New part",
    )
    incoming_new_url = ExtractorPage(
        url="https://example.com/contact",
        date=datetime(2025, 10, 21, 17, 30, tzinfo=timezone.utc),
        content="Contact content",
    )
    incoming_result = ExtractorResult(
        cid="cid-999",
        tax_no="DE999999999",
        pages=[incoming_same_url, incoming_new_url],
    )

    updated: dict[str, ExtractorResult] = {}

    class DummyDB(DatabaseManager):
        @override
        def __new__(cls) -> "DummyDB":
            return object.__new__(cls)

        @override
        def __init__(self) -> None:
            pass

        @override
        def read_extractor_db_result_from_cid(self, cid: str) -> ExtractorResult:
            assert cid == "cid-999"
            return existing_result

        @override
        def update_extractor_db_result(
            self, res: ExtractorResult
        ) -> tuple[bool, str | None]:
            updated["res"] = res
            return True, None

        @override
        def insert_extractor_db_result(
            self, res: ExtractorResult
        ) -> tuple[bool, str | None]:
            pytest.fail(
                "insert_extractor_db_result should not be called for existing company"
            )
            return False, None

    db = DummyDB()

    # --- Act ---
    ref_id, changed = ExtractorResultMerger.process_extractor_result(
        db, incoming_result
    )

    # --- Assert ---
    assert changed is True
    assert ref_id is None

    assert "res" in updated
    res = updated["res"]

    # 2 pages total (merged + new)
    assert len(res.pages) == 2

    # Existing URL should have merged content and updated date
    about_page = next(p for p in res.pages if p.url == "https://example.com/about")
    assert "Old about" in about_page.content
    assert "New part" in about_page.content
    assert about_page.date == incoming_same_url.date

    # New URL should have been added unchanged
    contact_page = next(p for p in res.pages if p.url == "https://example.com/contact")
    assert contact_page.content == "Contact content"


def test_process_extractor_result_existing_company_no_content_change() -> None:
    """Verifies that no content change is detected when only the date differs.

    The existing page already contains the same content as the incoming page
    (or the incoming content is fully contained in the existing one), so
    `changed` must be False, but the date should be updated.
    """

    # --- Arrange ---
    existing_page = ExtractorPage(
        url="https://example.com/about",
        date=datetime(2025, 10, 20, 8, 0, tzinfo=timezone.utc),
        content="About us content",
    )
    existing_result = ExtractorResult(
        cid="cid-777",
        tax_no="DE777777777",
        pages=[existing_page],
    )

    incoming_page = ExtractorPage(
        url="https://example.com/about",
        # newer date
        date=datetime(2025, 10, 21, 17, 0, tzinfo=timezone.utc),
        # same content as existing_page.content
        content="About us content",
    )
    incoming_result = ExtractorResult(
        cid="cid-777",
        tax_no="DE777777777",
        pages=[incoming_page],
    )

    updated: dict[str, ExtractorResult] = {}

    class DummyDB(DatabaseManager):
        @override
        def __new__(cls) -> "DummyDB":
            return object.__new__(cls)

        @override
        def __init__(self) -> None:
            pass

        @override
        def read_extractor_db_result_from_cid(self, cid: str) -> ExtractorResult:
            assert cid == "cid-777"
            return existing_result

        @override
        def update_extractor_db_result(
            self, res: ExtractorResult
        ) -> tuple[bool, str | None]:
            updated["res"] = res
            return True, None

        @override
        def insert_extractor_db_result(
            self, res: ExtractorResult
        ) -> tuple[bool, str | None]:
            pytest.fail(
                "insert_extractor_db_result should not be called for existing company"
            )
            return False, None

    db = DummyDB()
    original_date = existing_page.date

    # --- Act ---
    ref_id, changed = ExtractorResultMerger.process_extractor_result(
        db, incoming_result
    )

    # --- Assert ---
    # No content change should be detected
    assert changed is False
    # In this DummyDB setup we don't return a real ref_id
    assert ref_id is None

    assert "res" in updated
    res = updated["res"]

    # Still exactly one page
    assert len(res.pages) == 1
    page = res.pages[0]

    # URL unchanged
    assert page.url == "https://example.com/about"
    # Content unchanged
    assert page.content == "About us content"
    # Date must have been updated to the incoming date
    assert page.date == incoming_page.date
    assert page.date != original_date


def test_process_extractor_result_existing_company_incoming_page_without_content_is_ignored() -> (
    None
):
    """Verifies that an incoming page without content is ignored.

    The existing page keeps its content and date, and `changed` remains False.
    """

    # --- Arrange ---
    existing_page = ExtractorPage(
        url="https://example.com/about",
        date=datetime(2025, 10, 20, 8, 0, tzinfo=timezone.utc),
        content="About us content",
    )
    existing_result = ExtractorResult(
        cid="cid-555",
        tax_no="DE555555555",
        pages=[existing_page],
    )

    incoming_page_without_content = ExtractorPage(
        url="https://example.com/about",
        # newer date
        date=datetime(2025, 10, 21, 17, 0, tzinfo=timezone.utc),
        content="",  # no content
    )
    incoming_result = ExtractorResult(
        cid="cid-555",
        tax_no="DE555555555",
        pages=[incoming_page_without_content],
    )

    updated: dict[str, ExtractorResult] = {}

    class DummyDB(DatabaseManager):
        @override
        def __new__(cls) -> "DummyDB":
            return object.__new__(cls)

        @override
        def __init__(self) -> None:
            pass

        @override
        def read_extractor_db_result_from_cid(self, cid: str) -> ExtractorResult:
            assert cid == "cid-555"
            return existing_result

        @override
        def update_extractor_db_result(
            self, res: ExtractorResult
        ) -> tuple[bool, str | None]:
            updated["res"] = res
            return True, None

        @override
        def insert_extractor_db_result(
            self, res: ExtractorResult
        ) -> tuple[bool, str | None]:
            pytest.fail(
                "insert_extractor_db_result should not be called for existing company"
            )
            return False, None

    db = DummyDB()
    original_date = existing_page.date
    original_content = existing_page.content

    # --- Act ---
    ref_id, changed = ExtractorResultMerger.process_extractor_result(
        db, incoming_result
    )

    # --- Assert ---
    # # No content change should be detected because page was ignored
    assert changed is False
    assert ref_id is None

    assert "res" in updated
    res = updated["res"]

    # Still exactly one page
    assert len(res.pages) == 1
    page = res.pages[0]

    # URL unchanged
    assert page.url == "https://example.com/about"
    # Content unchanged
    assert page.content == original_content
    # Date not update because page was ignored
    assert page.date == original_date
