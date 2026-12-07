"""Configuration models for Kupln package registries."""

from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlparse


@dataclass(frozen=True)
class RegistryConfig:
    """Validated configuration for one package registry."""

    name: str
    base_url: str
    timeout: float = 15.0
    max_response_bytes: int = 2 * 1024 * 1024

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Registry name must not be empty.")

        if not isinstance(self.base_url, str):
            raise ValueError("Registry URL must be a string.")

        parsed = urlparse(self.base_url)

        if parsed.scheme != "https" or not parsed.netloc:
            raise ValueError("Registry URL must use HTTPS.")

        if parsed.username is not None or parsed.password is not None:
            raise ValueError("Registry URL must not contain credentials.")

        if parsed.query or parsed.fragment:
            raise ValueError(
                "Registry URL must not contain a query or fragment."
            )

        if not isinstance(self.timeout, (int, float)) or self.timeout <= 0:
            raise ValueError("Registry timeout must be greater than zero.")

        if (
            not isinstance(self.max_response_bytes, int)
            or isinstance(self.max_response_bytes, bool)
            or self.max_response_bytes <= 0
        ):
            raise ValueError(
                "Maximum response size must be a positive integer."
            )

    @property
    def normalized_base_url(self) -> str:
        """Return the registry URL with exactly one trailing slash."""
        return self.base_url.rstrip("/") + "/"
          
