"""One-shot Agentverse binding for an existing self-hosted CardLens identity."""

from getpass import getpass
import logging
import os
from pathlib import Path
import sys
from urllib.parse import urlsplit

from uagents_core.identity import Identity
from uagents_core.utils.registration import (
    RegistrationRequestCredentials,
    register_chat_agent,
)

GUIDE = Path(__file__).resolve().parents[1] / "docs" / "AGENT.md"
PROMPTS = [
    "Compare 12000 JPY on Jupiter Rain, Bybit EU and Plasma One.",
    "Compare 20 USD for a ChatGPT subscription with rewards.",
    "每月消费 500 美元，KAST 会员值得吗？",
]


def publish(key, seed, address, endpoint):
    if len(seed) < 32 or Identity.from_seed(seed, 0).address != address:
        raise ValueError("The configured seed and public address must match.")
    target = urlsplit(endpoint)
    if (
        target.scheme != "https"
        or not target.hostname
        or target.username is not None
        or target.query
        or target.fragment
        or target.path != "/api/acp/submit"
    ):
        raise ValueError("Provide the public HTTPS ACP endpoint.")
    if not key or any(c.isspace() for c in key):
        raise ValueError("Missing or invalid Agentverse credential.")
    return register_chat_agent(
        name="CardLens",
        endpoint=endpoint,
        active=True,
        credentials=RegistrationRequestCredentials(
            agentverse_api_key=key, agent_seed_phrase=seed
        ),
        track_interactions=False,
        description="Compare crypto card fees for travel and subscriptions with daily FX, itemized costs and issuer sources. Ask in English or Chinese.",
        readme=GUIDE.read_text("utf8"),
        starter_prompts=PROMPTS,
        metadata={"is_public": "True", "tags": ["innovationlab", "hackathon"]},
    )


def main():
    # The setup credential never belongs in the long-running services.
    logging.disable(logging.CRITICAL)
    key = os.environ.pop("AGENTVERSE_KEY", None)
    if not key:
        key = (
            getpass("Agentverse key: ")
            if sys.stdin.isatty()
            else sys.stdin.readline().strip()
        )
    try:
        ok = publish(
            key,
            os.environ["AGENT_SEED"],
            os.environ["AGENT_ADDRESS"],
            os.environ["AGENT_ENDPOINT"],
        )
    except Exception as exc:
        response = getattr(getattr(exc, "from_exc", None), "response", None)
        code = getattr(response, "status_code", None)
        raise SystemExit(
            f"Binding failed ({type(exc).__name__}, HTTP {code}). Check identity, endpoint and permissions."
        ) from None
    if not ok:
        raise SystemExit("Agentverse did not acknowledge registration.")
    print(
        "Agentverse confirmed registration and activation for",
        os.environ["AGENT_ADDRESS"],
    )


if __name__ == "__main__":
    main()
