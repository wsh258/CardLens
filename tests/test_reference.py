"""Scope and regression checks for the comparison sheet. No personal card data."""

from decimal import Decimal as D
from hashlib import sha256

import pytest

from app.advisor import advise, search_cards, parse_intent
from app.catalog import CARDS
from app.engine import Spend, compare_cards
from app.rates import CCY

FX = {
    "date": "2026-12-15",
    "mode": "test",
    "source": "test",
    "rates": dict(
        zip(CCY, map(D, ["1", "7", "150", "0.8", "0.9", "8", "1.3", "50", "20"]))
    ),
}


def quote(key, amount=100, currency="USD", **kwargs):
    return compare_cards(
        Spend(cards=[key], amount=amount, currency=currency, **kwargs), FX
    )["rows"][0]


def test_mapping():
    assert len(CARDS) == 34
    assert len({c["art"]["file"] for c in CARDS.values()}) == 31
    refs = {r["row"]: r for c in CARDS.values() for r in c["references"]}
    assert set(refs) == set(range(1, 32))
    assert refs[8]["editions"] == refs[9]["editions"] == ["krak", "krak-uk"]
    assert refs[29]["editions"] == ["jupiter", "jupiter-dcs"]
    for r in refs.values():
        assert all(len(r[k]) == 2 for k in ("usd", "cnyJpy", "eurGbp"))
        assert all(r in CARDS[k]["references"] for k in r["editions"])
    assert not CARDS["startale"]["references"]
    result = compare_cards(Spend(amount=100, cards=list(CARDS)), FX)
    assert len(result["rows"]) == len(CARDS)


@pytest.mark.parametrize(
    "prompt,expected",
    [
        ("BIN 454924", {"etherfi", "kast"}),
        ("45492406", {"kast"}),
        ("BIN 454905", {"jupiter"}),
        ("卡段493724", {"infini-pro"}),
        ("537389", {"wirex"}),
        ("Gate AI Elite", {"gate-ai"}),
        ("Gate Visa", {"gate-visa"}),
        ("Bybit 国际", {"bybit-intl"}),
        ("Bybit EU", {"bybit"}),
        ("Bitget Wallet", {"bitget-wallet"}),
        ("Bitget Visa", {"bitget-visa"}),
        ("PayFun", {"payfun-glow", "payfun-obsidian"}),
        ("黑曜", {"payfun-obsidian"}),
        ("乐享", {"roogoo"}),
        ("Kraken UK", {"krak-uk"}),
        ("ether.fi", {"etherfi"}),
    ],
)
def test_names_and_bins(prompt, expected):
    assert set(search_cards(prompt)) == expected


@pytest.mark.parametrize(
    "prompt,want",
    [
        ("100 USD in Tokyo", "USD"),
        ("在东京消费 100 美元", "USD"),
        ("€10 in Japan", "EUR"),
        ("Bybit Australia 500 CNY in the UK", "CNY"),
        ("500 JPY in London", "JPY"),
        ("100 USDT", None),
    ],
)
def test_explicit_currency_overrides_geography(prompt, want):
    assert parse_intent(prompt)["currency"] == want


def test_public_prefix_lookup_is_not_a_price():
    ans = advise("BIN 45492406", fx=FX)
    assert ans["plan"]["amount"] is None and ans["estimate"] is None
    assert "KAST" in ans["message"] and "ether.fi" not in ans["message"]
    assert parse_intent("120000 JPY on Bybit EU")["amount"] == "120000"
    assert not search_cards("120000 JPY")
    with pytest.raises(ValueError):
        advise("BIN " + "0" * 16, fx=FX)


@pytest.mark.parametrize(
    "key,net",
    [
        ("bybit-intl", "102"),
        ("bitget-visa", "101.9"),
        ("gate-ai", "101.5"),
        ("roogoo", "102.6"),
        ("lava", "100"),
        ("etherfi", "100.5"),
    ],
)
def test_balance_pricing(key, net):
    assert quote(key, 700, "CNY")["net"] == net


def test_fixed_fee_and_paused_issuance():
    assert quote("biyapay", 5)["net"] == "5.5"
    assert quote("biyapay", 5, source="CNY")["parts"]["purchase"] == "3.5"
    for key in ("biyapay", "bitget-visa"):
        first = quote(key, 5, new=True)
        assert first["rank"] is None and "paused" in first["missing"]
        assert first["parts"]["opening"] is None


