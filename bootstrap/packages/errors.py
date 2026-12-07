"""Typed exceptions for the Kupln package manager."""


class PackageManagerError(Exception):
    """Base exception for package manager failures."""


class ManifestError(PackageManagerError):
    """Raised when kupln.toml is missing, invalid, or unsupported."""


class LockfileError(PackageManagerError):
    """Raised when kupln.lock cannot be parsed or validated."""


class DependencyResolutionError(PackageManagerError):
    """Raised when dependencies cannot be resolved deterministically."""


class PackageIntegrityError(PackageManagerError):
    """Raised when a package fails integrity verification."""
