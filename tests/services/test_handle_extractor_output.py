import json
import types
from datetime import datetime, timezone
from unittest.mock import AsyncMock

import pytest
from zoneinfo import ZoneInfo

from app.services.rabbitmq import (
    handle_extractor_output,
    Queues,
)
from app.shared.data.extractor_result import ExtractorResult
from app.shared.data.extractor_page import ExtractorPage

GERMANY_TZ = ZoneInfo("Europe/Berlin")


@pytest.mark.asyncio
async def test_handle_extractor_output_new_company(monkeypatch):
    """Verifies handling of a new company in handle_extractor_output.

    Ensures that a new ExtractorResult is inserted, forwarded to the updater queue,
    and not updated as an existing record.

    Args:
        monkeypatch: Pytest fixture used to replace DatabaseManager and publish_message.

    Returns:
        None

    Raises:
        AssertionError: If insert/update/publish behavior deviates from expectations.
    """

    # --- Arrange ---
    # Result containing one page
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

    # Body as it would come from the queue (JSON)
    body = result.model_dump_json()

    # Mock DatabaseManager methods
    class DummyDB:
        def read_extractor_db_result_from_cid(self, cid: str):
            assert cid == "cid-123"
            return None  # → new company

        def insert_extractor_db_result(self, res: ExtractorResult):
            # Ensure the correct object is passed
            assert isinstance(res, ExtractorResult)
            assert res.cid == "cid-123"
            return True

        def update_extractor_db_result(self, res: ExtractorResult):
            pytest.fail(
                "update_extractor_db_result should not be called for new company"
            )

    monkeypatch.setattr("app.services.rabbitmq.DatabaseManager", lambda: DummyDB())

    # Mock publish_message
    publish_mock = AsyncMock()  # <-- awaitable
    monkeypatch.setattr("app.services.rabbitmq.publish_message", publish_mock)

    # --- Act ---
    await handle_extractor_output(body)

    # --- Assert ---
    # publish_message should be called exactly once
    assert publish_mock.call_count == 1
    queue_arg, msg_arg = publish_mock.call_args.args
    assert queue_arg == Queues.UPDATER_INPUT.value
    # msg_arg is a JSON string; perform a minimal validation
    parsed = json.loads(msg_arg)
    assert parsed["cid"] == "cid-123"
    assert parsed["pages"][0]["url"] == "https://example.com/about"


@pytest.mark.asyncio
async def test_handle_extractor_output_existing_company(monkeypatch):
    """Verifies merging behavior for an existing company in handle_extractor_output.

    Confirms that content for existing URLs is appended, dates are updated to the current
    German timezone, new URLs are added, the DB is updated, and the merged result is published.

    Args:
        monkeypatch: Pytest fixture used to patch time, DatabaseManager, and publish_message.

    Returns:
        None

    Raises:
        AssertionError: If merging, date updating, DB interactions, or publishing are incorrect.
    """

    # --- Arrange ---
    fixed_now = datetime(2025, 10, 21, 19, 43, 42, 537335, tzinfo=GERMANY_TZ)

    # Patch 'datetime.now' in the module where it's used: extractor_result_merger
    from app.services import extractor_result_merger as merger_module

    monkeypatch.setattr(
        merger_module,
        "datetime",
        types.SimpleNamespace(now=lambda tz=None: fixed_now),
    )

    # Existing page in the database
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

    # Incoming result: one existing URL + one new URL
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
    body = incoming_result.model_dump_json()

    # Mock DatabaseManager methods
    updated_captured = {}

    class DummyDB:
        def read_extractor_db_result_from_cid(self, cid: str):
            assert cid == "cid-999"
            return existing_result

        def update_extractor_db_result(self, res: ExtractorResult):
            # Capture updated object for assertions
            updated_captured["res"] = res
            return True

        def insert_extractor_db_result(self, res: ExtractorResult):
            pytest.fail(
                "insert_extractor_db_result should not be called for existing company"
            )

    monkeypatch.setattr("app.services.rabbitmq.DatabaseManager", lambda: DummyDB())

    # Mock publish_message
    publish_mock = AsyncMock()  # <-- awaitable
    monkeypatch.setattr("app.services.rabbitmq.publish_message", publish_mock)

    # --- Act ---
    await handle_extractor_output(body)

    # --- Assert ---
    # update_extractor_db_result should have been called
    assert "res" in updated_captured
    updated = updated_captured["res"]

    # There should now be 2 pages: existing one updated + new one added
    assert len(updated.pages) == 2

    # Check existing URL
    about_page = next(p for p in updated.pages if p.url == "https://example.com/about")
    assert "Old about" in about_page.content
    assert "New part" in about_page.content
    # Date should be equal to the fixed_now timestamp
    assert about_page.date == fixed_now
    assert about_page.date.tzinfo is not None
    assert about_page.date.tzname() in ("CEST", "CET")

    # Check new URL
    contact_page = next(
        p for p in updated.pages if p.url == "https://example.com/contact"
    )
    assert contact_page.content == "Contact content"

    # publish_message should have been called once with the updated result
    assert publish_mock.call_count == 1
    queue_arg, msg_arg = publish_mock.call_args.args
    assert queue_arg == Queues.UPDATER_INPUT.value
    parsed = json.loads(msg_arg)
    assert parsed["cid"] == "cid-999"
    urls = {p["url"] for p in parsed["pages"]}
    assert "https://example.com/about" in urls
    assert "https://example.com/contact" in urls
