"""A small HTTPS JSON client on the standard library.

Only hosts a provider allows are contacted, redirects are refused, and
responses are size-limited before they are parsed.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from collections.abc import Iterable, Mapping
from typing import Any
from urllib.parse import urlsplit

from .errors import ConnectionFailed, ProviderError, RateLimited

TIMEOUT = 20
MAX_BYTES = 2 * 1024 * 1024
USER_AGENT = "omarchy-climate"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):  # noqa: D401 - urllib hook
        return None


_opener = urllib.request.build_opener(_NoRedirect())


def check_url(url: str, allowed_hosts: Iterable[str]) -> None:
    try:
        parts = urlsplit(url)
        ok = (
            parts.scheme == "https"
            and parts.hostname in set(allowed_hosts)
            and parts.port in (None, 443)
            and not parts.username
            and not parts.password
        )
    except ValueError:
        ok = False
    if not ok:
        raise ProviderError("Refusing to contact an unexpected address")


def request_bytes(
    method: str,
    url: str,
    *,
    allowed_hosts: Iterable[str],
    headers: Mapping[str, str] | None = None,
    body: Any = None,
    max_bytes: int = MAX_BYTES,
) -> tuple[int, bytes]:
    check_url(url, allowed_hosts)
    data = None
    all_headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/json",
        "Accept-Encoding": "identity",
    }
    if body is not None:
        data = json.dumps(body, separators=(",", ":")).encode()
        all_headers["Content-Type"] = "application/json"
    if headers:
        all_headers.update(headers)
    req = urllib.request.Request(url, data=data, method=method, headers=all_headers)
    try:
        with _opener.open(req, timeout=TIMEOUT) as response:
            payload = response.read(max_bytes + 1)
            status = response.status
    except urllib.error.HTTPError as err:
        if err.code == 429:
            raise RateLimited("Too many requests; try again in a minute") from None
        if 300 <= err.code < 400:
            raise ProviderError("The server tried to redirect the request") from None
        return err.code, err.read(max_bytes + 1)
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ConnectionFailed("Could not reach the server") from None
    if len(payload) > max_bytes:
        raise ProviderError("The server's answer was too large")
    return status, payload


def request_json(method: str, url: str, **kwargs) -> tuple[int, dict[str, Any]]:
    status, payload = request_bytes(method, url, **kwargs)
    try:
        parsed = json.loads(payload)
    except (ValueError, UnicodeDecodeError):
        raise ProviderError(f"The server returned an invalid answer (HTTP {status})") from None
    if not isinstance(parsed, dict):
        raise ProviderError("The server returned an unexpected answer")
    return status, parsed
