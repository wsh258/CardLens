"""Synthetic FX and purchases for arithmetic tests only."""

from decimal import Decimal as D
from datetime import date
import pytest
from pydantic import ValidationError
from app.engine import Spend, compare_cards, offers_today, get_card_rewards
from app.rates import CCY, parse
from app.catalog import CARDS, FIELDS

FX = {
    "date": "2026-12-13",
    "mode": "test",
    "rates": dict(
        zip(CCY, map(D, ["1", "7", "150", "0.8", "0.9", "8", "1.3", "50", "20"]))
    ),
}


def cost(key, amount="100", cc="USD", **kwargs):
    return compare_cards(Spend(amount=amount, currency=cc, cards=[key], **kwargs), FX)[
        "rows"
    ][0]


@pytest.mark.parametrize(
    "key,amount,cc,args,net",
    [
        ("jupiter", "100", "USD", {}, "100"),
        ("jupiter", "700", "CNY", {}, "101"),
        ("jupiter-dcs", "15000", "JPY", {}, "101.8"),
        ("krak", "80", "GBP", {}, "100"),
        ("krak-uk", "80", "GBP", {"source": "EUR"}, "90"),
        ("krak", "100", "USD", {"source": "HKD"}, "800"),
        ("pulsar", "800", "HKD", {}, "101"),
        ("pulsar-eur", "90", "EUR", {}, "100"),
        ("pulsar", "130", "SGD", {}, "101"),
        ("pulsar", "5000", "PHP", {}, "101"),
        ("bybit", "2000", "MXN", {}, "100.5"),
        ("bybit", "90", "EUR", {}, "100"),
        ("plasma", "700", "CNY", {}, "102"),
        ("plasma", "100", "USD", {"rewards": True, "previous": 450}, "99.45"),
        ("plasma", "100", "USD", {"new": True, "plasma_activation": "balance"}, "100"),
        ("plasma", "100", "USD", {"new": True, "plasma_activation": "fee"}, "110"),
        ("kast", "100", "USD", {"new": True, "kast_issuance": "2"}, "102"),
        ("kast", "100", "USD", {"new": True, "kast_issuance": "0"}, "100"),
        ("plasma", "700", "CNY", {"quote_fx": "1.2"}, "101.2"),
        ("kast", "175", "CNY", {"quote_fx": 1}, "25.25"),
        ("kast", "168", "CNY", {"quote_fx": 1}, "24.34"),
        ("kast", "24", "USD", {}, "24"),
        ("kast", "100", "USD", {"previous": 1950, "rewards": True}, "99.25"),
        ("kast", "100", "USD", {"previous": 2000, "rewards": True}, "100"),
        ("kast", "100", "USD", {"monthly": 1000, "tier": "premium"}, "108.33333333"),
        (
            "kast",
            "100",
            "USD",
            {"monthly": 50, "tier": "private", "rewards": True},
            "930.33333333",
        ),
        ("ethena", "0.99", "USD", {"rewards": True}, "0.99"),
        ("ethena", "1", "USD", {"rewards": True}, "0.96"),
        ("ethena", "100", "USD", {"rewards": True, "previous": 2450}, "97.5"),
        ("ethena", "100", "USD", {"rewards": True, "previous": 3975}, "99.75"),
        ("ethena", "5000", "USD", {"rewards": True}, "4885"),
        ("ethena", "100", "USD", {"rewards": True, "mcc": "7995"}, "100"),
        ("cashi", "100", "USD", {"new": True}, "105"),
        ("cashi", "100", "USD", {"new": True, "welcome": True}, "100"),
        ("cashi", "2", "USD", {"new": True, "welcome": True}, "5"),
        (
            "cashi",
            "100",
            "USD",
            {"scene": "shop", "rewards": True, "previous": 450},
            "99",
        ),
        ("cashi", "2001", "USD", {"scene": "travel", "rewards": True}, "2001"),
        ("cashi", "100", "USD", {"scene": "travel", "rewards": True}, "99"),
        ("infini", "700", "CNY", {}, "103"),
        ("infini-pro", "700", "CNY", {}, "101"),
        ("infini", "50", "USD", {"new": True, "rewards": True}, "49.25"),
        ("infini-pro", "100", "USD", {"rewards": True}, "98.5"),
        (
            "infini",
            "20",
            "USD",
            {"scene": "ai", "ai_direct": True, "rewards": True},
            "14",
        ),
        (
            "infini",
            "20",
            "USD",
            {"scene": "ai", "ai_direct": True, "rewards": True, "ai_used": 9},
            "19",
        ),
        (
            "infini",
            "100",
            "USD",
            {"scene": "ai", "ai_direct": True, "rewards": True},
            "90",
        ),
        (
            "cashi",
            "20",
            "USD",
            {"scene": "ai", "ai_direct": True, "rewards": True},
            "19.4",
        ),
        ("bybit", "100", "USD", {"rewards": True}, "99.5"),
        ("jupiter", "100", "USD", {"rewards": True, "previous": 4950}, "99"),
        ("jupiter-dcs", "100", "USD", {"rewards": True, "previous": 5000}, "100"),
        ("jupiter-dcs", "100", "USD", {"funding": "USDC", "gas": "0.03"}, "100.03"),
        ("solid", "700", "CNY", {"new": True}, "101.5"),
        ("solid", "100", "USD", {"rewards": True, "previous": 450}, "98"),
        ("solid", "1000", "USD", {"rewards": True}, "980"),
        ("solid", "3.5", "CNY", {}, "0.5"),
        ("jupiter", "3", "USD", {"funding": "USDC", "gas": "0.02"}, "3.02"),
        ("kast", "100", "USD", {"funding": "USDT", "chain": "Tron", "gas": 1}, "101"),
        (
            "jupiter",
            "700",
            "CNY",
            {"funding": "quoted", "topup_pct": 2, "conversion_pct": 1, "gas": "0.1"},
            "104.1502",
        ),
        ("jupiter", "0.0001", "USD", {}, "0.0001"),
        ("jupiter", "0.1", "USD", {"source": "CNY"}, "0.7"),
    ],
)
def test_exact(key, amount, cc, args, net):
    row = cost(key, amount, cc, **args)
    assert row["net"] == net and row["rank"] == 1


