import re
from bs4 import BeautifulSoup

from .config import FILE_EXTENSIONS, MAX_TEXT_CHARS
from .url_utils import normalize


def extract_page_data(html: str, url: str) -> dict:
    soup = BeautifulSoup(html, "lxml")

    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    title = soup.title.get_text(" ", strip=True) if soup.title else ""

    body = soup.body if soup.body else soup
    text = body.get_text(" ", strip=True)
    text = re.sub(r"\s+", " ", text).strip()
    text = text[:MAX_TEXT_CHARS]

    return {
        "url": url,
        "title": title,
        "main_text": text,
    }


def discover_links_and_files(html: str, url: str) -> tuple[list[str], list[str]]:
    soup = BeautifulSoup(html, "lxml")

    links: list[str] = []
    file_links: list[str] = []

    for a_tag in soup.find_all("a", href=True):
        href = normalize(a_tag.get("href"), base=url)
        if not href:
            continue
        if any(href.lower().endswith(ext) for ext in FILE_EXTENSIONS):
            file_links.append(href)
        else:
            links.append(href)

    for img_tag in soup.find_all("img", src=True):
        src = normalize(img_tag.get("src"), base=url)
        if not src:
            continue
        if any(src.lower().endswith(ext) for ext in FILE_EXTENSIONS):
            file_links.append(src)

    links = list(dict.fromkeys(links))
    file_links = list(dict.fromkeys(file_links))
    return links, file_links
