from pathlib import Path

ROOT_URL = "http://www.moe.gov.sy"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36 "
        "MOE-Scraper/1.0 (+http://www.moe.gov.sy)"
    )
}

REQUEST_DELAY_S = 0.8
MAX_PAGES = 200
TIMEOUT_S = 20.0
RETRY_ATTEMPTS = 5

TRANSIENT_STATUS_CODES = {429, 500, 502, 503, 504}

FILE_EXTENSIONS = {
    ".pdf",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".zip",
    ".rar",
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
}

MAX_TEXT_CHARS = 20_000

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_HTML_DIR = DATA_DIR / "raw_html"
FILES_DIR = DATA_DIR / "files"
EXTRACTED_DIR = DATA_DIR / "extracted"
