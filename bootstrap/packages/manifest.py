"""Read and validate Kupln project manifests."""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .errors import ManifestError


_NAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
_VERSION_PATTERN = re.compile(
    r"^(0|[1-9]\d*)\."
    r"(0|[1-9]\d*)\."
    r"(0|[1-9]\d*)"
    r"(?:-[0-9A-Za-z.-]+)?"
    r"(?:\+[0-9A-Za-z.-]+)?$"
)


@dataclass(frozen=True)
class PackageManifest:
    """Validated project metadata and exact dependency versions."""

    name: str
    version: str
    dependencies: dict[str, str]


def _require_table(
    data: dict[str, Any],
    key: str,
) -> dict[str, Any]:
    """Return a required TOML table or raise a clear error."""
    value = data.get(key)

    if not isinstance(value, dict):
        raise ManifestError(
            f"Missing or invalid [{key}] table in kupln.toml."
        )

    return value


def _validate_name(value: Any, field: str) -> str:
    """Validate a package or dependency name."""
    if not isinstance(value, str) or not _NAME_PATTERN.fullmatch(value):
        raise ManifestError(
            f"Invalid {field}: expected a non-empty package name "
            "containing only letters, digits, '.', '_' or '-'."
        )

    return value


def _validate_version(value: Any, field: str) -> str:
    """Validate an exact semantic version."""
    if not isinstance(value, str) or not _VERSION_PATTERN.fullmatch(value):
        raise ManifestError(
            f"Invalid version for {field}: expected an exact "
            "semantic version such as '1.2.3'."
        )

    return value


def parse_manifest(data: dict[str, Any]) -> PackageManifest:
    """Validate decoded TOML data and create a manifest model."""
    if not isinstance(data, dict):
        raise ManifestError("The manifest root must be a TOML table.")

    package = _require_table(data, "package")

    unknown_root_keys = set(data) - {"package", "dependencies"}
    if unknown_root_keys:
        names = ", ".join(sorted(map(str, unknown_root_keys)))
        raise ManifestError(
            f"Unsupported top-level manifest field(s): {names}."
        )

    unknown_package_keys = set(package) - {"name", "version"}
    if unknown_package_keys:
        names = ", ".join(sorted(map(str, unknown_package_keys)))
        raise ManifestError(
            f"Unsupported [package] field(s): {names}."
        )

    name = _validate_name(package.get("name"), "package name")
    version = _validate_version(
        package.get("version"),
        "package",
    )

    raw_dependencies = data.get("dependencies", {})
    if not isinstance(raw_dependencies, dict):
        raise ManifestError(
            "The [dependencies] section must be a TOML table."
        )

    dependencies: dict[str, str] = {}

    for raw_name, raw_version in raw_dependencies.items():
        dependency_name = _validate_name(
            raw_name,
            "dependency name",
        )
        dependency_version = _validate_version(
            raw_version,
            dependency_name,
        )

        if dependency_name == name:
            raise ManifestError(
                f"Package '{name}' cannot depend on itself."
            )

        dependencies[dependency_name] = dependency_version

    return PackageManifest(
        name=name,
        version=version,
        dependencies=dict(sorted(dependencies.items())),
    )


def load_manifest(
    path: str | Path = "kupln.toml",
) -> PackageManifest:
    """Load and validate a Kupln manifest from disk."""
    manifest_path = Path(path)

    try:
        with manifest_path.open("rb") as manifest_file:
            data = tomllib.load(manifest_file)
    except FileNotFoundError as exc:
        raise ManifestError(
            f"Manifest file not found: {manifest_path}"
        ) from exc
    except PermissionError as exc:
        raise ManifestError(
            f"Permission denied reading manifest: {manifest_path}"
        ) from exc
    except IsADirectoryError as exc:
        raise ManifestError(
            f"Manifest path is a directory: {manifest_path}"
        ) from exc
    except tomllib.TOMLDecodeError as exc:
        raise ManifestError(
            f"Invalid TOML in {manifest_path}: {exc}"
        ) from exc
    except OSError as exc:
        raise ManifestError(
            f"Could not read manifest {manifest_path}: {exc}"
        ) from exc

    return parse_manifest(data)
  
