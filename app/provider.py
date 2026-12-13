"""Constrained model output. The LLM never supplies a price, fee or product."""

from functools import lru_cache
from threading import Lock, Thread
import os, time, json, sqlite3
from datetime import datetime, timezone
from pathlib import Path
import httpx
from .engine import SCENES
from .rates import ROOT

_lock = Lock()
TOOLS = ("compare", "funding", "membership", "offers", "details")
SCHEMA = {
    "type": "object",
    "properties": {
        "task": {"type": "string", "enum": list(TOOLS)},
        "scene": {"type": "string", "enum": list(SCENES)},
    },
    "required": ["task", "scene"],
    "additionalProperties": False,
}
SYSTEM = "Select the right card comparison tool and topic. Output JSON only. For costs choose compare. Use funding for deposit networks, membership for break-even, offers for rewards, details for terms. Use other if no scene matches."


@lru_cache(maxsize=1)
def local(path):
    from llama_cpp import Llama

    return Llama(
        model_path=path,
        n_ctx=1536,
        n_threads=min(os.cpu_count() or 2, 4),
        verbose=False,
        chat_format="chatml",
    )


def reserve():
    limit = max(0, min(100, int(os.environ.get("LLM_DAILY_LIMIT", "0"))))
    if not limit:
        return False
    with sqlite3.connect(
        os.environ.get("CARDLENS_DB", ".local/community.sqlite")
    ) as db:
        day = datetime.now(timezone.utc).date().isoformat()
        db.execute(
            "CREATE TABLE IF NOT EXISTS llm(day TEXT PRIMARY KEY, n INTEGER NOT NULL)"
        )
        db.execute("INSERT OR IGNORE INTO llm VALUES (?,0)", (day,))
        return (
            db.execute(
                "UPDATE llm SET n=n+1 WHERE day=? AND n<?", (day, limit)
            ).rowcount
            == 1
        )


def warm_model():
    """Prime the local model and prompt cache without contacting any provider."""
    path = os.environ.get("LOCAL_GGUF", str(ROOT / ".local/qwen.gguf"))
    if os.getenv("LLM_ENABLED") != "1" or not Path(path).is_file():
        return
    Thread(
        target=classify,
        args=("Compare a purchase",),
        kwargs={"local_only": True},
        daemon=True,
        name="cardlens-gguf-warmup",
    ).start()


def classify(text, *, local_only=False):
    if os.environ.get("LLM_ENABLED") != "1" or not _lock.acquire(blocking=False):
        return None
    try:
        now = time.perf_counter()
        messages = [
            dict(role="system", content=SYSTEM),
            dict(role="user", content=text[:360]),
        ]
        path = os.environ.get("LOCAL_GGUF", str(ROOT / ".local/qwen.gguf"))
        if Path(path).is_file():
            result = local(path).create_chat_completion(
                messages=messages,
                response_format={"type": "json_object", "schema": SCHEMA},
                temperature=0,
                max_tokens=40,
            )
            model = os.getenv("LOCAL_MODEL_ID", "Qwen2.5-0.5B-Instruct Q4_K_M")
            provider = "local"
        elif (
            not local_only
            and os.getenv("NEBIUS_API_KEY")
            and os.getenv("NEBIUS_MODEL_ID")
            and reserve()
        ):
            model = os.environ["NEBIUS_MODEL_ID"]
            url = os.environ.get(
                "NEBIUS_BASE_URL", "https://api.tokenfactory.nebius.com/v1"
            ).rstrip("/")
            if url != "https://api.tokenfactory.nebius.com/v1":
                return None
            r = httpx.post(
                url + "/chat/completions",
                headers={"Authorization": "Bearer " + os.environ["NEBIUS_API_KEY"]},
                json={
                    "model": model,
                    "messages": messages,
                    "temperature": 0,
                    "max_tokens": 50,
                    "response_format": {
                        "type": "json_schema",
                        "json_schema": {"name": "route", "schema": SCHEMA},
                    },
                },
                timeout=6,
            )
            r.raise_for_status()
            result = r.json()
            model = result["model"]
            provider = "nebius"
        else:
            return None
        choice = json.loads(result["choices"][0]["message"]["content"])
        if choice["task"] not in TOOLS or choice["scene"] not in SCENES:
            return None
        dt = max(0.001, time.perf_counter() - now)
        tokens = result.get("usage", {}).get("completion_tokens")
        return dict(
            provider=provider,
            model=model,
            latencyMs=round(dt * 1000),
            tokensPerSec=round(tokens / dt, 1) if tokens else None,
            task=choice["task"],
            scene=choice["scene"],
        )
    except Exception:
        # Keep provider errors and credentials out of public responses.
        return None
    finally:
        _lock.release()
