"""Data models for Kupln registry metadata."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class PackageMetadata:
    """Metadata describing one exact package version."""

    name: str
    version: str
    source: str
    artifact_url: str | None = None
    integrity: str | None = None
    dependencies: dict[str, str] = field(default_factory=dict)
    compatibility: dict[str, str] = field(default_factory=dict)
