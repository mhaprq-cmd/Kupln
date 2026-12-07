"""Secure package artifact downloading and integrity verification."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from urllib.parse import urlparse

from .transport import (
    DEFAULT_MAX_RESPONSE_BYTES,
    DEFAULT_TIMEOUT,
    RegistryTransportError,
    get_bytes,
)


_SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")


class ArtifactError(Exception):
    """Raised when an artifact cannot be safely downloaded or verified."""


def download_artifact(
    url: str,
    destination: str | Path,
    expected_sha256: str,
    *,
    timeout: float = DEFAULT_TIMEOUT,
    max_bytes: int = DEFAULT_MAX_RESPONSE_BYTES,
) -> Path:
    """Download an HTTPS artifact, verify SHA-256, and write it atomically."""
    if not isinstance(url, str) or not url.strip():
        raise ValueError("Artifact URL must be a non-empty string.")

    parsed = urlparse(url)

    try:
        valid_port = parsed.port is None or 1 <= parsed.port <= 65535
    except ValueError:
        valid_port = False

    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or not valid_port
        or parsed.username is not None
        or parsed.password is not None
    ):
        raise ValueError(
            "Artifact URL must be a valid HTTPS URL without credentials."
        )

    if not isinstance(expected_sha256, str) or not _SHA256_RE.fullmatch(
        expected_sha256
    ):
        raise ValueError(
            "Expected SHA-256 must contain exactly 64 hexadecimal characters."
        )

    if (
        not isinstance(timeout, (int, float))
        or isinstance(timeout, bool)
        or timeout <= 0
    ):
        raise ValueError("Timeout must be a positive number.")

    if (
        not isinstance(max_bytes, int)
        or isinstance(max_bytes, bool)
        or max_bytes <= 0
    ):
        raise ValueError("Maximum artifact size must be a positive integer.")

    target = Path(destination)
    parent = target.parent

    try:
        parent.mkdir(parents=True, exist_ok=True)
        content = get_bytes(
            url,
            timeout=timeout,
            max_response_bytes=max_bytes,
        )
    except (RegistryTransportError, OSError, ValueError) as exc:
        raise ArtifactError(f"Artifact download failed: {exc}") from exc

    if not isinstance(content, bytes):
        raise ArtifactError("Artifact transport returned an invalid response.")

    actual_sha256 = hashlib.sha256(content).hexdigest()

    if actual_sha256.lower() != expected_sha256.lower():
        raise ArtifactError("Artifact SHA-256 integrity check failed.")

    temporary = target.with_name(target.name + ".tmp")

    try:
        with temporary.open("wb") as file:
            file.write(content)
            file.flush()

        temporary.replace(target)
    except OSError as exc:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass
        raise ArtifactError(f"Could not save artifact: {exc}") from exc

    return target
        
