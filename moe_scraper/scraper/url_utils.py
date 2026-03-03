from urllib.parse import urldefrag, urljoin, urlparse, urlunparse


def _normalized_host(url: str) -> str:
    host = (urlparse(url).hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    return host


def normalize(url: str, base: str | None = None) -> str | None:
    if not url:
        return None

    resolved = urljoin(base, url) if base else url
    resolved, _ = urldefrag(resolved)

    parsed = urlparse(resolved)
    scheme = parsed.scheme.lower()
    if scheme not in {"http", "https"}:
        return None

    host = (parsed.hostname or "").lower()
    if not host:
        return None

    if parsed.port and not ((scheme == "http" and parsed.port == 80) or (scheme == "https" and parsed.port == 443)):
        netloc = f"{host}:{parsed.port}"
    else:
        netloc = host

    path = parsed.path or "/"
    if path != "/" and path.endswith("/"):
        path = path[:-1]

    return urlunparse((scheme, netloc, path, "", parsed.query, ""))


def same_domain(url: str, root: str) -> bool:
    return _normalized_host(url) == _normalized_host(root)
