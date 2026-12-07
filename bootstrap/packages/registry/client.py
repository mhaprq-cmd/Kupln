"""HTTP client for a Kupln package registry."""

from __future__ import annotations

import json
import math
from urllib.parse import quote, urljoin, urlparse

from .metadata import validate_package_metadata
from .models import PackageMetadata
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
        if not isinstance(base_url, str) or not base_url.strip():
            raise ValueError("Registry URL must be a non-empty string.")

        parsed = urlparse(base_url)

        try:
            valid_port = parsed.port is None or (
                1 <= parsed.port <= 65535
            )
        except ValueError:
            valid_port = False

        if (
            parsed.scheme != "https"
            or not parsed.hostname
            or not valid_port
        ):
            raise ValueError("Registry URL must use a valid HTTPS URL.")

        if parsed.username is not None or parsed.password is not None:
            raise ValueError("Registry URL must not contain credentials.")

        if parsed.query or parsed.fragment:
            raise ValueError(
                "Registry URL must not contain a query or fragment."
            )

        if (
            not isinstance(timeout, (int, float))
            or isinstance(timeout, bool)
            or not math.isfinite(timeout)
            or timeout <= 0
        ):
            raise ValueError(
                "Registry timeout must be a positive finite number."
            )

        if (
            not isinstance(max_response_bytes, int)
            or isinstance(max_response_bytes, bool)
            or max_response_bytes <= 0
        ):
            raise ValueError(
                "Maximum response size must be a positive integer."
            )

        self._base_url = base_url.rstrip("/") + "/"
        self._timeout = timeout
        self._max_response_bytes = max_response_bytes

    @property
    def name(self) -> str:
        """Return the provider's stable identifier."""
        return "http-json"

    @staticmethod
    def _validate_lookup_value(value: str, field: str) -> None:
        """Validate a package name or exact version lookup value."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field} must be a non-empty string.")

    def _get_json(self, endpoint: str) -> object:
        """Fetch an endpoint and decode its UTF-8 JSON response."""
        if not isinstance(endpoint, str) or not endpoint:
            raise RegistryClientError(
                "Registry endpoint must be a non-empty string."
            )

        url = urljoin(self._base_url, endpoint)
        base = urlparse(self._base_url)
        target = urlparse(url)

        # Requests must stay on the configured HTTPS origin.
        try:
            same_origin = (
                target.scheme == base.scheme
                and target.hostname == base.hostname
                and target.port == base.port
            )
        except ValueError:
            same_origin = False

        if (
            not same_origin
            or target.username is not None
            or target.password is not None
        ):
            raise RegistryClientError(
                "Registry endpoint must remain on the configured HTTPS origin."
            )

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

        if not isinstance(raw, bytes):
            raise RegistryClientError(
                "Registry transport returned an invalid response."
            )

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
        self._validate_lookup_value(package_name, "Package name")
        self._validate_lookup_value(version, "Package version")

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

            validate_package_metadata(metadata)

            if metadata.name != package_name:
                raise ValueError(
                    "Registry package name does not match the requested name."
                )

            if metadata.version != version:
                raise ValueError(
                    "Registry package version does not match the requested version."
                )

            return metadata

        except (KeyError, TypeError, ValueError) as exc:
            raise RegistryClientError(
                f"Invalid package metadata: {exc}"
            ) from exc

    def list_versions(self, package_name: str) -> list[str]:
        """Return the available versions for a package."""
        self._validate_lookup_value(package_name, "Package name")

        endpoint = f"packages/{quote(package_name, safe='')}/versions"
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
            isinstance(version, str) and version.strip()
            for version in versions
        ):
            raise RegistryClientError(
                "Version list contains an invalid entry."
            )

        return versions
            
