import json
import os
from pathlib import Path
from typing import Any

from slugify import slugify

from .config import EXTRACTED_DIR, FILES_DIR, RAW_HTML_DIR

PAGES_JSONL = EXTRACTED_DIR / "pages.jsonl"
ITEMS_JSONL = EXTRACTED_DIR / "items.jsonl"
FILES_JSONL = EXTRACTED_DIR / "files.jsonl"


def ensure_data_dirs() -> None:
    os.makedirs(RAW_HTML_DIR, exist_ok=True)
    os.makedirs(FILES_DIR, exist_ok=True)
    os.makedirs(EXTRACTED_DIR, exist_ok=True)


class JsonlWriter:
    def __init__(self, path: Path) -> None:
        self.path = path
        os.makedirs(self.path.parent, exist_ok=True)
        self._fh = open(self.path, "a", encoding="utf-8")

    def write(self, record: dict[str, Any]) -> None:
        self._fh.write(json.dumps(record, ensure_ascii=False) + "\n")
        self._fh.flush()

    def close(self) -> None:
        self._fh.close()

    def __enter__(self) -> "JsonlWriter":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()


def make_snapshot_path(url: str, digest8: str) -> Path:
    safe = slugify(url, max_length=120) or "page"
    return RAW_HTML_DIR / f"{safe}-{digest8}.html"
