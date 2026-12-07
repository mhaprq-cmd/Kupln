"""Tests for deterministic Kupln dependency resolution."""

from __future__ import annotations

import unittest

from bootstrap.packages.errors import DependencyResolutionError
from bootstrap.packages.manifest import PackageManifest
from bootstrap.packages.resolver import (
    ResolvedDependency,
    resolve_dependencies,
)


class PackageResolverTests(unittest.TestCase):
    def make_manifest(
        self,
        dependencies: dict[str, str] | None = None,
    ) -> PackageManifest:
        return PackageManifest(
            name="sample-app",
            version="1.0.0",
            dependencies=dependencies or {},
        )

    def test_resolves_direct_dependencies(self) -> None:
        manifest = self.make_manifest({
            "beta": "2.0.0",
            "alpha": "1.0.0",
        })
        available = {
            "alpha": {"1.0.0": {}},
            "beta": {"2.0.0": {}},
        }

        result = resolve_dependencies(manifest, available)

        self.assertEqual(
            result,
            (
                ResolvedDependency("alpha", "1.0.0"),
                ResolvedDependency("beta", "2.0.0"),
            ),
        )

    def test_resolves_transitive_dependencies(self) -> None:
        manifest = self.make_manifest({
            "alpha": "1.0.0",
        })
        available = {
            "alpha": {
                "1.0.0": {"beta": "2.0.0"},
            },
            "beta": {
                "2.0.0": {"gamma": "3.0.0"},
            },
            "gamma": {
                "3.0.0": {},
            },
        }

        result = resolve_dependencies(manifest, available)

        self.assertEqual(
            result,
            (
                ResolvedDependency("alpha", "1.0.0"),
                ResolvedDependency("beta", "2.0.0"),
                ResolvedDependency("gamma", "3.0.0"),
            ),
        )

    def test_result_order_is_deterministic(self) -> None:
        manifest = self.make_manifest({
            "zeta": "1.0.0",
            "alpha": "1.0.0",
        })
        available = {
            "zeta": {"1.0.0": {}},
            "alpha": {"1.0.0": {}},
        }

        first = resolve_dependencies(manifest, available)
        second = resolve_dependencies(manifest, available)

        self.assertEqual(first, second)
        self.assertEqual(
            [item.name for item in first],
            ["alpha", "zeta"],
        )

    def test_empty_dependencies_return_empty_result(self) -> None:
        result = resolve_dependencies(self.make_manifest(), {})

        self.assertEqual(result, ())

    def test_rejects_unavailable_package(self) -> None:
        manifest = self.make_manifest({
            "missing": "1.0.0",
        })

        with self.assertRaisesRegex(
            DependencyResolutionError,
            "unavailable",
        ):
            resolve_dependencies(manifest, {})

    def test_rejects_unavailable_exact_version(self) -> None:
        manifest = self.make_manifest({
            "alpha": "2.0.0",
        })
        available = {
            "alpha": {"1.0.0": {}},
        }

        with self.assertRaisesRegex(
            DependencyResolutionError,
            "Exact version 2.0.0",
        ):
            resolve_dependencies(manifest, available)

    def test_rejects_conflicting_transitive_versions(self) -> None:
        manifest = self.make_manifest({
            "alpha": "1.0.0",
            "gamma": "2.0.0",
        })
        available = {
            "alpha": {
                "1.0.0": {"beta": "1.0.0"},
            },
            "beta": {
                "1.0.0": {},
            },
            "gamma": {
                "2.0.0": {"beta": "2.0.0"},
            },
            "beta": {
                "1.0.0": {},
                "2.0.0": {},
            },
        }

        with self.assertRaisesRegex(
            DependencyResolutionError,
            "Version conflict for 'beta'",
        ):
            resolve_dependencies(manifest, available)

    def test_rejects_dependency_cycles(self) -> None:
        manifest = self.make_manifest({
            "alpha": "1.0.0",
        })
        available = {
            "alpha": {
                "1.0.0": {"beta": "1.0.0"},
            },
            "beta": {
                "1.0.0": {"alpha": "1.0.0"},
            },
        }

        with self.assertRaisesRegex(
            DependencyResolutionError,
            "Dependency cycle detected",
        ):
            resolve_dependencies(manifest, available)

    def test_rejects_self_dependency(self) -> None:
        manifest = self.make_manifest({
            "sample-app": "1.0.0",
        })

        with self.assertRaisesRegex(
            DependencyResolutionError,
            "cannot depend on itself",
        ):
            resolve_dependencies(manifest, {})

    def test_rejects_invalid_manifest_argument(self) -> None:
        with self.assertRaisesRegex(
            DependencyResolutionError,
            "PackageManifest",
        ):
            resolve_dependencies(None, {})  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
          
