"""Isolated synthetic submissions and deliberate malformed test inputs."""

from datetime import datetime, timezone
import pytest
from fastapi.testclient import TestClient
from app.main import app, buckets
from app.community import connect
from app.rates import latest
from app import community

client = TestClient(app)


@pytest.mark.parametrize("path", ["/", "/api/health"])
def test_link_checker(path):
    response = client.head(path)
    assert response.status_code == 200 and not response.content


def test_initial_quote(monkeypatch):
    import json
    import re
    from app.catalog import CARDS

    monkeypatch.setitem(
        CARDS["jupiter"], "name", "test </script><script>unsafe</script>"
    )
    page = client.get("/").text
    assert "<script>unsafe" not in page
    seed = json.loads(re.search(r'id="seed">(.*?)</script>', page).group(1))
    assert seed["quote"]["fx"] == seed["catalog"]["fx"]
    same = client.post("/api/compare", json=seed["quote"]["query"]).json()
    assert seed["quote"] == same


@pytest.fixture(autouse=True)
def db(monkeypatch, tmp_path):
    buckets.clear()
    monkeypatch.setenv("CARDLENS_DB", str(tmp_path / "test.db"))
    monkeypatch.setattr(community, "historical", lambda day: latest())


def test_api():
    r = client.get("/")
    assert r.status_code == 200 and "x-frame-options" not in r.headers
    assert "frame-ancestors https://app.merryshipmas.com;" in r.headers["content-security-policy"]
    info = client.get("/api/catalog").json()
    assert "jupiter" in info["cards"] and len(info["currencies"]) == 9
    assert client.get("/api/cards/none").status_code == 404
    assert client.get("/api/cards/cashi").json()["fx"] == "1"
    assert client.get("/api/health").json()["ok"]
    assert client.get("/api/rates").status_code == 200
    r = client.post(
        "/api/compare", json={"amount": "20", "currency": "USD", "cards": ["jupiter"]}
    )
    assert r.status_code == 200 and r.json()["rows"][0]["net"] == "20"


def test_security():
    for path in ("/api/catalog", "/api/health", "/assets/main.js", "/not-found"):
        headers = client.get(path).headers
        assert headers["x-frame-options"] == "DENY"
        assert "frame-ancestors 'none';" in headers["content-security-policy"]
    for path in (
        "/.env",
        "/assets/../.env",
        "/assets/%2e%2e/data/cards.json",
        "/.git/config",
        "/api/admin",
        "/docs",
    ):
        assert client.get(path).status_code == 404
    assert client.post("/api/feedback", data={"note": "bad form"}).status_code == 415
    assert (
        client.post(
            "/api/feedback",
            headers={"sec-fetch-site": "cross-site"},
            json={"note": "fake post"},
        ).status_code
        == 403
    )
    assert client.post("/api/feedback", json={"note": "a" * 8300}).status_code == 413
    for v in [
        "cvv 999",
        "1234 1234 1234 1234",
        "seed phrase example",
        "<script>",
        "https://example.org",
        "fake@example.test",
    ]:
        buckets.clear()
        r = client.post("/api/feedback", json={"note": v})
        assert r.status_code == 422 and v not in r.text


def test_limits():
    assert (
        client.post("/api/feedback", json={"note": "synthetic test"}).status_code == 202
    )
    assert (
        client.post("/api/feedback", json={"note": "synthetic test"}).status_code == 409
    )
    for _ in range(2):
        client.post("/api/feedback", json={})
    assert client.post("/api/feedback", json={}).status_code == 429


def test_advisor_api():
    r = client.post(
        "/api/advise", json={"text": "Compare 100 USD on Jupiter and Cashi"}
    )
    assert r.json()["estimate"]["best"] == ["cashi", "jupiter", "jupiter-dcs"]
    assert client.post("/api/advise", json={"text": "CVC 000"}).status_code == 422
    assert (
        client.post("/api/compare", json={"amount": 10, "rate": 1}).status_code == 422
    )


def test_observations():
    sample = {
        "amount": "100",
        "currency": "USD",
        "at": datetime.now(timezone.utc).isoformat(),
        "charged": "101.25",
        "source": "USD",
        "card": "cashi",
        "consent": True,
        "note": "Synthetic test",
        "cashback": 1,
    }
    assert (
        client.post("/api/reports", json={**sample, "consent": False}).status_code
        == 422
    )
    res = client.post("/api/reports", json=sample)
    assert res.status_code == 202
    data = res.json()["observation"]
    assert "at" not in data and data["loss"] == "1.25" and data["netLoss"] == "0.25"
    assert client.get("/api/reports").json() == []
    assert client.post("/api/reports", json=sample).status_code == 409
    with connect() as db:
        db.execute("UPDATE submissions SET status='approved' WHERE kind='report'")
    assert client.get("/api/reports").json() == [data]
