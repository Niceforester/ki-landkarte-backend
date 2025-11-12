import types
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import pytest

from app.services.extractor_result_merger import ExtractorResultMerger
from app.shared.data.extractor_result import ExtractorResult
from app.shared.data.extractor_page import ExtractorPage


GERMANY_TZ = ZoneInfo("Europe/Berlin")


def test_process_extractor_result_new_company(monkeypatch):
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

    inserted = {}

    class DummyDB:
        def read_extractor_db_result_from_cid(self, cid: str):
            assert cid == "cid-123"
            return None

        def insert_extractor_db_result(self, res: ExtractorResult):
            inserted["res"] = res
            return True

        def update_extractor_db_result(self, res: ExtractorResult):
            pytest.fail(
                "update_extractor_db_result should not be called for new company"
            )

    db = DummyDB()

    # --- Act ---
    processed = ExtractorResultMerger.process_extractor_result(db, result)

    # --- Assert ---
    assert processed is inserted["res"]
    assert processed.cid == "cid-123"
    assert len(processed.pages) == 1
    assert processed.pages[0].url == "https://example.com/about"
    assert processed.pages[0].content == "About us content"


def test_process_extractor_result_existing_company(monkeypatch):
    """Verifies merging behavior for an existing company in ExtractorResultMerger.process_extractor_result."""

    # --- Arrange ---
    fixed_now = datetime(2025, 10, 21, 19, 43, 42, tzinfo=GERMANY_TZ)

    # Patch datetime.now in ExtractorResultMerger
    monkeypatch.setattr(
        "app.services.extractor_result_merger.datetime",
        types.SimpleNamespace(now=lambda tz=None: fixed_now),
    )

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

    updated = {}

    class DummyDB:
        def read_extractor_db_result_from_cid(self, cid: str):
            assert cid == "cid-999"
            return existing_result

        def update_extractor_db_result(self, res: ExtractorResult):
            updated["res"] = res
            return True

        def insert_extractor_db_result(self, res: ExtractorResult):
            pytest.fail(
                "insert_extractor_db_result should not be called for existing company"
            )

    db = DummyDB()

    # --- Act ---
    _merged = ExtractorResultMerger.process_extractor_result(db, incoming_result)

    # --- Assert ---
    assert "res" in updated
    res = updated["res"]

    # 2 pages total (merged + new)
    assert len(res.pages) == 2

    # Existing URL should have merged content and updated date
    about_page = next(p for p in res.pages if p.url == "https://example.com/about")
    assert "Old about" in about_page.content
    assert "New part" in about_page.content
    assert about_page.date == fixed_now

    # New URL should have been added unchanged
    contact_page = next(p for p in res.pages if p.url == "https://example.com/contact")
    assert contact_page.content == "Contact content"
