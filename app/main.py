"""Single-origin, read-only fee catalog and moderated submissions."""

from collections import OrderedDict, deque
from contextlib import asynccontextmanager
import time, os, re, threading, json
import httpx
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from pydantic import Field
from dotenv import load_dotenv
from .rates import ROOT, latest, CCY
from .advisor import advise
from .provider import warm_model
from .engine import Strict, Spend, compare_cards, offers_today
from .catalog import CARDS, FIELDS
from .evidence import latest_check
from .community import Feedback, Observation, write, observe, approved

load_dotenv(ROOT / ".env")


@asynccontextmanager
async def lifespan(app):
    latest()
    warm_model()
    yield


app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
buckets = OrderedDict()
lock = threading.Lock()
limits = {
    "/api/advise": 10,
    "/api/reports": 4,
    "/api/feedback": 4,
    "/api/acp/submit": 40,
}


def allowed(key, n):
    with lock:
        now = time.monotonic()
        q = buckets.setdefault(key, deque())
        buckets.move_to_end(key)
        if len(buckets) > 4096:
            buckets.popitem(last=False)
        while q and now - q[0] > 60:
            q.popleft()
        if len(q) >= n:
            return False
        q.append(now)
        return True


@app.middleware("http")
async def secure(req: Request, call_next):
    if req.method == "POST":
        if (
            req.headers.get("content-type", "").split(";")[0].lower()
            != "application/json"
        ):
            return JSONResponse({"error": "json"}, 415)
        length = req.headers.get("content-length", "")
        if (
            not length.isdigit()
            or len(length) > 6
            or int(length) > 8192
            or req.headers.get("transfer-encoding")
        ):
            return JSONResponse({"error": "size"}, 413)
        if req.headers.get("sec-fetch-site") == "cross-site":
            return JSONResponse({"error": "origin"}, 403)
        key = (req.client.host if req.client else "local", req.url.path)
        if not allowed(key, limits.get(req.url.path, 100)):
            return JSONResponse(
                {"error": "slow down"}, 429, headers={"Retry-After": "60"}
            )
    response = await call_next(req)
    # Only the public application shell belongs in the official tester frame.
    # API responses and static files may not be embedded as documents.
    public_page = req.url.path == "/" and req.method == "GET" and response.status_code == 200
    ancestors = "https://app.merryshipmas.com" if public_page else "'none'"
    if not public_page:
        response.headers["X-Frame-Options"] = "DENY"
    response.headers.update(
        {
            "X-Content-Type-Options": "nosniff",
            "Referrer-Policy": "no-referrer",
            "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
            "Cache-Control": "no-store"
            if req.url.path.startswith("/api/") or req.url.path == "/"
            else "no-cache",
            "Content-Security-Policy": (
                "default-src 'self'; img-src 'self' data:; object-src 'none'; "
                "base-uri 'none'; style-src 'self' 'unsafe-inline'; "
                f"frame-ancestors {ancestors}; form-action 'self'"
            ),
        }
    )
    return response


@app.exception_handler(RequestValidationError)
async def validation(req, err):
    return JSONResponse(
        {"error": "Check input values and remove private information."}, 422
    )


class Question(Strict):
    text: str = Field(min_length=2, max_length=360)
    lang: str | None = Field(default=None, pattern="^(en|zh)$")


@app.head("/api/health")
@app.get("/api/health")
def health():
    return {"ok": True, "editions": len(CARDS)}


@app.get("/api/catalog")
def catalog():
    handle = os.getenv("ASI_HANDLE", "")
    return {
        "cards": CARDS,
        "fields": FIELDS,
        "sourceCheck": latest_check(),
        "currencies": CCY,
        "offers": offers_today(),
        "fx": latest(),
        "agent": ("https://asi1.ai/ai/" + handle)
        if re.fullmatch(r"[A-Za-z0-9._-]{2,90}", handle)
        else None,
        "remoteModel": os.getenv("LLM_ENABLED") == "1"
        and bool(os.getenv("NEBIUS_API_KEY"))
        and not os.getenv("LOCAL_GGUF"),
    }


@app.get("/api/cards/{key}")
def details(key: str):
    if key not in CARDS:
        raise HTTPException(404)
    return CARDS[key]


@app.get("/api/rates")
def rates():
    return latest()


@app.head("/api/acp/submit")
@app.post("/api/acp/submit")
async def acp_message(request: Request):
    address = os.getenv("AGENT_ADDRESS")
    if not address:
        raise HTTPException(404)
    if request.method == "HEAD":
        port = int(os.getenv("AGENT_PORT", "8101"))
        try:
            async with httpx.AsyncClient(timeout=2, trust_env=False) as client:
                probe = await client.head(
                    f"http://127.0.0.1:{port}/submit",
                    headers={"x-uagents-address": address},
                )
                return JSONResponse(
                    {},
                    status_code=probe.status_code,
                    headers={
                        k: v
                        for k, v in probe.headers.items()
                        if k.startswith("x-uagents-")
                    },
                )
        except httpx.HTTPError:
            raise HTTPException(503)
    from .acp import relay

    return await relay(await request.body(), address)


@app.post("/api/compare")
def compare(body: Spend):
    return compare_cards(body)


@app.post("/api/advise")
def agent(q: Question):
    try:
        return advise(q.text, q.lang)
    except (ValueError, ArithmeticError):
        raise HTTPException(422, "Check amounts or remove private data")


@app.post("/api/feedback", status_code=202)
def feedback(q: Feedback):
    if not write("feedback", {"note": q.note}):
        raise HTTPException(409)
    return {"status": "received"}


@app.get("/api/reports")
def reports():
    return approved()


@app.post("/api/reports", status_code=202)
def report(q: Observation):
    try:
        row = observe(q)
    except (httpx.HTTPError, KeyError, ValueError, ArithmeticError):
        raise HTTPException(503, "Reference unavailable")
    if not write("report", row):
        raise HTTPException(409)
    return {"status": "pending", "observation": row}


@app.head("/")
@app.get("/")
def root():
    # Inline public data so a fresh visit needs no sequential API round trips.
    info = catalog()
    quote = compare_cards(
        Spend(amount="12000", currency="JPY", scene="japan"), info["fx"]
    )
    payload = json.dumps(
        jsonable_encoder({"catalog": info, "quote": quote}),
        ensure_ascii=False,
        separators=(",", ":"),
    )
    template = (ROOT / "web/index.html").read_text(encoding="utf8")
    return HTMLResponse(
        template.replace("<!--catalog-seed-->", payload.replace("<", "\\u003c"))
    )


app.mount("/assets", StaticFiles(directory=ROOT / "web"), name="assets")
