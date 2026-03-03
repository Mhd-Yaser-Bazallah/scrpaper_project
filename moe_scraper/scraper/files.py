import hashlib
import logging
from pathlib import Path
from urllib.parse import urlparse

import httpx

from .storage import FILES_JSONL, JsonlWriter

logger = logging.getLogger(__name__)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _pick_extension(file_url: str, content_type: str | None = None) -> str:
    path_ext = Path(urlparse(file_url).path).suffix.lower()
    if path_ext:
        return path_ext

    if not content_type:
        return ""

    ct = content_type.split(";", 1)[0].strip().lower()
    mapping = {
        "application/pdf": ".pdf",
        "application/msword": ".doc",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
        "application/vnd.ms-excel": ".xls",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": ".xlsx",
        "application/zip": ".zip",
        "application/x-rar-compressed": ".rar",
        "image/png": ".png",
        "image/jpeg": ".jpg",
        "image/webp": ".webp",
    }
    return mapping.get(ct, "")


def download_file(
    client: httpx.Client,
    file_url: str,
    source_page: str,
    files_dir: Path,
    headers: dict[str, str],
    files_writer: JsonlWriter | None = None,
) -> dict:
    record = {
        "file_url": file_url,
        "source_page": source_page,
        "local_path": None,
        "content_type": None,
        "size_bytes": 0,
        "sha256": None,
        "status_code": None,
        "errors": None,
    }

    try:
        response = client.get(file_url, headers=headers)
        record["status_code"] = response.status_code
        record["content_type"] = response.headers.get("content-type", "")

        if response.status_code >= 400:
            record["errors"] = f"HTTP {response.status_code}"
            logger.error("File download error %s -> %s", file_url, record["errors"])
            if files_writer:
                files_writer.write(record)
            return record

        content = response.content
        digest = _sha256_bytes(content)
        extension = _pick_extension(file_url, record["content_type"])
        destination = files_dir / f"{digest}{extension}"

        if not destination.exists():
            tmp = destination.with_suffix(destination.suffix + ".part")
            with open(tmp, "wb") as fh:
                fh.write(content)
            tmp.replace(destination)

        record["local_path"] = str(destination)
        record["size_bytes"] = len(content)
        record["sha256"] = digest

        logger.info("File downloaded %s -> %s", file_url, destination)

    except Exception as exc:
        record["errors"] = str(exc)
        logger.exception("File download exception for %s", file_url)

    if files_writer:
        files_writer.write(record)

    return record


def open_files_writer() -> JsonlWriter:
    return JsonlWriter(FILES_JSONL)
