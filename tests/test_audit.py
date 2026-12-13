"""Synthetic HTML, no network or commercial sandbox."""
import pytest
from scripts import source_audit as audit
from scripts import fee_extract


def test_extract():
    first=fee_extract.fingerprint('<main>Card fee 1.5%</main><script>$999</script>')
    assert first['literals']==1
    assert first==fee_extract.fingerprint('<span>Card fee 1.5%</span>')
    assert fee_extract.fingerprint('<script>fee 1%</script>')=={'state':'manual'}
    r=audit.compare({'test':fee_extract.fingerprint('<body>Card fee 3%</body>')},{'test':first})
    assert r['test']['state']=='changed'
    with pytest.raises(ValueError):fee_extract.check('http://example.invalid/',audit.URLS)


def test_no_budget():
    with pytest.raises(SystemExit):audit.sandbox_scan()
