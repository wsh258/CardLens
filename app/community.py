"""Anonymous observations and private feedback. Human moderation via local CLI."""

from datetime import datetime, timezone, timedelta
from pathlib import Path
import sqlite3, os, json, hashlib
from pydantic import Field, model_validator
from .engine import Strict, Money, fmt
from .advisor import sensitive
from .catalog import CARDS
from .rates import CCY, historical, convert, ROOT


class Feedback(Strict):
    note: str = Field(min_length=5, max_length=350)
    website: str = Field(default="", max_length=0)

    @model_validator(mode="after")
    def safe(self):
        if sensitive(self.note) or "<" in self.note or ">" in self.note:
            raise ValueError("Remove sensitive data")
        return self


class Observation(Feedback):
    card: str
    amount: Money = Field(gt=0)
    currency: str
    charged: Money = Field(gt=0)
    source: str
    cashback: Money | None = None
    at: datetime
    note: str = Field(default="", max_length=160)
    consent: bool

    @model_validator(mode="after")
    def check(self):
        now = datetime.now(timezone.utc)
        if (
            not self.consent
            or self.card not in CARDS
            or self.source not in CCY
            or self.currency not in CCY
        ):
            raise ValueError("Invalid report")
        if not self.at.tzinfo or not now - timedelta(days=365) <= self.at <= now:
            raise ValueError("Invalid timestamp")
        if self.cashback is not None and self.cashback > self.charged:
            raise ValueError("Invalid credit")
        return self


def connect():
    path = Path(os.environ.get("CARDLENS_DB", ROOT / ".local/community.sqlite"))
    path.parent.mkdir(exist_ok=True, parents=True)
    db = sqlite3.connect(path, timeout=4)
    db.row_factory = sqlite3.Row
    db.executescript((ROOT / "data/schema.sql").read_text(encoding="utf8"))
    return db


def write(kind, record):
    content = json.dumps(record, ensure_ascii=False, sort_keys=True)
    fingerprint = hashlib.sha256(content.encode("utf8")).hexdigest()
    with connect() as db:
        added = db.execute(
            "INSERT OR IGNORE INTO submissions(kind,content,fingerprint) VALUES(?,?,?)",
            (kind, content, fingerprint),
        ).rowcount
    return bool(added)


def observe(q, fx=None):
    day = q.at.astimezone(timezone.utc).date()
    fx = fx or historical(day)
    ref = convert(q.amount, q.currency, q.source, fx)
    row = q.model_dump(mode="json", exclude={"website", "consent", "at"})
    row.update(
        day=day.isoformat(),
        observedRate=fmt(q.charged / q.amount, 10),
        loss=fmt((q.charged - ref) * 100 / ref),
        benchmark=fx["date"],
        sourceLink=fx["source"],
        netLoss=fmt((q.charged - q.cashback - ref) * 100 / ref)
        if q.cashback is not None
        else None,
    )
    return row


def approved():
    with connect() as db:
        rows = db.execute(
            "SELECT content FROM submissions WHERE status='approved' AND kind='report' ORDER BY id DESC LIMIT 100"
        ).fetchall()
        return [json.loads(r[0]) for r in rows]
