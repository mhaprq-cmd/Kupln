"""Tests for Kupln registry integration."""

from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from bootstrap.packages.registry import (
    HTTPRegistryProvider,
    PackageMetadata,
    RegistryCache,
    RegistryClientError,
    RegistryConfig,
    validate_package_metadata,
)
from bootstrap.packages.registry.artifacts import (
    ArtifactIntegrityError,
    download_artifact,
)


class RegistryIntegrationTests(unittest.TestCase):
    def test_valid_package_metadata(self) -> None:
        metadata = PackageMetadata(
            name="example",
            version="1.2.3",
            source="test-registry",
            integrity="sha256:placeholder",
        )

        self.assertIs(validate_package_metadata(metadata), metadata)

    def test_invalid_package_version_is_rejected(self) -> None:
        metadata = PackageMetadata(
            name="example",
            version="invalid",
            source="test-registry",
        )

        with self.assertRaises(ValueError):
            validate_package_metadata(metadata)

    def test_registry_config_normalizes_url(self) -> None:
        config = RegistryConfig(
            name="main",
            base_url="https://registry.example.com",
        )

        self.assertEqual(
            config.normalized_base_url,
            "https://registry.example.com/",
        )

    def test_registry_config_rejects_insecure_url(self) -> None:
        with self.assertRaises(ValueError):
            RegistryConfig(
                name="insecure",
                base_url="http://registry.example.com",
            )

    def test_cache_set_get_and_invalidate(self) -> None:
        cache: RegistryCache[str] = RegistryCache()

        cache.set("example@1.2.3", "cached")

        self.assertEqual(cache.get("example@1.2.3"), "cached")
        self.assertTrue(cache.invalidate("example@1.2.3"))
        self.assertIsNone(cache.get("example@1.2.3"))

    def test_client_parses_and_validates_metadata(self) -> None:
        payload = {
            "name": "example",
            "version": "1.2.3",
            "source": "test-registry",
            "dependencies": {},
            "compatibility": {},
        }

        with patch(
            "bootstrap.packages.registry.client.get_bytes",
            return_value=json.dumps(payload).encode("utf-8"),
        ):
            provider = HTTPRegistryProvider(
                "https://registry.example.com"
            )
            metadata = provider.get_package_metadata(
                "example",
                "1.2.3",
            )

        self.assertEqual(metadata.name, "example")
        self.assertEqual(metadata.version, "1.2.3")

    def test_client_rejects_invalid_json(self) -> None:
        with patch(
            "bootstrap.packages.registry.client.get_bytes",
            return_value=b"not-json",
        ):
            provider = HTTPRegistryProvider(
                "https://registry.example.com"
            )

            with self.assertRaises(RegistryClientError):
                provider.get_package_metadata("example", "1.2.3")

    def test_artifact_digest_mismatch_does_not_create_file(self) -> None:
        content = b"test artifact"
        incorrect_digest = hashlib.sha256(
            b"other content"
        ).hexdigest()

        with TemporaryDirectory() as temp_dir:
            destination = Path(temp_dir) / "example.tar"

            with patch(
                "bootstrap.packages.registry.artifacts.get_bytes",
                return_value=content,
            ):
                with self.assertRaises(ArtifactIntegrityError):
                    download_artifact(
                        "https://registry.example.com/example.tar",
                        destination,
                        incorrect_digest,
                    )

            self.assertFalse(destination.exists())

    def test_artifact_download_verifies_digest(self) -> None:
        content = b"verified artifact"
        expected_digest = hashlib.sha256(content).hexdigest()

        with TemporaryDirectory() as temp_dir:
            destination = Path(temp_dir) / "example.tar"

            with patch(
                "bootstrap.packages.registry.artifacts.get_bytes",
                return_value=content,
            ):
                result = download_artifact(
                    "https://registry.example.com/example.tar",
                    destination,
                    expected_digest,
                )

            self.assertEqual(result, destination)
            self.assertEqual(destination.read_bytes(), content)


if __name__ == "__main__":
    unittest.main()
                
