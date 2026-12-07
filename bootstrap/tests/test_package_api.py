"""Tests for the public Kupln package-manager API."""

from __future__ import annotations

import unittest

from bootstrap import packages
from bootstrap.packages.errors import (
    DependencyResolutionError,
    LockfileError,
    ManifestError,
    PackageIntegrityError,
    PackageManagerError,
)


class PackageManagerAPITests(unittest.TestCase):
    def test_package_manager_errors_are_exported(self) -> None:
        expected_exports = {
            "PackageManagerError": PackageManagerError,
            "ManifestError": ManifestError,
            "LockfileError": LockfileError,
            "DependencyResolutionError": DependencyResolutionError,
            "PackageIntegrityError": PackageIntegrityError,
        }

        for name, expected_type in expected_exports.items():
            with self.subTest(name=name):
                self.assertIs(getattr(packages, name), expected_type)
                self.assertIn(name, packages.__all__)

    def test_all_exports_are_unique(self) -> None:
        self.assertEqual(
            len(packages.__all__),
            len(set(packages.__all__)),
        )

    def test_all_exports_exist(self) -> None:
        for name in packages.__all__:
            with self.subTest(name=name):
                self.assertTrue(hasattr(packages, name))

    def test_package_errors_share_common_base(self) -> None:
        error_types = (
            ManifestError,
            LockfileError,
            DependencyResolutionError,
            PackageIntegrityError,
        )

        for error_type in error_types:
            with self.subTest(error_type=error_type.__name__):
                self.assertTrue(
                    issubclass(error_type, PackageManagerError)
                )


if __name__ == "__main__":
    unittest.main()
                                      
