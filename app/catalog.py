"""Reviewed product editions. A blank term stays unknown in API and UI."""

from pathlib import Path
import json

DATA = Path(__file__).resolve().parents[1] / "data"
FIELDS = """issuer region kyc virtual physical delivery monthly annual lock network settlement assets chains
deposit withdrawal gas conversion purchase foreign fx small reward cap eligibility exclusions welcome
referral limit apple google paypal effective""".split()


def load_catalog():
    catalog = {}
    for item in json.loads((DATA / "cards.json").read_text(encoding="utf8")):
        if item["id"] in catalog or not item["sources"]:
            raise ValueError("Bad product metadata")
        catalog[item["id"]] = {**dict.fromkeys(FIELDS), **item}
    return catalog


CARDS = load_catalog()
OFFERS = json.loads((DATA / "offers.json").read_text(encoding="utf8"))
