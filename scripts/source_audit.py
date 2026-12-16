"""Monitor the published fee evidence. Never overwrite reviewed prices."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
from urllib.parse import urlparse

from app.catalog import CARDS
from scripts import fee_extract

# Monitor the exact dated schedules, including separate reward and activation pages.
# The card art credit URLs are deliberately outside this list.
URLS = sorted({url for card in CARDS.values() for url in card["sources"]})
HOSTS = {urlparse(url).hostname for url in URLS}


def sandbox_scan():
    if os.getenv("LUXOR_ALLOW_RUN") != "1" or not os.getenv("LUXOR_API_KEY"):
        raise SystemExit(
            "Confirm free workspace budget and explicitly enable one sandbox run first."
        )
    from luxor_ai import Sandbox

    # Only public URLs and the extraction code enter the isolated session.
    code = Path(fee_extract.__file__).read_text("utf8")
    code += "\nURLS=" + repr(URLS) + "\n"
    with Sandbox.create(
        name="cardlens-fees",
        max_duration=120,
        allow_inbound=False,
        allow_domains=sorted(HOSTS),
        disable_storage_defaults=True,
    ) as sb:
        r = sb.exec(
            "python3",
            "-",
            input=code + "\nprint(json.dumps(scan(URLS)))",
            timeout=75,
            check=True,
            max_output_bytes=65536,
        )
        rows = json.loads(r.stdout)
    if set(rows) != set(URLS):
        raise ValueError("Invalid response")
    return rows


def compare(results, prior):
    for url, row in results.items():
        before = prior.get(url, {})
        last = before.get("digest") or before.get("lastObserved")
        if last and row.get("digest") and last != row["digest"]:
            row["state"] = "changed"
        if last and not row.get("digest"):
            row["lastObserved"] = last
    return results


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--luxor", action="store_true")
    p.add_argument("--out", type=Path, default=Path(".local/audit.json"))
    args = p.parse_args()
    existing = (
        json.loads(args.out.read_text("utf8"))["sources"] if args.out.exists() else {}
    )
    rows = compare(sandbox_scan() if args.luxor else fee_extract.scan(URLS), existing)
    data = {
        "at": datetime.now(timezone.utc).isoformat(),
        "runner": "luxor" if args.luxor else "server",
        "sources": rows,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    temp = args.out.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2) + "\n", "utf8")
    temp.replace(args.out)
    for url, row in rows.items():
        print(urlparse(url).hostname, row["state"])


if __name__ == "__main__":
    main()
