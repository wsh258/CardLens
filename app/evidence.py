"""Read only the last scheduled monitor's public, per-source status."""

from datetime import datetime, timezone
import json
import os
from pathlib import Path

from .catalog import CARDS, DATA

STATES = ("observed", "changed", "manual", "unavailable", "pending")
URLS = tuple(sorted({url for card in CARDS.values() for url in card["sources"]}))


def latest_check():
    db = Path(os.getenv("CARDLENS_DB", DATA.parent / ".local/community.sqlite"))
    path = Path(os.getenv("CARDLENS_AUDIT", db.with_name("audit.json")))
    try:
        with path.open("rb") as f:
            raw = f.read(256_001)
        if len(raw) > 256_000:
            return None
        payload = json.loads(raw)
        at = datetime.fromisoformat(payload["at"])
        if at.tzinfo is None:
            return None
        at = at.astimezone(timezone.utc)
        age = (datetime.now(timezone.utc) - at).total_seconds()
        source, rows = payload["runner"], payload["sources"]
        if (
            source not in ("server", "luxor")
            or not isinstance(rows, dict)
            or age < -300
        ):
            return None
        # Keep the issuer URLs in the curated catalog. Never publish raw audit JSON.
        status = {}
        for url in URLS:
            row = rows.get(url)
            state = row.get("state") if isinstance(row, dict) else None
            status[url] = state if state in STATES else "pending"
        if not any(state != "pending" for state in status.values()):
            return None
        return {
            "at": at.strftime("%Y-%m-%d %H:%M UTC"),
            "stale": age > 36 * 3600,
            "runner": source,
            "counts": {key: list(status.values()).count(key) for key in STATES},
            "cards": {
                key: [status[url] for url in card["sources"]]
                for key, card in CARDS.items()
            },
        }
    except (OSError, ValueError, TypeError, OverflowError, KeyError, RecursionError):
        # A missing or interrupted monitor must never take down the calculator.
        return None
