"""Tests for Kupln package integrity verification."""

from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path

from bootstrap.packages.errors import PackageIntegrityError
from bootstrap.packages.integrity import (
    calculate_file_sha256,
    calculate_sha256,
    require_valid_file_sha256,
    require_valid_sha256,
    verify_file_sha256,
    verify_sha256,
)


class PackageIntegrityTests(unittest.TestCase):
    def test_calculates_sha256_for_bytes(self) -> None:
        data = b"Kupln package integrity"

        self.assertEqual(
            calculate_sha256(data),
            hashlib.sha256(data).hexdigest(),
        )

    def test_calculates_sha256_for_empty_bytes(self) -> None:
        self.assertEqual(
            calculate_sha256(b""),
            hashlib.sha256(b"").hexdigest(),
        )

    def test_rejects_non_bytes_input(self) -> None:
        with self.assertRaisesRegex(
            PackageIntegrityError,
            "must be bytes",
        ):
            calculate_sha256("not bytes")  # type: ignore[arg-type]

    def test_verifies_matching_digest(self) -> None:
        data = b"verified package"
        expected = hashlib.sha256(data).hexdigest()

        self.assertTrue(verify_sha256(data, expected))

    def test_rejects_mismatching_digest(self) -> None:
        data = b"original package"
        expected = hashlib.sha256(b"modified package").hexdigest()

        self.assertFalse(verify_sha256(data, expected))

    def test_rejects_malformed_digest(self) -> None:
        with self.assertRaisesRegex(
            PackageIntegrityError,
            "64 lowercase hexadecimal",
        ):
            verify_sha256(b"data", "invalid")

    def test_rejects_uppercase_digest(self) -> None:
        data = b"package"
        expected = hashlib.sha256(data).hexdigest().upper()

        with self.assertRaises(PackageIntegrityError):
            verify_sha256(data, expected)

    def test_require_valid_sha256_accepts_matching_digest(self) -> None:
        data = b"trusted package"
        expected = hashlib.sha256(data).hexdigest()

        require_valid_sha256(data, expected)

    def test_require_valid_sha256_rejects_mismatch(self) -> None:
        data = b"actual content"
        expected = hashlib.sha256(b"other content").hexdigest()

        with self.assertRaisesRegex(
            PackageIntegrityError,
            "verification failed",
        ):
            require_valid_sha256(data, expected)

    def test_calculates_file_sha256(self) -> None:
        data = b"package file contents"

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "package.bin"
            path.write_bytes(data)

            self.assertEqual(
                calculate_file_sha256(path),
                hashlib.sha256(data).hexdigest(),
            )

    def test_verifies_matching_file_digest(self) -> None:
        data = b"verified file contents"
        expected = hashlib.sha256(data).hexdigest()

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "package.bin"
            path.write_bytes(data)

            self.assertTrue(verify_file_sha256(path, expected))

    def test_rejects_mismatching_file_digest(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "package.bin"
            path.write_bytes(b"actual file contents")

            expected = hashlib.sha256(b"different contents").hexdigest()

            self.assertFalse(verify_file_sha256(path, expected))

    def test_require_valid_file_sha256_accepts_matching_digest(
        self,
    ) -> None:
        data = b"trusted file"
        expected = hashlib.sha256(data).hexdigest()

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "package.bin"
            path.write_bytes(data)

            require_valid_file_sha256(path, expected)

    def test_require_valid_file_sha256_rejects_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "package.bin"
            path.write_bytes(b"unexpected contents")

            expected = hashlib.sha256(b"expected contents").hexdigest()

            with self.assertRaisesRegex(
                PackageIntegrityError,
                "verification failed",
            ):
                require_valid_file_sha256(path, expected)

    def test_missing_file_raises_integrity_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.bin"

            with self.assertRaisesRegex(
                PackageIntegrityError,
                "not found",
            ):
                calculate_file_sha256(path)

    def test_directory_path_raises_integrity_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(
                PackageIntegrityError,
                "directory",
            ):
                calculate_file_sha256(directory)


if __name__ == "__main__":
    unittest.main()
  
