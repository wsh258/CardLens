"""Reviewed product editions. A blank term stays unknown in API and UI."""

from pathlib import Path
import json

DATA = Path(__file__).resolve().parents[1] / "data"
FIELDS = """issuer region kyc virtual physical delivery monthly annual lock network settlement assets chains
deposit withdrawal gas conversion purchase foreign fx small refund reversal reward cap eligibility exclusions welcome
referral limit apple google paypal effective""".split()


def load_catalog():
    catalog = {}
    images = DATA.parent / "web" / "cards"
    credits = json.loads((images / "credits.json").read_text(encoding="utf8"))
    shared = {"jupiter-dcs": "jupiter", "krak-uk": "krak", "pulsar-eur": "pulsar"}
    for item in json.loads((DATA / "cards.json").read_text(encoding="utf8")):
        if item["id"] in catalog or not item["sources"]:
            raise ValueError("Bad product metadata")
        art = credits[shared.get(item["id"], item["id"])]
        if not (images / art["file"]).is_file():
            raise ValueError("Missing card artwork")
        item["art"] = {k: art[k] for k in ("file", "label", "credit", "page")}
        catalog[item["id"]] = {**dict.fromkeys(FIELDS), **item}
    return catalog


CARDS = load_catalog()
OFFERS = json.loads((DATA / "offers.json").read_text(encoding="utf8"))
