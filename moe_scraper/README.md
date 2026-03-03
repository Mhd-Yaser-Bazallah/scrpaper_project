# MOE Scraper

Python 3.10+ scraper for `http://www.moe.gov.sy`.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run

```powershell
python run_fetch_one.py
python run_crawl.py
```

## Output

- `data/extracted/pages.jsonl`
- `data/extracted/items.jsonl`
- `data/extracted/files.jsonl`
- `data/raw_html/`
- `data/files/`

## Safety

- Same-domain crawl restriction
- Retry/backoff on transient errors (429, 500, 502, 503, 504)
- Honors `Retry-After` when present
- Request delay defaults to `0.8s`
- Append-only JSONL writes
