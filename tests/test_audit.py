"""Synthetic HTML, no network or commercial sandbox."""
import pytest
from scripts import source_audit as audit


def test_extract():
    first=audit.fingerprint('<main>Card fee 1.5%</main><script>$999</script>')
    assert first['literals']==1
    assert first==audit.fingerprint('<span>Card fee 1.5%</span>')
    assert audit.fingerprint('<script>fee 1%</script>')=={'state':'manual'}
    r=audit.compare({'test':audit.fingerprint('<body>Card fee 3%</body>')},{'test':first})
    assert r['test']['state']=='changed'
    with pytest.raises(ValueError):audit.check('http://example.invalid/')


def test_no_budget():
    with pytest.raises(SystemExit):audit.sandbox_scan()
