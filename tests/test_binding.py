"""No account or network required for these Agentverse checks."""

import pytest
from uagents_core.identity import Identity
from scripts import bind_agent

SEED = "synthetic-seed-for-an-offline-test-only"
ADDRESS = Identity.from_seed(SEED, 0).address
URL = "https://example.invalid/api/acp/submit"


def test_publish_keeps_public_endpoint_and_includes_guide(monkeypatch):
    config = {}
    monkeypatch.setattr(
        bind_agent, "register_chat_agent", lambda **kw: config.update(kw) or True
    )
    assert bind_agent.publish("synthetic", SEED, ADDRESS, URL)
    assert config["endpoint"] == URL and config["active"]
    assert not config["track_interactions"]
    assert "Jupiter Rain" in config["readme"]
    assert config["starter_prompts"][0] in config["readme"]
    assert config["metadata"]["is_public"] == "True"
    assert SEED not in str({k: v for k, v in config.items() if k != "credentials"})


@pytest.mark.parametrize(
    "key,address,url",
    [
        ("key", "wrong", URL),
        ("", ADDRESS, URL),
        ("key", ADDRESS, URL.replace("https", "http")),
        ("key", ADDRESS, URL + "?access=value"),
        ("key", ADDRESS, "https://secret@example.invalid/api/acp/submit"),
        ("key", ADDRESS, "https://example.invalid/"),
    ],
)
def test_publish_rejects_mismatch_before_sdk(monkeypatch, key, address, url):
    monkeypatch.setattr(
        bind_agent,
        "register_chat_agent",
        lambda **kw: pytest.fail("unexpected network call"),
    )
    with pytest.raises(ValueError):
        bind_agent.publish(key, SEED, address, url)
