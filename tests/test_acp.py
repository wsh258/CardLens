"""Synthetic ephemeral signatures. No traffic leaves the test process."""

import time
from datetime import datetime, timezone
from uuid import uuid4

import httpx
import pytest
from fastapi.testclient import TestClient
from uagents_core.contrib.protocols.chat import ChatMessage, TextContent
from uagents_core.envelope import Envelope
from uagents_core.identity import Identity

from app import acp
from app.main import app, buckets


def signed(expiry=60):
    sender = Identity.generate()
    target = Identity.generate().address
    msg = ChatMessage(
        timestamp=datetime.now(timezone.utc),
        msg_id=uuid4(),
        content=[TextContent(type="text", text="Synthetic test")],
    )
    env = Envelope(
        version=1,
        sender=sender.address,
        target=target,
        session=uuid4(),
        expires=int(time.time()) + expiry,
        schema_digest=ChatMessage.build_schema_digest(ChatMessage),
    )
    env.encode_payload(msg.json())
    env.sign(sender)
    return env


def test_signatures():
    env = signed()
    assert (
        acp.validate(env.model_dump_json().encode(), env.target)[0].sender == env.sender
    )
    with pytest.raises(ValueError):
        acp.validate(env.model_dump_json().encode(), "wrong recipient")
    expired = signed(-60)
    with pytest.raises(ValueError):
        acp.validate(expired.model_dump_json().encode(), expired.target)


def test_direct_acp(monkeypatch):
    buckets.clear()
    env = signed()
    calls = []

    async def fake_post(self, url, **kwargs):
        calls.append(url)
        return httpx.Response(200, request=httpx.Request("POST", url))

    async def fake_head(self, url, **kwargs):
        return httpx.Response(200, headers={"x-uagents-status": "ready"})

    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)
    monkeypatch.setattr(httpx.AsyncClient, "head", fake_head)
    monkeypatch.setenv("AGENT_ADDRESS", env.target)
    monkeypatch.setenv("AGENT_PORT", "8101")
    client = TestClient(app)
    path = "/api/acp/submit"
    assert client.head(path).status_code == 200
    body = env.model_dump(mode="json")
    for bad in (
        {},
        {**body, "payload": "AAAA"},
        {**body, "signature": None},
        {**body, "target": "bad"},
    ):
        assert client.post(path, json=bad).status_code == 400
    for _ in range(2):
        assert client.post(path, json=body).status_code == 200
    assert calls == ["http://127.0.0.1:8101/submit"]
    monkeypatch.delenv("AGENT_ADDRESS")
    assert client.post(path, json=body).status_code == 404
