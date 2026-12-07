"""Kupln package manager.

This package provides the foundation for project manifest validation,
dependency resolution, lockfile handling, and package integrity checks.
It remains separate from compiler and CLI implementation details.
"""

from .errors import (
    PackageManagerError,
    ManifestError,
    LockfileError,
    DependencyResolutionError,
    PackageIntegrityError,
)

__all__ = [
    "PackageManagerError",
    "ManifestError",
    "LockfileError",
    "DependencyResolutionError",
    "PackageIntegrityError",
]
