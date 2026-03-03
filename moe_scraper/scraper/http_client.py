import logging
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Optional

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential
from tenacity.wait import wait_base

from .config import RETRY_ATTEMPTS, TIMEOUT_S, TRANSIENT_STATUS_CODES

logger = logging.getLogger(__name__)


class RetryableHTTPStatusError(Exception):
    def __init__(self, status_code: int, retry_after_s: Optional[float] = None) -> None:
        super().__init__(f"Retryable status code: {status_code}")
        self.status_code = status_code
        self.retry_after_s = retry_after_s


def _parse_retry_after(value: Optional[str]) -> Optional[float]:
    if not value:
        return None

    value = value.strip()
    if value.isdigit():
        return max(0.0, float(value))

    try:
        parsed = parsedate_to_datetime(value)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        now = datetime.now(timezone.utc)
        return max(0.0, (parsed - now).total_seconds())
    except Exception:
        return None


class wait_retry_after_or_exponential(wait_base):
    def __init__(self, fallback: wait_base) -> None:
        self.fallback = fallback

    def __call__(self, retry_state) -> float:
        exc = retry_state.outcome.exception() if retry_state.outcome else None
        if isinstance(exc, RetryableHTTPStatusError) and exc.retry_after_s is not None:
            return exc.retry_after_s
        return self.fallback(retry_state)


def build_client(timeout_s: float = TIMEOUT_S) -> httpx.Client:
    timeout = httpx.Timeout(timeout_s)
    return httpx.Client(timeout=timeout, follow_redirects=True)


@retry(
    retry=retry_if_exception_type((httpx.TransportError, httpx.TimeoutException, RetryableHTTPStatusError)),
    stop=stop_after_attempt(RETRY_ATTEMPTS),
    wait=wait_retry_after_or_exponential(wait_exponential(multiplier=1, min=1, max=20)),
    reraise=True,
)
def get(client: httpx.Client, url: str, headers: dict[str, str]) -> httpx.Response:
    response = client.get(url, headers=headers)
    if response.status_code in TRANSIENT_STATUS_CODES:
        retry_after = _parse_retry_after(response.headers.get("Retry-After"))
        raise RetryableHTTPStatusError(response.status_code, retry_after_s=retry_after)
    return response
