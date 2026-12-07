"""Artifact downloading and SHA-256 verification for Kupln."""

from __future__ import annotations

import hashlib
import hmac
import os
import tempfile
from pathlib import Path
from urllib.parse import urlparse

from .transport import (
    DEFAULT_MAX_RESPONSE_BYTES,
    DEFAULT_TIMEOUT,
    RegistryTransportError,
    get_bytes,
)


class ArtifactError(Exception):
    """Base exception for artifact operations."""


class ArtifactDownloadError(ArtifactError):
    """Raised when an artifact cannot be downloaded."""


class ArtifactIntegrityError(ArtifactError):
    """Raised when an artifact fails SHA-256 verification."""


def download_artifact(
    url: str,
    destination: str | Path,
    expected_sha256: str,
    *,
    timeout: float = DEFAULT_TIMEOUT,
    max_bytes: int = DEFAULT_MAX_RESPONSE_BYTES,
) -> Path:
    """Download an HTTPS artifact and verify its SHA-256 digest.

    The destination is updated only after the downloaded bytes pass
    digest verification. The expected digest must be 64 hexadecimal
    characters.
    """
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError("Artifact URL must be a valid HTTPS URL.")

    if (
        not isinstance(expected_sha256, str)
        or len(expected_sha256) != 64
        or any(c not in "0123456789abcdefABCDEF" for c in expected_sha256)
    ):
        raise ValueError("Expected SHA-256 must contain 64 hexadecimal characters.")

    if max_bytes <= 0:
        raise ValueError("Maximum artifact size must be greater than zero.")

    target = Path(destination)
    target.parent.mkdir(parents=True, exist_ok=True)

    try:
        content = get_bytes(
            url,
            timeout=timeout,
            max_response_bytes=max_bytes,
        )
    except (RegistryTransportError, ValueError) as exc:
        raise ArtifactDownloadError(
            f"Could not download artifact: {exc}"
        ) from exc

    actual_digest = hashlib.sha256(content).hexdigest()
    if not hmac.compare_digest(
        actual_digest.lower(),
        expected_sha256.lower(),
    ):
        raise ArtifactIntegrityError(
            "Artifact SHA-256 digest does not match expected value."
        )

    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb",
            dir=target.parent,
            prefix=f".{target.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            temporary_file.write(content)
            temporary_file.flush()
            os.fsync(temporary_file.fileno())

        os.replace(temporary_path, target)
        temporary_path = None
        return target
    except OSError as exc:
        raise ArtifactDownloadError(
            f"Could not save verified artifact: {exc}"
        ) from exc
    finally:
        if temporary_path is not None:
            try:
                temporary_path.unlink(missing_ok=True)
            except OSError:
                pass
  
