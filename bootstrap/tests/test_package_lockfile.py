"""Tests for deterministic Kupln package lockfiles."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from bootstrap.packages.errors import LockfileError
from bootstrap.packages.lockfile import (
    LockedDependency,
    PackageLockfile,
    load_lockfile,
    parse_lockfile,
    serialize_lockfile,
    write_lockfile,
)


VALID_DATA = {
    "lockfile_version": 1,
    "package": {
        "name": "sample-app",
        "version": "1.0.0",
    },
    "dependencies": [
        {
            "name": "alpha",
            "version": "1.2.3",
            "sha256": "a" * 64,
        },
        {
            "name": "beta",
            "version": "2.0.0",
            "sha256": "b" * 64,
        },
    ],
}


class PackageLockfileTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_directory.cleanup)
        self.root = Path(self.temp_directory.name)

    def test_parse_valid_lockfile(self) -> None:
        lockfile = parse_lockfile(VALID_DATA)

        self.assertEqual(lockfile.name, "sample-app")
        self.assertEqual(lockfile.version, "1.0.0")
        self.assertEqual(
            [item.name for item in lockfile.dependencies],
            ["alpha", "beta"],
        )

    def test_parse_sorts_dependencies_deterministically(self) -> None:
        data = json.loads(json.dumps(VALID_DATA))
        data["dependencies"].reverse()

        lockfile = parse_lockfile(data)

        self.assertEqual(
            [item.name for item in lockfile.dependencies],
            ["alpha", "beta"],
        )

    def test_rejects_non_object_root(self) -> None:
        with self.assertRaises(LockfileError):
            parse_lockfile([])

    def test_rejects_unknown_or_missing_root_fields(self) -> None:
        data = json.loads(json.dumps(VALID_DATA))
        del data["dependencies"]

        with self.assertRaises(LockfileError):
            parse_lockfile(data)

        data = json.loads(json.dumps(VALID_DATA))
        data["unexpected"] = True

        with self.assertRaises(LockfileError):
            parse_lockfile(data)

    def test_rejects_unsupported_lockfile_version(self) -> None:
        data = json.loads(json.dumps(VALID_DATA))
        data["lockfile_version"] = 2

        with self.assertRaises(LockfileError):
            parse_lockfile(data)

    def test_rejects_boolean_lockfile_version(self) -> None:
        data = json.loads(json.dumps(VALID_DATA))
        data["lockfile_version"] = True

        with self.assertRaises(LockfileError):
            parse_lockfile(data)

    def test_rejects_invalid_package_version(self) -> None:
        data = json.loads(json.dumps(VALID_DATA))
        data["package"]["version"] = "latest"

        with self.assertRaises(LockfileError):
            parse_lockfile(data)

    def test_rejects_invalid_dependency_version(self) -> None:
        data = json.loads(json.dumps(VALID_DATA))
        data["dependencies"][0]["version"] = "1"

        with self.assertRaises(LockfileError):
            parse_lockfile(data)

    def test_rejects_invalid_sha256(self) -> None:
        data = json.loads(json.dumps(VALID_DATA))
        data["dependencies"][0]["sha256"] = "not-a-digest"

        with self.assertRaises(LockfileError):
            parse_lockfile(data)

    def test_rejects_duplicate_dependencies(self) -> None:
        data = json.loads(json.dumps(VALID_DATA))
        data["dependencies"].append(
            json.loads(json.dumps(data["dependencies"][0]))
        )

        with self.assertRaises(LockfileError):
            parse_lockfile(data)

    def test_rejects_self_dependency(self) -> None:
        data = json.loads(json.dumps(VALID_DATA))
        data["dependencies"].append(
            {
                "name": "sample-app",
                "version": "1.0.0",
                "sha256": "c" * 64,
            }
        )

        with self.assertRaises(LockfileError):
            parse_lockfile(data)

    def test_rejects_unknown_dependency_fields(self) -> None:
        data = json.loads(json.dumps(VALID_DATA))
        data["dependencies"][0]["source"] = "unknown"

        with self.assertRaises(LockfileError):
            parse_lockfile(data)

    def test_serialization_is_deterministic(self) -> None:
        lockfile = PackageLockfile(
            name="sample-app",
            version="1.0.0",
            dependencies=(
                LockedDependency("beta", "2.0.0", "b" * 64),
                LockedDependency("alpha", "1.2.3", "a" * 64),
            ),
        )

        first = serialize_lockfile(lockfile)
        second = serialize_lockfile(lockfile)

        self.assertEqual(first, second)
        self.assertTrue(first.endswith("\n"))

        decoded = json.loads(first)
        self.assertEqual(
            [item["name"] for item in decoded["dependencies"]],
            ["alpha", "beta"],
        )

    def test_serialization_rejects_invalid_model(self) -> None:
        lockfile = PackageLockfile(
            name="sample-app",
            version="invalid",
            dependencies=(),
        )

        with self.assertRaises(LockfileError):
            serialize_lockfile(lockfile)

    def test_write_and_load_round_trip(self) -> None:
        path = self.root / "kupln.lock"
        expected = parse_lockfile(VALID_DATA)

        write_lockfile(expected, path)
        actual = load_lockfile(path)

        self.assertEqual(actual, expected)
        self.assertEqual(
            path.read_text(encoding="utf-8"),
            serialize_lockfile(expected),
        )

    def test_load_reports_missing_file(self) -> None:
        path = self.root / "missing.lock"

        with self.assertRaisesRegex(LockfileError, "not found"):
            load_lockfile(path)

    def test_load_reports_invalid_json(self) -> None:
        path = self.root / "kupln.lock"
        path.write_text("{invalid", encoding="utf-8")

        with self.assertRaisesRegex(LockfileError, "Invalid JSON"):
            load_lockfile(path)

    def test_load_reports_invalid_utf8(self) -> None:
        path = self.root / "kupln.lock"
        path.write_bytes(b"\xff\xfe")

        with self.assertRaises(LockfileError):
            load_lockfile(path)


if __name__ == "__main__":
    unittest.main()
