"""Public reference data only. Never send purchase details to a rates provider."""

from datetime import date, datetime, timezone, timedelta
from decimal import Decimal as D
from functools import lru_cache
from pathlib import Path
import json
import os
from threading import Lock, Thread
from time import monotonic

import httpx

ROOT = Path(__file__).resolve().parents[1]
CCY = ("USD", "CNY", "JPY", "GBP", "EUR", "HKD", "SGD", "PHP", "MXN")
FEED = "https://api.frankfurter.dev/v1/"
QUERY = "?base=USD&symbols=CNY,EUR,HKD,GBP,SGD,JPY,MXN,PHP"
_lock = Lock()
_prev = None
_refresh = 0


def parse(raw, kind, target=None):
    data = json.loads(raw, parse_float=D)
    day = date.fromisoformat(data["date"])
    if (
        data["base"] != "USD"
        or data.get("amount", 1) != 1
        or day > (target or datetime.now(timezone.utc).date())
    ):
        raise ValueError("Invalid reference date or base")
    quotes = {k: D(str(data["rates"][k])) for k in CCY[1:]}
    if any(not v.is_finite() or not D("0.0001") < v < 100000 for v in quotes.values()):
        raise ValueError("Invalid rate")
    return dict(
        date=day.isoformat(),
        source=FEED + day.isoformat() + QUERY,
        mode=kind,
        rates={"USD": D(1), **quotes},
    )


def _refresh_daily():
    global _prev, _refresh
    try:
        r = httpx.get(FEED + "latest" + QUERY, timeout=4)
        r.raise_for_status()
        fresh = parse(r.content, "daily")
    except (httpx.HTTPError, KeyError, TypeError, ValueError, ArithmeticError):
        fresh = None
    with _lock:
        if fresh and fresh["date"] >= _prev["date"]:
            _prev = fresh
            _refresh = monotonic() + 3600
        else:
            _prev = {
                **_prev,
                "mode": "cached" if _prev["mode"] != "snapshot" else "snapshot",
            }
            _refresh = monotonic() + 120


def latest():
    """Return the last validated quote immediately. Refresh outside the request."""
    global _prev, _refresh
    with _lock:
        if _prev is None:
            _prev = parse((ROOT / "data/rates.json").read_text(), "snapshot")
        if monotonic() >= _refresh and os.getenv("CARDLENS_OFFLINE") != "1":
            _refresh = monotonic() + 60
            Thread(target=_refresh_daily, daemon=True, name="cardlens-fx").start()
        return {
            **_prev,
            "stale": (
                datetime.now(timezone.utc).date() - date.fromisoformat(_prev["date"])
            ).days
            > 5,
        }


@lru_cache(maxsize=128)
def historical(day):
    if not isinstance(day, date) or day > datetime.now(timezone.utc).date():
        raise ValueError("Invalid date")
    r = httpx.get(FEED + day.isoformat() + QUERY, timeout=4)
    r.raise_for_status()
    out = parse(r.content, "historical", day)
    if day - date.fromisoformat(out["date"]) > timedelta(days=5):
        raise ValueError("Outdated data")
    return out


def convert(value, from_ccy, to_ccy, fx):
    return (
        value
        if from_ccy == to_ccy
        else value * fx["rates"][to_ccy] / fx["rates"][from_ccy]
    )
