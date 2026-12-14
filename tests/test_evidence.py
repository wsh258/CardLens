import json
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import pytest
from app.evidence import latest_check, URLS
from app.catalog import CARDS
from app.engine import compare_cards, Spend


def test_safe_projection(tmp_path, monkeypatch):
    source = CARDS["jupiter"]["sources"][0]
    path = tmp_path / "audit.json"
    monkeypatch.setenv("CARDLENS_AUDIT", str(path))
    assert latest_check() is None
    data = {
        "at": (datetime.now(timezone.utc) - timedelta(days=2)).isoformat(),
        "runner": "server",
        "sources": {
            source: {"state": "changed", "digest": "private-internal"},
            CARDS["jupiter"]["sources"][1]: {
                "state": "<script>private-internal</script>"
            },
            "https://example.invalid/private-internal": {"state": "observed"},
        },
    }
    path.write_text(json.dumps(data))
    before = compare_cards(Spend(amount="12000", currency="JPY"))
    snapshot = latest_check()
    assert "private-internal" not in json.dumps(snapshot)
    assert snapshot["cards"]["jupiter"][:2] == ["changed", "pending"]
    assert snapshot["counts"]["changed"] == 1
    assert sum(snapshot["counts"].values()) == len(URLS)
    assert snapshot["stale"]
    assert before == compare_cards(Spend(amount="12000", currency="JPY"))
    data["runner"] = "luxor"
    path.write_text(json.dumps(data))
    assert latest_check()["runner"] == "luxor"


@pytest.mark.parametrize(
    "body", ["null", "[]", "{", "{}", '{"at":"bad"}', "x" * 256001]
)
def test_bad_audit_is_optional(tmp_path, monkeypatch, body):
    path = tmp_path / "audit.json"
    monkeypatch.setenv("CARDLENS_AUDIT", str(path))
    path.write_text(body)
    assert latest_check() is None


def test_exact_net_matches_order():
    rows = compare_cards(Spend(amount="12000", currency="JPY"))["rows"]
    values = [Decimal(r["exactNet"]) for r in rows if r["rank"]]
    assert values and sorted(values) == values
    for row in rows:
        if row["rank"]:
            assert row["rank"] == 1 + sum(v < Decimal(row["exactNet"]) for v in values)
        else:
            assert row["exactNet"] is None
