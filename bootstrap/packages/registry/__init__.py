"""Kupln package registry integration.

Public exports for registry configuration, metadata, providers,
HTTP access, artifact downloads, and metadata caching.
"""

from .artifacts import (
    ArtifactDownloadError,
    ArtifactError,
    ArtifactIntegrityError,
    download_artifact,
)
from .cache import RegistryCache
from .client import HTTPRegistryProvider, RegistryClientError
from .config import RegistryConfig
from .errors import (
    RegistryAuthenticationError,
    RegistryAuthorizationError,
    RegistryCompatibilityError,
    RegistryConfigurationError,
    RegistryError,
    RegistryHTTPStatusError,
    RegistryIntegrityError,
    RegistryMetadataError,
    RegistryNetworkError,
    RegistryNotFoundError,
)
from .metadata import validate_package_metadata
from .models import PackageMetadata
from .provider import RegistryProvider
from .transport import (
    RegistryHTTPError,
    RegistryTransportError,
    get_bytes,
)

__all__ = [
    "ArtifactDownloadError",
    "ArtifactError",
    "ArtifactIntegrityError",
    "HTTPRegistryProvider",
    "PackageMetadata",
    "RegistryAuthenticationError",
    "RegistryAuthorizationError",
    "RegistryCache",
    "RegistryClientError",
    "RegistryCompatibilityError",
    "RegistryConfig",
    "RegistryConfigurationError",
    "RegistryError",
    "RegistryHTTPError",
    "RegistryHTTPStatusError",
    "RegistryIntegrityError",
    "RegistryMetadataError",
    "RegistryNetworkError",
    "RegistryNotFoundError",
    "RegistryProvider",
    "RegistryTransportError",
    "download_artifact",
    "get_bytes",
    "validate_package_metadata",
]
