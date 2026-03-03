import hashlib
import logging
import time
from collections import deque

from .config import FILES_DIR, HEADERS, MAX_PAGES, REQUEST_DELAY_S, ROOT_URL
from .extract import discover_links_and_files, extract_page_data
from .files import download_file
from .http_client import build_client, get
from .storage import FILES_JSONL, ITEMS_JSONL, PAGES_JSONL, JsonlWriter, ensure_data_dirs, make_snapshot_path
from .url_utils import normalize, same_domain

logger = logging.getLogger(__name__)


def crawl(root_url: str = ROOT_URL, max_pages: int = MAX_PAGES, delay_s: float = REQUEST_DELAY_S) -> None:
    start_url = normalize(root_url)
    if not start_url:
        raise ValueError(f"Invalid root URL: {root_url}")

    ensure_data_dirs()

    queue = deque([start_url])
    visited: set[str] = set()
    seen_files: set[str] = set()

    with build_client() as client, JsonlWriter(PAGES_JSONL) as pages_writer, JsonlWriter(ITEMS_JSONL) as items_writer, JsonlWriter(
        FILES_JSONL
    ) as files_writer:
        while queue and len(visited) < max_pages:
            current_url = queue.popleft()
            if current_url in visited:
                continue

            visited.add(current_url)
            page_record = {
                "url": current_url,
                "status_code": None,
                "content_type": None,
                "snapshot_path": None,
                "counts": {"links": 0, "file_links": 0},
                "errors": None,
            }

            try:
                response = get(client, current_url, headers=HEADERS)
                page_record["status_code"] = response.status_code
                page_record["content_type"] = response.headers.get("content-type", "")

                if response.status_code >= 400:
                    page_record["errors"] = f"HTTP {response.status_code}"
                    pages_writer.write(page_record)
                    logger.error("Page error %s -> %s", current_url, page_record["errors"])
                    time.sleep(delay_s)
                    continue

                content_type = page_record["content_type"].lower()
                html = response.text
                if "text/html" not in content_type and "<html" not in html[:1000].lower():
                    pages_writer.write(page_record)
                    logger.info("Skipped non-HTML %s", current_url)
                    time.sleep(delay_s)
                    continue

                digest8 = hashlib.sha256(current_url.encode("utf-8")).hexdigest()[:8]
                snapshot_path = make_snapshot_path(current_url, digest8)
                with open(snapshot_path, "w", encoding="utf-8", errors="ignore") as fh:
                    fh.write(html)
                page_record["snapshot_path"] = str(snapshot_path)

                item = extract_page_data(html, current_url)
                items_writer.write(item)

                links, file_links = discover_links_and_files(html, current_url)
                links = [u for u in links if same_domain(u, start_url)]
                file_links = [u for u in file_links if same_domain(u, start_url)]

                page_record["counts"]["links"] = len(links)
                page_record["counts"]["file_links"] = len(file_links)

                for link in links:
                    if link not in visited:
                        queue.append(link)

                for file_url in file_links:
                    if file_url in seen_files:
                        continue
                    seen_files.add(file_url)
                    download_file(
                        client=client,
                        file_url=file_url,
                        source_page=current_url,
                        files_dir=FILES_DIR,
                        headers=HEADERS,
                        files_writer=files_writer,
                    )

                pages_writer.write(page_record)
                logger.info("Page fetch success: %s", current_url)

            except Exception as exc:
                page_record["errors"] = str(exc)
                pages_writer.write(page_record)
                logger.exception("Page fetch failed: %s", current_url)

            time.sleep(delay_s)

    logger.info("Crawl completed. Visited %d pages.", len(visited))
