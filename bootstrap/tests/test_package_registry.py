"""Tests for package registry metadata, configuration, cache, client and artifacts."""

import hashlib
import json

import pytest

from bootstrap.packages.registry.artifacts import (
    ArtifactError,
    download_artifact,
)
from bootstrap.packages.registry.cache import RegistryCache
from bootstrap.packages.registry.client import (
    HTTPRegistryProvider,
    RegistryClientError,
)
from bootstrap.packages.registry.config import RegistryConfig
from bootstrap.packages.registry.metadata import (
    validate_package_metadata,
)
from bootstrap.packages.registry.models import PackageMetadata


VALID_SHA256 = hashlib.sha256(b"artifact content").hexdigest()


def valid_metadata(**overrides):
    """Return valid metadata for tests."""
    values = {
        "name": "example",
        "version": "1.2.3",
        "source": "test-registry",
        "artifact_url": "https://registry.example/artifacts/example-1.2.3.tar.gz",
        "integrity": VALID_SHA256,
        "dependencies": {},
        "compatibility": {},
    }
    values.update(overrides)
    return PackageMetadata(**values)


def test_valid_package_metadata():
    metadata = valid_metadata()

    validate_package_metadata(metadata)


def test_invalid_package_version_is_rejected():
    metadata = valid_metadata(version="not-a-version")

    with pytest.raises((ValueError, TypeError)):
        validate_package_metadata(metadata)


def test_invalid_integrity_is_rejected():
    metadata = valid_metadata(integrity="sha256:placeholder")

    with pytest.raises((ValueError, TypeError)):
        validate_package_metadata(metadata)


def test_artifact_url_with_credentials_is_rejected():
    metadata = valid_metadata(
        artifact_url="https://user:password@registry.example/artifact.tar.gz"
    )

    with pytest.raises((ValueError, TypeError)):
        validate_package_metadata(metadata)


def test_registry_config_normalizes_url():
    config = RegistryConfig(
        base_url="https://registry.example/",
    )

    assert config.base_url == "https://registry.example"


@pytest.mark.parametrize(
    "url",
    [
        "http://registry.example",
        "file:///tmp/registry",
        "",
        "https://user:password@registry.example",
    ],
)
def test_registry_config_rejects_insecure_url(url):
    with pytest.raises((ValueError, TypeError)):
        RegistryConfig(base_url=url)


def test_registry_cache_round_trip():
    cache = RegistryCache()
    metadata = valid_metadata()

    cache.set(metadata.name, metadata.version, metadata)
    cached = cache.get(metadata.name, metadata.version)

    assert cached == metadata


def test_registry_cache_missing_entry():
    cache = RegistryCache()

    assert cache.get("missing", "1.0.0") is None


def test_client_parses_and_validates_metadata(monkeypatch):
    payload = {
        "name": "example",
        "version": "1.2.3",
        "source": "test-registry",
    }

    monkeypatch.setattr(
        "bootstrap.packages.registry.client.get_bytes",
        lambda *args, **kwargs: json.dumps(payload).encode("utf-8"),
    )

    client = HTTPRegistryProvider("https://registry.example")

    metadata = client.get_package_metadata("example", "1.2.3")

    assert metadata.name == "example"
    assert metadata.version == "1.2.3"
    assert metadata.source == "test-registry"


def test_client_rejects_invalid_json(monkeypatch):
    monkeypatch.setattr(
        "bootstrap.packages.registry.client.get_bytes",
        lambda *args, **kwargs: b"not-json",
    )

    client = HTTPRegistryProvider("https://registry.example")

    with pytest.raises(RegistryClientError):
        client.get_package_metadata("example", "1.2.3")


def test_client_rejects_non_object_metadata(monkeypatch):
    monkeypatch.setattr(
        "bootstrap.packages.registry.client.get_bytes",
        lambda *args, **kwargs: b"[]",
    )

    client = HTTPRegistryProvider("https://registry.example")

    with pytest.raises(RegistryClientError):
        client.get_package_metadata("example", "1.2.3")


def test_client_rejects_mismatched_package_name(monkeypatch):
    payload = {
        "name": "different-package",
        "version": "1.2.3",
        "source": "test-registry",
    }

    monkeypatch.setattr(
        "bootstrap.packages.registry.client.get_bytes",
        lambda *args, **kwargs: json.dumps(payload).encode("utf-8"),
    )

    client = HTTPRegistryProvider("https://registry.example")

    with pytest.raises(RegistryClientError):
        client.get_package_metadata("example", "1.2.3")


def test_client_rejects_mismatched_version(monkeypatch):
    payload = {
        "name": "example",
        "version": "2.0.0",
        "source": "test-registry",
    }

    monkeypatch.setattr(
        "bootstrap.packages.registry.client.get_bytes",
        lambda *args, **kwargs: json.dumps(payload).encode("utf-8"),
    )

    client = HTTPRegistryProvider("https://registry.example")

    with pytest.raises(RegistryClientError):
        client.get_package_metadata("example", "1.2.3")


def test_client_lists_versions(monkeypatch):
    payload = {"versions": ["1.0.0", "1.1.0", "1.2.3"]}

    monkeypatch.setattr(
        "bootstrap.packages.registry.client.get_bytes",
        lambda *args, **kwargs: json.dumps(payload).encode("utf-8"),
    )

    client = HTTPRegistryProvider("https://registry.example")

    assert client.list_versions("example") == [
        "1.0.0",
        "1.1.0",
        "1.2.3",
    ]


def test_client_rejects_invalid_versions_response(monkeypatch):
    payload = {"versions": ["1.0.0", None]}

    monkeypatch.setattr(
        "bootstrap.packages.registry.client.get_bytes",
        lambda *args, **kwargs: json.dumps(payload).encode("utf-8"),
    )

    client = HTTPRegistryProvider("https://registry.example")

    with pytest.raises(RegistryClientError):
        client.list_versions("example")


def test_artifact_download_verifies_sha256(monkeypatch, tmp_path):
    content = b"artifact content"
    expected_sha256 = hashlib.sha256(content).hexdigest()

    monkeypatch.setattr(
        "bootstrap.packages.registry.artifacts.get_bytes",
        lambda *args, **kwargs: content,
    )

    destination = tmp_path / "artifact.tar.gz"

    result = download_artifact(
        "https://registry.example/artifact.tar.gz",
        destination,
        expected_sha256,
    )

    assert result == destination
    assert destination.read_bytes() == content


def test_artifact_download_rejects_wrong_sha256(monkeypatch, tmp_path):
    monkeypatch.setattr(
        "bootstrap.packages.registry.artifacts.get_bytes",
        lambda *args, **kwargs: b"artifact content",
    )

    destination = tmp_path / "artifact.tar.gz"

    with pytest.raises(ArtifactError):
        download_artifact(
            "https://registry.example/artifact.tar.gz",
            destination,
            "0" * 64,
        )

    assert not destination.exists()


def test_artifact_download_rejects_invalid_sha256(tmp_path):
    with pytest.raises(ValueError):
        download_artifact(
            "https://registry.example/artifact.tar.gz",
            tmp_path / "artifact.tar.gz",
            "sha256:placeholder",
        )


def test_artifact_download_rejects_http_url(tmp_path):
    with pytest.raises(ValueError):
        download_artifact(
            "http://registry.example/artifact.tar.gz",
            tmp_path / "artifact.tar.gz",
            VALID_SHA256,
    )
    
