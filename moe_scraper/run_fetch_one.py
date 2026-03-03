import logging

from scraper.config import HEADERS, ROOT_URL
from scraper.http_client import build_client, get
from scraper.url_utils import normalize


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")

    url = normalize(ROOT_URL)
    if not url:
        raise ValueError(f"Invalid ROOT_URL: {ROOT_URL}")

    with build_client() as client:
        response = get(client, url, headers=HEADERS)

    content_type = response.headers.get("content-type", "")
    preview_len = len(response.text[:500])
    logging.info("Fetch one success url=%s status=%s content_type=%s preview_len=%d", url, response.status_code, content_type, preview_len)


if __name__ == "__main__":
    main()
