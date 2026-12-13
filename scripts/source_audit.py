"""Monitor the published fee evidence. Never overwrite reviewed prices."""
import argparse
from datetime import datetime,timezone
import json
import os
from pathlib import Path
from urllib.parse import urlparse

from app.catalog import CARDS
from scripts import fee_extract

URLS=sorted({card['sources'][0] for card in CARDS.values()})
HOSTS={urlparse(url).hostname for url in URLS}

def sandbox_scan():
    if os.getenv('LUXOR_ALLOW_RUN')!='1' or not os.getenv('LUXOR_API_KEY'):
        raise SystemExit('Confirm free workspace budget and explicitly enable one sandbox run first.')
    from luxor_ai import Sandbox
    # Only public URLs and the extraction code enter the isolated session.
    code=Path(__file__).read_text('utf8').split('
