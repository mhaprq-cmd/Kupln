"""Resolve exact package dependencies deterministically."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from .errors import DependencyResolutionError
from .manifest import PackageManifest


@dataclass(frozen=True)
class ResolvedDependency:
    """A dependency resolved to one exact version."""

    name: str
    version: str


def resolve_dependencies(
    manifest: PackageManifest,
    available_packages: Mapping[
        str,
        Mapping[str, Mapping[str, str]],
    ],
) -> tuple[ResolvedDependency, ...]:
    """Resolve direct and transitive dependencies deterministically.

    ``available_packages`` maps package names to exact versions, then
    maps each version to its own dependency-name/version declarations.

    Example:
        {
            "alpha": {
                "1.0.0": {"beta": "2.0.0"},
            },
            "beta": {
                "2.0.0": {},
            },
        }

    Every requested version must exist exactly. Version ranges,
    automatic upgrades, and network access are not supported.
    """
    if not isinstance(manifest, PackageManifest):
        raise DependencyResolutionError(
            "Expected a valid PackageManifest instance."
        )

    resolved: dict[str, str] = {}
    visiting: list[str] = []

    def resolve_package(name: str, version: str) -> None:
        """Resolve one package and recursively resolve its dependencies."""
        if name == manifest.name:
            raise DependencyResolutionError(
                f"Package '{manifest.name}' cannot depend on itself."
            )

        existing_version = resolved.get(name)
        if existing_version is not None:
            if existing_version != version:
                raise DependencyResolutionError(
                    f"Version conflict for '{name}': "
                    f"requested {version}, "
                    f"but {existing_version} was already selected."
                )
            return

        if name in visiting:
            cycle_start = visiting.index(name)
            cycle = visiting[cycle_start:] + [name]
            raise DependencyResolutionError(
                "Dependency cycle detected: " + " -> ".join(cycle)
            )

        package_versions = available_packages.get(name)
        if not isinstance(package_versions, Mapping):
            raise DependencyResolutionError(
                f"Package '{name}' is unavailable."
            )

        package_dependencies = package_versions.get(version)
        if not isinstance(package_dependencies, Mapping):
            raise DependencyResolutionError(
                f"Exact version {version} of package '{name}' "
                "is unavailable."
            )

        visiting.append(name)

        try:
            for dependency_name in sorted(package_dependencies):
                dependency_version = package_dependencies[dependency_name]

                if (
                    not isinstance(dependency_name, str)
                    or not isinstance(dependency_version, str)
                ):
                    raise DependencyResolutionError(
                        f"Invalid dependency declaration in "
                        f"'{name}@{version}'."
                    )

                resolve_package(
                    dependency_name,
                    dependency_version,
                )

            resolved[name] = version
        finally:
            visiting.pop()

    for dependency_name, dependency_version in sorted(
        manifest.dependencies.items()
    ):
        try:
            resolve_package(
                dependency_name,
                dependency_version,
            )
        except DependencyResolutionError as exc:
            raise DependencyResolutionError(
                f"Could not resolve dependency "
                f"'{dependency_name}@{dependency_version}': {exc}"
            ) from exc

    return tuple(
        ResolvedDependency(name=name, version=version)
        for name, version in sorted(resolved.items())
  )
          
