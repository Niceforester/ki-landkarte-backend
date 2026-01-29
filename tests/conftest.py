from __future__ import annotations

from typing import Any

import pytest

from app.main_uas import app


@pytest.fixture(autouse=True)
def _reset_rate_limiter_storage() -> None:
    """Reset SlowAPI counters so tests don't influence each other."""
    limiter: Any = app.state.limiter
    storage: Any = getattr(limiter, "_storage", None) or getattr(
        limiter, "storage", None
    )
    if storage is not None and hasattr(storage, "reset"):
        storage.reset()
