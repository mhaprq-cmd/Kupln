"""Tests for Kupln registry integration."""

from __future__ import annotations

import hashlib
import json

import pytest

from bootstrap.packages.registry import (
    HTTPRegistryProvider,
    PackageMetadata,
    RegistryCache,
    RegistryConfig,
    validate_package_metadata,
)
from bootstrap.packages.registry.artifacts import (
    ArtifactIntegrityError,
    download_artifact,
)


def test_valid_package_metadata() -> None:
    metadata = PackageMetadata(
        name="example",
        version="1.2.3",
        source="test-registry",
        integrity="sha256:placeholder",
    )

    assert validate_package_metadata(metadata) is metadata


def test_invalid_package_version_is_rejected() -> None:
    metadata = PackageMetadata(
        name="example",
        version="invalid",
        source="test-registry",
    )

    with pytest.raises(ValueError):
        validate_package_metadata(metadata)


def test_registry_config_normalizes_url() -> None:
    config = RegistryConfig(
        name="main",
        base_url="https://registry.example.com",
    )

    assert config.normalized_base_url == (
        "https://registry.example.com/"
    )


def test_registry_config_rejects_insecure_url() -> None:
    with pytest.raises(ValueError):
        RegistryConfig(
            name="insecure",
            base_url="http://registry.example.com",
        )


def test_cache_set_get_and_invalidate() -> None:
    cache: RegistryCache[str] = RegistryCache()

    cache.set("example@1.2.3", "cached")

    assert cache.get("example@1.2.3") == "cached"
    assert cache.invalidate("example@1.2.3")
    assert cache.get("example@1.2.3") is None


def test_client_parses_and_validates_metadata(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import bootstrap.packages.registry.client as client_module

    payload = {
        "name": "example",
        "version": "1.2.3",
        "source": "test-registry",
        "dependencies": {},
        "compatibility": {},
    }

    monkeypatch.setattr(
        client_module,
        "get_bytes",
        lambda *args, **kwargs: json.dumps(payload).encode("utf-8"),
    )

    provider = HTTPRegistryProvider(
        "https://registry.example.com"
    )
    metadata = provider.get_package_metadata("example", "1.2.3")

    assert metadata.name == "example"
    assert metadata.version == "1.2.3"


def test_client_rejects_invalid_json(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import bootstrap.packages.registry.client as client_module

    monkeypatch.setattr(
        client_module,
        "get_bytes",
        lambda *args, **kwargs: b"not-json",
    )

    provider = HTTPRegistryProvider(
        "https://registry.example.com"
    )

    from bootstrap.packages.registry import RegistryClientError

    with pytest.raises(RegistryClientError):
        provider.get_package_metadata("example", "1.2.3")


def test_artifact_digest_mismatch_does_not_create_file(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
) -> None:
    import bootstrap.packages.registry.artifacts as artifact_module

    content = b"test artifact"

    monkeypatch.setattr(
        artifact_module,
        "get_bytes",
        lambda *args, **kwargs: content,
    )

    destination = tmp_path / "example.tar"
    incorrect_digest = hashlib.sha256(b"other content").hexdigest()

    with pytest.raises(ArtifactIntegrityError):
        download_artifact(
            "https://registry.example.com/example.tar",
            destination,
            incorrect_digest,
        )

    assert not destination.exists()


def test_artifact_download_verifies_digest(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
) -> None:
    import bootstrap.packages.registry.artifacts as artifact_module

    content = b"verified artifact"

    monkeypatch.setattr(
        artifact_module,
        "get_bytes",
        lambda *args, **kwargs: content,
    )

    destination = tmp_path / "example.tar"
    expected_digest = hashlib.sha256(content).hexdigest()

    result = download_artifact(
        "https://registry.example.com/example.tar",
        destination,
        expected_digest,
    )

    assert result == destination
    assert destination.read_bytes() == content
