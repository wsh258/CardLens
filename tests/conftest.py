"""No test contacts the event or any commercial provider."""

import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
import pytest

TMP = tempfile.TemporaryDirectory()
os.environ.update(
    CARDLENS_OFFLINE="1",
    LLM_ENABLED="0",
    MS_INGEST_KEY="",
    LUXOR_ALLOW_RUN="0",
    CARDLENS_DB=str(Path(TMP.name) / "test.sqlite"),
)


@pytest.fixture(autouse=True)
def reference_day(monkeypatch):
    """Pin the snapshot clock only. Report submission timestamps use real time."""
    from app import engine, rates

    class FixtureClock(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2026, 12, 13, 12, tzinfo=timezone.utc).astimezone(tz)

    for module in (engine, rates):
        monkeypatch.setattr(module, "datetime", FixtureClock)
