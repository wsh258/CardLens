"""CardLens ACP bridge. No message content, sender IDs or keys in logs."""

from datetime import datetime, timezone
from uuid import uuid4
import argparse, asyncio, os, hmac, re, time
from dotenv import load_dotenv
import httpx
from uagents import Agent, Context, Protocol
import uagents.asgi
from uagents.registration import AlmanacApiRegistrationPolicy
from uagents_core.contrib.protocols.chat import (
    ChatMessage,
    ChatAcknowledgement,
    TextContent,
    chat_protocol_spec,
)
from uagents_core.identity import Identity
from .advisor import advise, sensitive
from .provider import warm_model
from .rates import ROOT, latest

load_dotenv(ROOT / ".env")
_seen = {}
_pending = set()


def profile():
    seed = os.environ.get("AGENT_SEED")
    if not seed or len(seed) < 32:
        raise RuntimeError("Configure a stable, random AGENT_SEED first.")
    return (
        "https://agentverse.ai/agents/details/"
        + Identity.from_seed(seed, 0).address
        + "/profile"
    )


def event_payload(project, key, sender):
    digest = hmac.digest(
        key.encode(), f"{project}:fetch:{sender}".encode(), "sha256"
    ).hex()
    return {
        "project_id": project,
        "channel": "fetch",
        "hashed_person_id": "u_" + digest[:24],
    }


async def ping(sender):
    project = os.getenv("MS_PROJECT_ID")
    key = os.getenv("MS_INGEST_KEY")
    if not (project and key and sender):
        return
    body = event_payload(project, key, sender)
    try:
        async with httpx.AsyncClient(timeout=3, follow_redirects=False) as client:
            await client.post(
                "https://app.merryshipmas.com/api/v1/public/users",
                json=body,
                headers={"X-MS-Ingest-Key": key},
            )
    except httpx.HTTPError:
        pass


def specialist(text):
    result = advise(text)
    return "CardLens\n" + result["message"] + "\n\n" + "\n".join(result["sources"])


def strip_recipient(text, address):
    """Remove only a leading ASI:One routing mention for this agent."""
    aliases = ["@cardlens"]
    if address:
        aliases.append("@" + address)
    for alias in aliases:
        match = re.match(re.escape(alias) + r"(?=\s|$)", text, re.I | re.ASCII)
        if match:
            return text[match.end() :].strip()
    return text


async def receive(ctx, sender, msg, *, real=False, worker=specialist, deadline=15):
    await ctx.send(
        sender,
        ChatAcknowledgement(
            timestamp=datetime.now(timezone.utc), acknowledged_msg_id=msg.msg_id
        ),
    )
    text = " ".join(c.text for c in msg.content if isinstance(c, TextContent)).strip()
    if not text:
        return
    address = getattr(getattr(ctx, "agent", None), "address", None)
    text = strip_recipient(text, address or os.getenv("AGENT_ADDRESS"))
    if not text or sensitive(text) or len(text) > 360:
        reply = "CardLens · Please send only the purchase, currency and card names. No private data."
    else:
        tag = hmac.digest(
            os.getenv("AGENT_SEED", "").encode(), sender.encode(), "sha256"
        )
        now = time.monotonic()
        if real and _seen.get(tag, 0) > now - 2:
            reply = "CardLens · Please wait a couple of seconds before retrying."
        else:
            if real:
                if len(_seen) > 1000:
                    _seen.clear()
                _seen[tag] = now
                if os.getenv("MS_TELEMETRY") == "1":
                    task = asyncio.create_task(ping(sender))
                    _pending.add(task)
                    task.add_done_callback(_pending.discard)
            try:
                reply = await asyncio.wait_for(
                    asyncio.to_thread(worker, text), deadline
                )
            except TimeoutError:
                reply = "CardLens · The lookup timed out. Please retry with one amount and currency."
            except Exception:
                reply = "CardLens · Could not compare. Try “12000 JPY on Jupiter vs Bybit EU”."
    await ctx.send(
        sender,
        ChatMessage(
            timestamp=datetime.now(timezone.utc),
            msg_id=uuid4(),
            content=[TextContent(type="text", text=reply)],
        ),
    )


def create_agent():
    profile()
    # Only the signed submit path is available through the web application.
    uagents.asgi.HOST = "127.0.0.1"
    endpoint = os.getenv("AGENT_ENDPOINT") or None
    if endpoint and not endpoint.startswith("https://"):
        raise ValueError("Use an HTTPS agent endpoint")
    agent = Agent(
        name="CardLens",
        port=int(os.getenv("AGENT_PORT", "8101")),
        seed=os.environ["AGENT_SEED"],
        endpoint=endpoint,
        mailbox=not endpoint,
        registration_policy=AlmanacApiRegistrationPolicy(),
        enable_agent_inspector=not endpoint,
        readme_path=str(ROOT / "docs/AGENT.md"),
        description="Compare a purchase across crypto cards with daily fiat FX, exact fee arithmetic and issuer links.",
        report_events=False,
        store_message_history=False,
    )
    protocol = Protocol(spec=chat_protocol_spec)

    @protocol.on_message(ChatMessage)
    async def on_message(ctx: Context, sender: str, msg: ChatMessage):
        await receive(ctx, sender, msg, real=True)

    @protocol.on_message(ChatAcknowledgement)
    async def on_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
        return

    agent.include(protocol, publish_manifest=True)
    return agent


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--profile", action="store_true")
    p.add_argument("--local-test")
    a = p.parse_args()
    if a.local_test:
        print(specialist(a.local_test))
    elif a.profile:
        print(profile())
    else:
        latest()
        warm_model()
        create_agent().run()
