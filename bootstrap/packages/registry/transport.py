"""HTTP transport utilities for Kupln registry access."""

from __future__ import annotations

from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


DEFAULT_TIMEOUT = 15
DEFAULT_MAX_RESPONSE_BYTES = 2 * 1024 * 1024


class RegistryTransportError(Exception):
    """Raised when a registry HTTP request fails."""


class RegistryHTTPError(RegistryTransportError):
    """Raised when a registry returns an unsuccessful HTTP status."""

    def __init__(self, status_code: int, message: str) -> None:
        self.status_code = status_code
        super().__init__(message)


def get_bytes(
    url: str,
    *,
    timeout: float = DEFAULT_TIMEOUT,
    max_response_bytes: int = DEFAULT_MAX_RESPONSE_BYTES,
) -> bytes:
    """Fetch a bounded HTTP response and return its raw bytes.

    Only HTTPS URLs are accepted. Responses exceeding the configured
    size limit are rejected before the full body is read.
    """
    if not isinstance(url, str) or not url.strip():
        raise ValueError("URL must not be empty.")

    if not url.startswith("https://"):
        raise ValueError("Registry requests require HTTPS.")

    if timeout <= 0:
        raise ValueError("Timeout must be greater than zero.")

    if max_response_bytes <= 0:
        raise ValueError("Response size limit must be greater than zero.")

    request = Request(
        url,
        headers={
            "Accept": "application/json, application/octet-stream",
            "User-Agent": "Kupln-Package-Client/1.0",
        },
        method="GET",
    )

    try:
        with urlopen(request, timeout=timeout) as response:
            status_code = response.status
            if status_code < 200 or status_code >= 300:
                raise RegistryHTTPError(
                    status_code,
                    f"Registry returned HTTP status {status_code}.",
                )

            content_length = response.headers.get("Content-Length")
            if content_length is not None:
                try:
                    declared_size = int(content_length)
                except ValueError:
                    raise RegistryTransportError(
                        "Registry returned an invalid Content-Length."
                    ) from None

                if declared_size < 0 or declared_size > max_response_bytes:
                    raise RegistryTransportError(
                        "Registry response exceeds the configured size limit."
                    )

            body = response.read(max_response_bytes + 1)
            if len(body) > max_response_bytes:
                raise RegistryTransportError(
                    "Registry response exceeds the configured size limit."
                )

            return body

    except HTTPError as exc:
        raise RegistryHTTPError(
            exc.code,
            f"Registry returned HTTP status {exc.code}.",
        ) from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise RegistryTransportError(
            f"Registry request failed: {exc}"
        ) from exc
