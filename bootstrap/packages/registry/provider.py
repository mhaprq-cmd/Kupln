"""Registry provider contract for Kupln."""

from __future__ import annotations

from typing import Protocol, Sequence

from .models import PackageMetadata


class RegistryProvider(Protocol):
    """Common interface implemented by package registry providers."""

    @property
    def name(self) -> str:
        """Return the provider's stable identifier."""
        ...

    def get_package_metadata(
        self,
        package_name: str,
        version: str,
    ) -> PackageMetadata:
        """Retrieve metadata for a specific package version."""
        ...

    def list_versions(
        self,
        package_name: str,
    ) -> Sequence[str]:
        """Return available versions for a package."""
        ...
