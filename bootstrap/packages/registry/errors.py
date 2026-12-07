"""Exception types for Kupln registry integration."""

from __future__ import annotations


class RegistryError(Exception):
    """Base exception for registry integration failures."""


class RegistryConfigurationError(RegistryError):
    """Raised when registry configuration is invalid."""


class RegistryNetworkError(RegistryError):
    """Raised when a registry cannot be reached."""


class RegistryHTTPStatusError(RegistryNetworkError):
    """Raised when a registry returns an unsuccessful HTTP status."""

    def __init__(self, status_code: int, message: str | None = None) -> None:
        self.status_code = status_code
        super().__init__(
            message or f"Registry returned HTTP status {status_code}."
        )


class RegistryNotFoundError(RegistryError):
    """Raised when a package or version does not exist."""


class RegistryMetadataError(RegistryError):
    """Raised when registry metadata is malformed or invalid."""


class RegistryIntegrityError(RegistryError):
    """Raised when an artifact fails integrity verification."""


class RegistryCompatibilityError(RegistryError):
    """Raised when a package is incompatible with the current project."""


class RegistryAuthenticationError(RegistryError):
    """Raised when registry authentication fails."""


class RegistryAuthorizationError(RegistryError):
    """Raised when access to a registry resource is denied."""
  
