"""Tests for Kupln project manifest validation."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from bootstrap.packages.errors import ManifestError
from bootstrap.packages.manifest import (
    PackageManifest,
    load_manifest,
    parse_manifest,
)


VALID_DATA = {
    "package": {
        "name": "sample-app",
        "version": "1.2.3",
    },
    "dependencies": {
        "alpha": "1.0.0",
        "beta": "2.3.4",
    },
}


class PackageManifestTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_directory.cleanup)
        self.root = Path(self.temp_directory.name)

    def test_parse_valid_manifest(self) -> None:
        manifest = parse_manifest(VALID_DATA)

        self.assertEqual(
            manifest,
            PackageManifest(
                name="sample-app",
                version="1.2.3",
                dependencies={
                    "alpha": "1.0.0",
                    "beta": "2.3.4",
                },
            ),
        )

    def test_dependencies_are_sorted_deterministically(self) -> None:
        data = {
            "package": {
                "name": "sample-app",
                "version": "1.0.0",
            },
            "dependencies": {
                "zeta": "1.0.0",
                "alpha": "2.0.0",
            },
        }

        manifest = parse_manifest(data)

        self.assertEqual(
            list(manifest.dependencies),
            ["alpha", "zeta"],
        )

    def test_dependencies_section_is_optional(self) -> None:
        manifest = parse_manifest({
            "package": {
                "name": "sample-app",
                "version": "1.0.0",
            },
        })

        self.assertEqual(manifest.dependencies, {})

    def test_rejects_non_table_root(self) -> None:
        with self.assertRaises(ManifestError):
            parse_manifest([])

    def test_rejects_missing_package_table(self) -> None:
        with self.assertRaises(ManifestError):
            parse_manifest({"dependencies": {}})

    def test_rejects_invalid_package_table(self) -> None:
        with self.assertRaises(ManifestError):
            parse_manifest({"package": "sample-app"})

    def test_rejects_missing_package_name(self) -> None:
        with self.assertRaises(ManifestError):
            parse_manifest({
                "package": {"version": "1.0.0"},
            })

    def test_rejects_invalid_package_name(self) -> None:
        data = {
            "package": {
                "name": "bad name",
                "version": "1.0.0",
            },
        }

        with self.assertRaises(ManifestError):
            parse_manifest(data)

    def test_rejects_invalid_package_version(self) -> None:
        data = {
            "package": {
                "name": "sample-app",
                "version": "latest",
            },
        }

        with self.assertRaises(ManifestError):
            parse_manifest(data)

    def test_rejects_non_exact_dependency_version(self) -> None:
        data = {
            "package": {
                "name": "sample-app",
                "version": "1.0.0",
            },
            "dependencies": {
                "alpha": "*",
            },
        }

        with self.assertRaises(ManifestError):
            parse_manifest(data)

    def test_rejects_invalid_dependency_name(self) -> None:
        data = {
            "package": {
                "name": "sample-app",
                "version": "1.0.0",
            },
            "dependencies": {
                "bad dependency": "1.0.0",
            },
        }

        with self.assertRaises(ManifestError):
            parse_manifest(data)

    def test_rejects_self_dependency(self) -> None:
        data = {
            "package": {
                "name": "sample-app",
                "version": "1.0.0",
            },
            "dependencies": {
                "sample-app": "1.0.0",
            },
        }

        with self.assertRaises(ManifestError):
            parse_manifest(data)

    def test_rejects_non_table_dependencies(self) -> None:
        data = {
            "package": {
                "name": "sample-app",
                "version": "1.0.0",
            },
            "dependencies": ["alpha"],
        }

        with self.assertRaises(ManifestError):
            parse_manifest(data)

    def test_rejects_unknown_top_level_fields(self) -> None:
        data = {
            "package": {
                "name": "sample-app",
                "version": "1.0.0",
            },
            "unknown": True,
        }

        with self.assertRaises(ManifestError):
            parse_manifest(data)

    def test_rejects_unknown_package_fields(self) -> None:
        data = {
            "package": {
                "name": "sample-app",
                "version": "1.0.0",
                "description": "Unsupported for now",
            },
        }

        with self.assertRaises(ManifestError):
            parse_manifest(data)

    def test_load_manifest_from_toml_file(self) -> None:
        path = self.root / "kupln.toml"
        path.write_text(
            '[package]\n'
            'name = "sample-app"\n'
            'version = "1.0.0"\n'
            '\n'
            '[dependencies]\n'
            'alpha = "1.2.3"\n',
            encoding="utf-8",
        )

        manifest = load_manifest(path)

        self.assertEqual(manifest.name, "sample-app")
        self.assertEqual(manifest.version, "1.0.0")
        self.assertEqual(manifest.dependencies, {"alpha": "1.2.3"})

    def test_load_reports_missing_file(self) -> None:
        with self.assertRaisesRegex(ManifestError, "not found"):
            load_manifest(self.root / "missing.toml")

    def test_load_reports_invalid_toml(self) -> None:
        path = self.root / "kupln.toml"
        path.write_text(
            '[package\nname = "sample-app"\n',
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ManifestError, "Invalid TOML"):
            load_manifest(path)

    def test_load_reports_directory_path(self) -> None:
        with self.assertRaisesRegex(ManifestError, "directory"):
            load_manifest(self.root)


if __name__ == "__main__":
    unittest.main()
      
