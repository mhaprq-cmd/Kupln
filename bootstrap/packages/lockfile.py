"""Parse, validate, and write deterministic Kupln lockfiles."""

from __future__ import annotations

import json
import os
import re
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .errors import LockfileError


_NAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
_VERSION_PATTERN = re.compile(
    r"^(0|[1-9]\d*)\."
    r"(0|[1-9]\d*)\."
    r"(0|[1-9]\d*)"
    r"(?:-[0-9A-Za-z.-]+)?"
    r"(?:\+[0-9A-Za-z.-]+)?$"
)
_SHA256_PATTERN = re.compile(r"^[a-f0-9]{64}$")
_LOCKFILE_VERSION = 1


@dataclass(frozen=True)
class LockedDependency:
    """A dependency pinned to an exact version and SHA-256 digest."""

    name: str
    version: str
    sha256: str


@dataclass(frozen=True)
class PackageLockfile:
    """Validated package metadata and locked dependencies."""

    name: str
    version: str
    dependencies: tuple[LockedDependency, ...]


def _require_string(
    value: Any,
    field: str,
    pattern: re.Pattern[str],
) -> str:
    """Validate a string against a required pattern."""
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise LockfileError(f"Invalid {field} in kupln.lock.")

    return value


def _require_table(value: Any, field: str) -> dict[str, Any]:
    """Require a JSON object."""
    if not isinstance(value, dict):
        raise LockfileError(f"Invalid {field} in kupln.lock.")

    return value


def parse_lockfile(data: Any) -> PackageLockfile:
    """Validate decoded lockfile JSON and return its data model."""
    root = _require_table(data, "root object")

    if set(root) != {"lockfile_version", "package", "dependencies"}:
        raise LockfileError(
            "kupln.lock must contain only lockfile_version, "
            "package, and dependencies."
        )

    if (
        type(root["lockfile_version"]) is not int
        or root["lockfile_version"] != _LOCKFILE_VERSION
    ):
        raise LockfileError(
            f"Unsupported kupln.lock format version; "
            f"expected {_LOCKFILE_VERSION}."
        )

    package = _require_table(root["package"], "package")
    if set(package) != {"name", "version"}:
        raise LockfileError(
            "The package entry in kupln.lock must contain "
            "only name and version."
        )

    package_name = _require_string(
        package["name"], "package name", _NAME_PATTERN
    )
    package_version = _require_string(
        package["version"], "package version", _VERSION_PATTERN
    )

    raw_dependencies = root["dependencies"]
    if not isinstance(raw_dependencies, list):
        raise LockfileError(
            "The dependencies field in kupln.lock must be a list."
        )

    dependencies: list[LockedDependency] = []
    seen_names: set[str] = set()

    for index, raw_dependency in enumerate(raw_dependencies):
        dependency = _require_table(
            raw_dependency, f"dependency at index {index}"
        )

        if set(dependency) != {"name", "version", "sha256"}:
            raise LockfileError(
                f"Dependency at index {index} must contain "
                "only name, version, and sha256."
            )

        name = _require_string(
            dependency["name"],
            f"dependency name at index {index}",
            _NAME_PATTERN,
        )
        version = _require_string(
            dependency["version"],
            f"version for dependency '{name}'",
            _VERSION_PATTERN,
        )
        sha256 = _require_string(
            dependency["sha256"],
            f"SHA-256 digest for dependency '{name}'",
            _SHA256_PATTERN,
        )

        if name == package_name:
            raise LockfileError(
                f"Package '{package_name}' cannot depend on itself."
            )

        if name in seen_names:
            raise LockfileError(
                f"Duplicate dependency '{name}' in kupln.lock."
            )

        seen_names.add(name)
        dependencies.append(
            LockedDependency(
                name=name,
                version=version,
                sha256=sha256,
            )
        )

    dependencies.sort(key=lambda item: item.name)

    return PackageLockfile(
        name=package_name,
        version=package_version,
        dependencies=tuple(dependencies),
    )


def load_lockfile(
    path: str | Path = "kupln.lock",
) -> PackageLockfile:
    """Load and validate a lockfile encoded as UTF-8 JSON."""
    lockfile_path = Path(path)

    try:
        with lockfile_path.open("r", encoding="utf-8") as lockfile:
            data = json.load(lockfile)
    except FileNotFoundError as exc:
        raise LockfileError(
            f"Lockfile not found: {lockfile_path}"
        ) from exc
    except PermissionError as exc:
        raise LockfileError(
            f"Permission denied reading lockfile: {lockfile_path}"
        ) from exc
    except IsADirectoryError as exc:
        raise LockfileError(
            f"Lockfile path is a directory: {lockfile_path}"
        ) from exc
    except json.JSONDecodeError as exc:
        raise LockfileError(
            f"Invalid JSON in {lockfile_path}: {exc}"
        ) from exc
    except UnicodeDecodeError as exc:
        raise LockfileError(
            f"Lockfile is not valid UTF-8: {lockfile_path}"
        ) from exc
    except OSError as exc:
        raise LockfileError(
            f"Could not read lockfile {lockfile_path}: {exc}"
        ) from exc

    return parse_lockfile(data)


def serialize_lockfile(lockfile: PackageLockfile) -> str:
    """Validate a lockfile model and serialize it deterministically."""
    if not isinstance(lockfile, PackageLockfile):
        raise LockfileError("Expected a PackageLockfile instance.")

    data = {
        "lockfile_version": _LOCKFILE_VERSION,
        "package": {
            "name": lockfile.name,
            "version": lockfile.version,
        },
        "dependencies": [
            {
                "name": dependency.name,
                "version": dependency.version,
                "sha256": dependency.sha256,
            }
            for dependency in sorted(
                lockfile.dependencies, key=lambda item: item.name
            )
        ],
    }

    validated = parse_lockfile(data)
    normalized = {
        "lockfile_version": _LOCKFILE_VERSION,
        "package": {
            "name": validated.name,
            "version": validated.version,
        },
        "dependencies": [
            {
                "name": dependency.name,
                "version": dependency.version,
                "sha256": dependency.sha256,
            }
            for dependency in validated.dependencies
        ],
    }

    return json.dumps(
        normalized,
        ensure_ascii=False,
        indent=2,
    ) + "\n"


def write_lockfile(
    lockfile: PackageLockfile,
    path: str | Path = "kupln.lock",
) -> None:
    """Atomically write a validated, deterministic lockfile."""
    lockfile_path = Path(path)
    content = serialize_lockfile(lockfile)
    temporary_path: str | None = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=lockfile_path.parent,
            prefix=f".{lockfile_path.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = temporary_file.name
            temporary_file.write(content)
            temporary_file.flush()
            os.fsync(temporary_file.fileno())

        os.replace(temporary_path, lockfile_path)
        temporary_path = None

    except OSError as exc:
        raise LockfileError(
            f"Could not write lockfile {lockfile_path}: {exc}"
        ) from exc
    finally:
        if temporary_path is not None:
            try:
                os.unlink(temporary_path)
            except OSError:
                pass

