"""No test contacts the event or any commercial provider."""
import os
import tempfile
from pathlib import Path

TMP=tempfile.TemporaryDirectory()
os.environ.update(CARDLENS_OFFLINE='1',LLM_ENABLED='0',MS_INGEST_KEY='',LUXOR_ALLOW_RUN='0',CARDLENS_DB=str(Path(TMP.name)/'test.sqlite'))
