"""Idempotently create the review queue. Never seed artificial reports."""

from app.community import connect
from app.rates import ROOT
from dotenv import load_dotenv

if __name__ == "__main__":
    load_dotenv(ROOT / ".env")
    db = connect()
    try:
        assert db.execute("PRAGMA quick_check").fetchone()[0] == "ok"
        print("Review queue ready.")
    finally:
        db.close()
