"""SHA-256 integrity verification for Kupln packages."""

from __future__ import annotations

import hashlib
import hmac
import re
from pathlib import Path

from .errors import PackageIntegrityError


_SHA256_PATTERN = re.compile(r"^[a-f0-9]{64}$")
_CHUNK_SIZE = 1024 * 1024


def calculate_sha256(data: bytes) -> str:
    """Return the lowercase SHA-256 digest of bytes."""
    if not isinstance(data, bytes):
        raise PackageIntegrityError(
            "SHA-256 input must be bytes."
        )

    return hashlib.sha256(data).hexdigest()


def calculate_file_sha256(
    path: str | Path,
) -> str:
    """Calculate a file's SHA-256 digest without loading it all at once."""
    file_path = Path(path)
    digest = hashlib.sha256()

    try:
        with file_path.open("rb") as package_file:
            while True:
                chunk = package_file.read(_CHUNK_SIZE)
                if not chunk:
                    break
                digest.update(chunk)
    except FileNotFoundError as exc:
        raise PackageIntegrityError(
            f"Package file not found: {file_path}"
        ) from exc
    except PermissionError as exc:
        raise PackageIntegrityError(
            f"Permission denied reading package file: {file_path}"
        ) from exc
    except IsADirectoryError as exc:
        raise PackageIntegrityError(
            f"Package path is a directory: {file_path}"
        ) from exc
    except OSError as exc:
        raise PackageIntegrityError(
            f"Could not read package file {file_path}: {exc}"
        ) from exc

    return digest.hexdigest()


def verify_sha256(
    data: bytes,
    expected_sha256: str,
) -> bool:
    """Return whether bytes match a valid expected SHA-256 digest."""
    if not isinstance(data, bytes):
        raise PackageIntegrityError(
            "SHA-256 input must be bytes."
        )

    _validate_expected_digest(expected_sha256)

    actual_sha256 = calculate_sha256(data)
    return hmac.compare_digest(
        actual_sha256,
        expected_sha256,
    )


def verify_file_sha256(
    path: str | Path,
    expected_sha256: str,
) -> bool:
    """Return whether a file matches a valid expected SHA-256 digest."""
    _validate_expected_digest(expected_sha256)

    actual_sha256 = calculate_file_sha256(path)
    return hmac.compare_digest(
        actual_sha256,
        expected_sha256,
    )


def require_valid_sha256(
    data: bytes,
    expected_sha256: str,
) -> None:
    """Raise PackageIntegrityError if the bytes do not match the digest."""
    if not verify_sha256(data, expected_sha256):
        raise PackageIntegrityError(
            "Package SHA-256 verification failed."
        )


def require_valid_file_sha256(
    path: str | Path,
    expected_sha256: str,
) -> None:
    """Raise PackageIntegrityError if the file does not match the digest."""
    if not verify_file_sha256(path, expected_sha256):
        raise PackageIntegrityError(
            "Package file SHA-256 verification failed."
        )


def _validate_expected_digest(expected_sha256: str) -> None:
    """Reject malformed expected SHA-256 digests."""
    if (
        not isinstance(expected_sha256, str)
        or not _SHA256_PATTERN.fullmatch(expected_sha256)
    ):
        raise PackageIntegrityError(
            "Expected SHA-256 digest must contain exactly "
            "64 lowercase hexadecimal characters."
)
      
