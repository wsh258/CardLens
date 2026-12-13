"""Synthetic HTML, no network or commercial sandbox."""

import pytest
from scripts import source_audit as audit
from scripts import fee_extract


def test_extract():
    first = fee_extract.fingerprint("<main>Card fee 1.5%</main><script>$999</script>")
    assert first["literals"] == 1
    assert first == fee_extract.fingerprint("<span>Card fee 1.5%</span>")
    assert fee_extract.fingerprint("<script>fee 1%</script>") == {"state": "manual"}
    r = audit.compare(
        {"test": fee_extract.fingerprint("<body>Card fee 3%</body>")}, {"test": first}
    )
    assert r["test"]["state"] == "changed"
    with pytest.raises(ValueError):
        fee_extract.check("http://example.invalid/", audit.URLS)


def test_no_budget():
    with pytest.raises(SystemExit):
        audit.sandbox_scan()


def test_sandbox_payload_offline(monkeypatch):
    """Test the packaged scan code against an empty list without starting a sandbox."""
    import luxor_ai
    from types import SimpleNamespace
    from contextlib import nullcontext
    from subprocess import run
    import sys

    def fake_exec(*args, **options):
        assert options["input"].endswith("print(json.dumps(scan(URLS)))")
        return run(
            [sys.executable, "-"],
            text=True,
            input=options["input"],
            capture_output=True,
            check=True,
        )

    monkeypatch.setattr(audit, "URLS", [])
    monkeypatch.setattr(
        luxor_ai.Sandbox,
        "create",
        lambda **kw: nullcontext(SimpleNamespace(exec=fake_exec)),
    )
    monkeypatch.setenv("LUXOR_ALLOW_RUN", "1")
    monkeypatch.setenv("LUXOR_API_KEY", "synthetic")
    assert audit.sandbox_scan() == {}
