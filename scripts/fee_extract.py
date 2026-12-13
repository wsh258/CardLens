"""Standalone standard-library parser, also used in the optional sandbox."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from html.parser import HTMLParser
import json
import re
from urllib.parse import urlparse
from urllib.request import Request, HTTPRedirectHandler, build_opener


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hidden = 0
        self.items = []

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript", "svg"):
            self.hidden += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg"):
            self.hidden = max(0, self.hidden - 1)

    def handle_data(self, data):
        if not self.hidden:
            self.items.append(data)


def fingerprint(html):
    parser = Text()
    parser.feed(html)
    text = " ".join(" ".join(parser.items).split())
    matches = sorted(
        set(
            re.findall(
                r"(?:[$£€]\s*\d[\d,.]*|\b\d+(?:[.]\d+)?\s*%|\b\d+(?:[.]\d+)?\s*(?:USD|EUR|GBP)\b)",
                text,
            )
        )
    )
    if not matches or not re.search(r"fee|rate|cost|cashback|exchange", text, re.I):
        return {"state": "manual"}
    return {
        "state": "observed",
        "digest": sha256(json.dumps(matches).encode()).hexdigest(),
        "literals": len(matches),
    }


class ExactURL(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def check(url, urls):
    if url not in urls or urlparse(url).scheme != "https":
        raise ValueError("Use a reviewed HTTPS source")
    try:
        req = Request(
            url,
            headers={
                "User-Agent": "CardLens/1.0 (+https://github.com/wsh258/CardLens)"
            },
        )
        with build_opener(ExactURL).open(req, timeout=7) as response:
            if response.headers.get_content_type() != "text/html":
                return {"state": "manual"}
            raw = response.read(3_000_001)
            if len(raw) > 3_000_000:
                return {"state": "manual"}
            return fingerprint(raw.decode("utf-8", "replace"))
    except (OSError, ValueError):
        return {"state": "unavailable"}


def scan(urls):
    with ThreadPoolExecutor(max_workers=3) as pool:
        return dict(zip(urls, pool.map(lambda url: check(url, urls), urls)))