def test_etherfi_shared_reward_counter(monkeypatch):
    from app import engine
    from datetime import datetime, timezone

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2026, 12, 15, tzinfo=timezone.utc).astimezone(tz)

    monkeypatch.setattr(engine, "datetime", Clock)
    assert quote("etherfi", 90, "EUR", rewards=True, previous=750)["net"] == "98"
    assert quote("etherfi", 100, rewards=True, previous=2990)["cashback"] == "0.55"
    assert quote("etherfi", 90, "EUR", rewards=True, previous=1500)["cashback"] == "0.1"
    assert quote("etherfi", 100, new=True)["rank"] is None
    assert quote("etherfi", 100, new=True, etherfi_issuance="10")["net"] == "110"


@pytest.mark.parametrize(
    "key",
    [
        "coca",
        "dtcpay",
        "bitget-wallet",
        "redotpay",
        "kem",
        "elios",
        "payfun-glow",
        "payfun-obsidian",
        "gate-visa",
        "musewallet",
        "hyperbeat",
    ],
)
def test_sheet_never_overrides_unknown_prices(key):
    row = quote(key, new=True, welcome=True, quote_fx=1, currency="CNY")
    assert row["net"] is None and row["missing"] and row["rank"] is None
    assert row["welcome"] == "0"


def test_invitee_and_issuance_charges_are_distinct():
    assert "5 USDs" in advise("RedotPay 新人福利", fx=FX)["message"]
    assert "$1,000" in advise("Jupiter DCS 邀请", fx=FX)["message"]
    assert quote("gate-ai", 25001)["rank"] is None
    assert quote("gate-ai", 10, new=True)["parts"]["deposit"] == "0"
    assert (
        quote(
            "gate-ai", 10, funding="quoted", gas=0, conversion_pct=0, topup_pct="0.9"
        )["net"]
        == "10.09"
    )


@pytest.mark.parametrize("cc", ["USD", "CNY", "JPY", "EUR", "GBP"])
def test_every_sheet_row_stays_visible_in_the_quote(cc):
    result = compare_cards(Spend(amount="100", currency=cc), FX)
    refs = [item for r in result["rows"] for item in r["sheetRates"]]
    assert {v["row"] for v in refs} == set(range(1,32))
    assert all(v["cost"] and v["gain"] for v in refs)
    assert all(v["beforeRewards"] or "Visa+" in v["cost"] for v in refs)


def test_sheet_range_is_separate_from_ranking_and_does_not_double_charge():
    row = quote("payfun-glow", 12000, "JPY")
    assert row["rank"] is None and row["net"] is None
    ref = row["sheetRates"][0]
    assert ref["cost"] == "~1.5%~2.0%" and ref["gain"] == "-1.8%"
    assert list(map(D, ref["beforeRewards"])) == [D("12180"), D("12240")]
    assert quote("payfun-glow",100,"HKD")["sheetRates"] == []
    assert quote("startale", 100, "CNY")["sheetRates"] == []
    assert quote("jupiter", 100,"CNY")["sheetRates"][0]["cost"] == "~1.3%"
    assert quote("jupiter-dcs", 100,"CNY")["sheetRates"][0]["cost"] == "~2.1%"
    assert quote("biyapay", 10,"CNY")["sheetRates"][0]["beforeRewards"] == []
    assert quote("infini", 100,"JPY")["sheetRates"][0]["lowerBound"]
    assert quote("gate-ai", 25001)["sheetRates"][0]["beforeRewards"] == []
    assert quote("gate-ai", 100)["net"] == "100"
    assert D(quote("gate-ai", 100)["sheetRates"][0]["beforeRewards"][0]) == D("100.90")


def test_advisor_displays_rates_when_final_price_needs_a_quote():
    reply = advise("PayFun 流光的汇损是多少", fx=FX)["message"]
    assert "整理表估算" in reply and "~0.5%~1.0%" in reply and "-1.8%" in reply
    reply = advise("PayFun 流光消费 12000 日元", fx=FX)["message"]
    assert "12,180" in reply and "12,240" in reply
    assert "Sheet estimate" in advise("PayFun 100 USD", fx=FX)["message"]


def test_all_217_original_rate_and_reward_cells():
    # SHA-256 of the source CSV projection, in row-number order. No file paths
    # or customer records are needed to catch a changed or omitted value.
    refs = {r["row"]: r for card in CARDS.values() for r in card["references"]}
    data = "\n".join(
        "\t".join([str(i), r["entry"][1], *r["usd"], *r["cnyJpy"], *r["eurGbp"]])
        for i, r in sorted(refs.items())
    )
    assert sha256(data.encode()).hexdigest() == "5491861619d0f90b5b99d87883dc19ee5a917fbbea1d311c0efabdd9f5869efc"
