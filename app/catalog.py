"""Reviewed product editions. A blank term stays unknown in API and UI."""

from pathlib import Path
import json

DATA = Path(__file__).resolve().parents[1] / "data"
FIELDS = """issuer region kyc virtual physical delivery monthly annual lock network settlement assets chains
deposit withdrawal gas conversion purchase foreign fx small refund reversal reward cap eligibility exclusions welcome
referral limit apple google paypal effective""".split()

# The sheet groups multiple issuing programs. A family-level prefix must never
# be assigned to the wrong edition (in particular, Jupiter Rain versus DCS).
CHANNELS = {
    "jupiter": "Rain · 454905",
    "jupiter-dcs": "DCS",
    "krak": "EEA · Mastercard",
    "krak-uk": "UK · Mastercard",
    "bybit-intl": "Mastercard",
    "bitget-visa": "Visa",
}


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
        catalog[item["id"]] = {**dict.fromkeys(FIELDS), **item, "references": []}
    refs = json.loads((DATA / "references.json").read_text(encoding="utf8"))
    if len({r["row"] for r in refs}) != len(refs):
        raise ValueError("Duplicate comparison sheet row")
    for ref in refs:
        if not ref["editions"]:
            raise ValueError("Unmapped comparison sheet row")
        for key in ref["editions"]:
            card = catalog[key]
            card["references"].append(ref)
            card["channel"] = [CHANNELS[key]] * 2 if key in CHANNELS else ref["channel"]
    return catalog


CARDS = load_catalog()
OFFERS = json.loads((DATA / "offers.json").read_text(encoding="utf8"))
