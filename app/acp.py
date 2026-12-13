"""Accept signed ACP traffic on one route, never expose the Agent Inspector."""

import os
import time
from collections import OrderedDict

import httpx
from fastapi import HTTPException
from uagents_core.contrib.protocols.chat import ChatAcknowledgement, ChatMessage
from uagents_core.envelope import Envelope

schemas = {m.build_schema_digest(m): m for m in (ChatMessage, ChatAcknowledgement)}
seen = OrderedDict()


def validate(raw: bytes, address: str):
    env = Envelope.model_validate_json(raw)
    if (
        not env.sender.startswith("agent1q")
        or env.target != address
        or not env.verify()
    ):
        raise ValueError("Signature or recipient")
    if env.expires is not None and env.expires < time.time():
        raise ValueError("Expired")
    message = schemas[env.schema_digest].parse_raw(env.decode_payload())
    return env, (
        env.sender,
        env.schema_digest,
        getattr(message, "msg_id", None) or message.acknowledged_msg_id,
    )


async def relay(raw: bytes, address: str):
    try:
        env, key = validate(raw, address)
    except Exception:
        raise HTTPException(400, "Invalid ACP envelope") from None
    now = time.monotonic()
    while seen and next(iter(seen.values())) < now - 300:
        seen.popitem(last=False)
    if key in seen:
        return {}
    if len(seen) >= 2048:
        raise HTTPException(429)
    seen[key] = now
    port = int(os.environ.get("AGENT_PORT", "8101"))
    try:
        async with httpx.AsyncClient(timeout=5, trust_env=False) as client:
            response = await client.post(
                f"http://127.0.0.1:{port}/submit",
                content=env.model_dump_json(),
                headers={"Content-Type": "application/json"},
            )
            response.raise_for_status()
    except httpx.HTTPError:
        seen.pop(key, None)
        raise HTTPException(503, "Agent temporarily unavailable") from None
    return {}