@pytest.mark.parametrize(
    "key,args,code",
    [
        ("kast", {"cc": "JPY"}, "fx"),
        ("ethena", {"cc": "CNY"}, "fx"),
        ("infini", {"scene": "ai", "rewards": True}, "billing"),
        ("infini-pro", {"scene": "ai", "ai_direct": True}, "unsupportedAI"),
        ("jupiter-dcs", {"funding": "USDT", "gas": "0.05"}, "dcsSwap"),
        ("jupiter", {"new": True}, "opening"),
        ("plasma", {"new": True}, "opening"),
        ("kast", {"new": True}, "opening"),
        ("wirex", {}, "account"),
        ("startale", {}, "ceilings"),
        ("cashi", {"rewards": True, "scene": "ai"}, "billing"),
        ("jupiter", {"funding": "USDC"}, "gas"),
        ("jupiter", {"funding": "USDC", "gas": 0, "chain": "Ethereum"}, "route"),
        ("jupiter", {"amount": 2, "funding": "USDT", "gas": 0}, "minimum"),
        ("kast", {"funding": "USDC", "gas": "1", "chain": "Tron"}, "route"),
        ("bybit", {"amount": 20000}, "limit"),
        ("cashi", {"previous": 19950}, "limit"),
    ],
)
def test_missing(key, args, code):
    r = cost(key, **args)
    assert r["rank"] is None and r["net"] is None and code in r["missing"]


@pytest.mark.parametrize(
    "kwargs",
    [
        {"amount": 0},
        {"amount": -1},
        {"amount": "NaN"},
        {"amount": "1e109"},
        {"currency": "AAA"},
        {"source": "EUR", "funding": "USDC"},
        {"cards": ["x"]},
        {"monthly": 0},
        {"quote_fx": 1},
        {"funding": "quoted"},
        {"gas": -1},
        {"ai_direct": True, "scene": "daily"},
        {"ai_used": 11},
        {"amount": "Infinity"},
    ],
)
def test_bad(kwargs):
    with pytest.raises(ValidationError):
        Spend(**{"amount": 1, **kwargs})


def test_ties_and_welcome():
    res = compare_cards(Spend(amount=5, cards=["cashi", "krak", "krak", "jupiter"]), FX)
    assert len(res["best"]) == 3
    assert cost("cashi", 2, new=True, welcome=True)["ongoing"] == "2"
    assert cost("cashi", 2, new=True, welcome=True)["welcome"] == "2"
    assert cost("cashi", 2, welcome=True)["welcome"] == "0"


def test_terms():
    assert (
        len({c["name"] for c in CARDS.values() if c["confidence"] == "schedule"}) >= 8
    )
    for key, c in CARDS.items():
        assert c["id"] == key and set(FIELDS) <= set(c)
        assert all(
            url.startswith("https://") and "?" not in url.split("://")[0]
            for url in c["sources"]
        )
        assert c["type"] == "official" and date.fromisoformat(c["checked"])
    assert offers_today(date(2027, 1, 1))[1]["status"] == "expired"
    assert get_card_rewards("kast", "shop", D(10), D(1999), "standard") == D("0.015")


def test_stale_and_bad_data():
    assert not compare_cards(Spend(amount=2, currency="JPY"), {**FX, "stale": True})[
        "best"
    ]
    with pytest.raises((KeyError, ValueError)):
        parse('{"date":"2026-01-01","base":"USD","rates":{}}', "test")


def test_latest_infini_terms_are_automatic():
    for key in ("infini", "infini-pro"):
        automatic = cost(key, "700", "CNY")
        assert automatic == cost(key, "700", "CNY", infini_confirm=True)
        assert not automatic["missing"] and not automatic["flags"]
        assert CARDS[key]["foreign"] == "0"
        assert "conflict" not in CARDS[key]


def test_solid_effective_date(monkeypatch):
    from datetime import datetime, timezone
    from app import engine

    class SwitchDay(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2026, 12, 26, tzinfo=timezone.utc).astimezone(tz)

    monkeypatch.setattr(engine, "datetime", SwitchDay)
    assert cost("solid", "800", rewards=True)["cashback"] == "15"
    assert cost("solid", "800", rewards=True, previous=450)["cashback"] == "6"
    assert cost("solid", "800", rewards=True, previous=500)["cashback"] == "5"


def test_card_artwork_provenance():
    import hashlib
    import json
    from pathlib import Path

    root = Path(__file__).resolve().parents[1] / "web" / "cards"
    credits = json.loads((root / "credits.json").read_text(encoding="utf8"))
    assert {x["art"]["file"] for x in CARDS.values()} == {
        x["file"] for x in credits.values()
    }
    assert CARDS["infini"]["art"]["file"] != CARDS["infini-pro"]["art"]["file"]
    for entry in credits.values():
        asset = root / entry["file"]
        assert asset.parent == root and asset.suffix in {".webp", ".png", ".svg"}
        assert hashlib.sha256(asset.read_bytes()).hexdigest() == entry["sha256"]
        assert entry["page"].startswith("https://") and entry["original"].startswith(
            "https://"
        )
        assert entry["label"] and entry["credit"]
