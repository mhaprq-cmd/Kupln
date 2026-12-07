"""Validation helpers for Kupln registry package metadata."""

from __future__ import annotations

import re
from urllib.parse import urlparse

from .models import PackageMetadata


_NAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
_VERSION_PATTERN = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$"
)
_SHA256_PATTERN = re.compile(
    r"^(?:sha256:)?[0-9a-fA-F]{64}$"
)


def validate_package_metadata(
    metadata: PackageMetadata,
) -> PackageMetadata:
    """Validate required fields and return the metadata unchanged."""
    if not isinstance(metadata, PackageMetadata):
        raise ValueError("Expected a PackageMetadata instance.")

    if not isinstance(metadata.name, str) or not _NAME_PATTERN.fullmatch(
        metadata.name
    ):
        raise ValueError("Invalid package name.")

    if not isinstance(metadata.version, str) or not _VERSION_PATTERN.fullmatch(
        metadata.version
    ):
        raise ValueError("Invalid package version.")

    if not isinstance(metadata.source, str) or not metadata.source.strip():
        raise ValueError("Package source must not be empty.")

    if metadata.artifact_url is not None:
        if not isinstance(metadata.artifact_url, str):
            raise ValueError("Artifact URL must be a string.")

        parsed = urlparse(metadata.artifact_url)
        if (
            parsed.scheme != "https"
            or not parsed.netloc
            or parsed.username is not None
            or parsed.password is not None
        ):
            raise ValueError("Artifact URL must be a valid HTTPS URL.")

    if metadata.integrity is not None:
        if (
            not isinstance(metadata.integrity, str)
            or not _SHA256_PATTERN.fullmatch(metadata.integrity)
        ):
            raise ValueError(
                "Integrity must be a SHA-256 digest containing "
                "64 hexadecimal characters, optionally prefixed "
                "with 'sha256:'."
            )

    for field_name, values in (
        ("dependencies", metadata.dependencies),
        ("compatibility", metadata.compatibility),
    ):
        if not isinstance(values, dict):
            raise ValueError(f"{field_name} must be a dictionary.")

        for key, value in values.items():
            if not isinstance(key, str) or not key.strip():
                raise ValueError(f"Invalid key in {field_name}.")

            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Invalid value in {field_name}.")

    return metadata
                
