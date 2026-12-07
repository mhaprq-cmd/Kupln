"""HTTP client for a Kupln package registry."""

from __future__ import annotations

import json
from urllib.parse import quote, urljoin, urlparse

from .metadata import validate_package_metadata
from .models import PackageMetadata
from .provider import RegistryProvider
from .transport import RegistryTransportError, get_bytes


class RegistryClientError(Exception):
    """Raised when registry data cannot be processed."""


class HTTPRegistryProvider:
    """Registry provider backed by a JSON-over-HTTPS API.

    Expected endpoints:
      GET /packages/{name}/{version}
      GET /packages/{name}/versions
    """

    def __init__(
        self,
        base_url: str,
        *,
        timeout: float = 15,
        max_response_bytes: int = 2 * 1024 * 1024,
    ) -> None:
        parsed = urlparse(base_url)

        if parsed.scheme != "https" or not parsed.netloc:
            raise ValueError("Registry base URL must use HTTPS.")

        if parsed.query or parsed.fragment:
            raise ValueError(
                "Registry base URL must not contain a query or fragment."
            )

        self._base_url = base_url.rstrip("/") + "/"
        self._timeout = timeout
        self._max_response_bytes = max_response_bytes

        if timeout <= 0:
            raise ValueError("Timeout must be greater than zero.")

        if max_response_bytes <= 0:
            raise ValueError(
                "Response size limit must be greater than zero."
            )

    @property
    def name(self) -> str:
        """Return the provider's stable identifier."""
        return "http-json"

    def _get_json(self, endpoint: str) -> object:
        url = urljoin(self._base_url, endpoint)

        try:
            raw = get_bytes(
                url,
                timeout=self._timeout,
                max_response_bytes=self._max_response_bytes,
            )
        except (RegistryTransportError, ValueError) as exc:
            raise RegistryClientError(
                f"Registry request failed: {exc}"
            ) from exc

        try:
            return json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise RegistryClientError(
                "Registry returned invalid UTF-8 JSON."
            ) from exc

    def get_package_metadata(
        self,
        package_name: str,
        version: str,
    ) -> PackageMetadata:
        """Retrieve and validate metadata for an exact package version."""
        if not package_name or not version:
            raise ValueError("Package name and version are required.")

        endpoint = (
            f"packages/{quote(package_name, safe='')}/"
            f"{quote(version, safe='')}"
        )
        payload = self._get_json(endpoint)

        if not isinstance(payload, dict):
            raise RegistryClientError(
                "Package metadata must be a JSON object."
            )

        try:
            metadata = PackageMetadata(
                name=payload["name"],
                version=payload["version"],
                source=payload["source"],
                artifact_url=payload.get("artifact_url"),
                integrity=payload.get("integrity"),
                dependencies=payload.get("dependencies", {}),
                compatibility=payload.get("compatibility", {}),
            )
            return validate_package_metadata(metadata)
        except (KeyError, TypeError, ValueError) as exc:
            raise RegistryClientError(
                f"Invalid package metadata: {exc}"
            ) from exc

    def list_versions(self, package_name: str) -> list[str]:
        """Return the available versions for a package."""
        if not package_name:
            raise ValueError("Package name is required.")

        endpoint = (
            f"packages/{quote(package_name, safe='')}/versions"
        )
        payload = self._get_json(endpoint)

        if not isinstance(payload, dict):
            raise RegistryClientError(
                "Version response must be a JSON object."
            )

        versions = payload.get("versions")
        if not isinstance(versions, list):
            raise RegistryClientError(
                "Version response must contain a list named 'versions'."
            )

        if not all(
            isinstance(version, str) and version
            for version in versions
        ):
            raise RegistryClientError(
                "Version list contains an invalid entry."
            )

        return versions
      
