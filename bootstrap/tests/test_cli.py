"""Tests for the Kupln command-line developer tools."""

from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from bootstrap.cli import (
    EXIT_ARGUMENT_ERROR,
    EXIT_OPERATION_ERROR,
    EXIT_SUCCESS,
    EXIT_UNAVAILABLE,
    main,
)


VALID_SOURCE = (
    "function add(left: Int, right: Int): Int { "
    "return left + right; "
    "}"
)

TYPE_ERROR_SOURCE = (
    'function broken(): Int { '
    'return "hello"; '
    '}'
)

SEMANTIC_ERROR_SOURCE = (
    "class Alpha extends Beta {} "
    "class Beta extends Alpha {}"
)

VALID_MANIFEST = (
    "[package]\n"
    'name = "sample-app"\n'
    'version = "1.0.0"\n'
    "\n"
    "[dependencies]\n"
    'alpha = "1.2.3"\n'
)

VALID_LOCKFILE = {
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
    ],
}


class CLITests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_directory.cleanup)
        self.root = Path(self.temp_directory.name)

    def write_source(
        self,
        content: str,
        filename: str = "sample.kpl",
    ) -> Path:
        path = self.root / filename
        path.write_text(content, encoding="utf-8")
        return path

    def write_manifest(
        self,
        content: str = VALID_MANIFEST,
        filename: str = "kupln.toml",
    ) -> Path:
        path = self.root / filename
        path.write_text(content, encoding="utf-8")
        return path

    def write_lockfile(
        self,
        data: dict | str | None = None,
        filename: str = "kupln.lock",
    ) -> Path:
        path = self.root / filename

        if data is None:
            content = json.dumps(VALID_LOCKFILE)
        elif isinstance(data, str):
            content = data
        else:
            content = json.dumps(data)

        path.write_text(content, encoding="utf-8")
        return path

    def invoke(
        self,
        arguments: list[str],
    ) -> tuple[int, str, str]:
        stdout = io.StringIO()
        stderr = io.StringIO()

        with (
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(stderr),
        ):
            try:
                result = main(arguments)
            except SystemExit as exc:
                result = (
                    exc.code
                    if isinstance(exc.code, int)
                    else EXIT_OPERATION_ERROR
                )

        return result, stdout.getvalue(), stderr.getvalue()

    def test_no_command_prints_help_and_returns_error(self) -> None:
        result, stdout, stderr = self.invoke([])

        self.assertEqual(result, EXIT_ARGUMENT_ERROR)
        self.assertIn("usage:", stdout)
        self.assertEqual(stderr, "")

    def test_help_lists_supported_and_planned_commands(self) -> None:
        result, stdout, stderr = self.invoke(["--help"])

        self.assertEqual(result, EXIT_SUCCESS)
        self.assertIn("check", stdout)
        self.assertIn("ir", stdout)
        self.assertIn("build", stdout)
        self.assertIn("package", stdout)
        self.assertEqual(stderr, "")

    def test_version_does_not_invent_a_release_number(self) -> None:
        result, stdout, stderr = self.invoke(["--version"])

        self.assertEqual(result, EXIT_SUCCESS)
        self.assertIn("version: unavailable", stdout)
        self.assertEqual(stderr, "")

    def test_check_accepts_valid_source(self) -> None:
        source_path = self.write_source(VALID_SOURCE)

        result, stdout, stderr = self.invoke(
            ["check", str(source_path)]
        )

        self.assertEqual(result, EXIT_SUCCESS)
        self.assertIn("PASS: source analysis succeeded", stdout)
        self.assertEqual(stderr, "")

    def test_check_reports_missing_source_file(self) -> None:
        missing_path = self.root / "missing.kpl"

        result, stdout, stderr = self.invoke(
            ["check", str(missing_path)]
        )

        self.assertEqual(result, EXIT_OPERATION_ERROR)
        self.assertEqual(stdout, "")
        self.assertIn("ERROR:", stderr)
        self.assertIn("not found", stderr)

    def test_check_rejects_wrong_file_extension(self) -> None:
        source_path = self.write_source(
            VALID_SOURCE,
            "sample.txt",
        )

        result, stdout, stderr = self.invoke(
            ["check", str(source_path)]
        )

        self.assertEqual(result, EXIT_OPERATION_ERROR)
        self.assertEqual(stdout, "")
        self.assertIn(".kpl", stderr)

    def test_check_propagates_syntax_errors(self) -> None:
        source_path = self.write_source("function broken( {")

        result, stdout, stderr = self.invoke(
            ["check", str(source_path)]
        )

        self.assertEqual(result, EXIT_OPERATION_ERROR)
        self.assertEqual(stdout, "")
        self.assertIn("ERROR:", stderr)

    def test_check_propagates_type_errors(self) -> None:
        source_path = self.write_source(TYPE_ERROR_SOURCE)

        result, stdout, stderr = self.invoke(
            ["check", str(source_path)]
        )

        self.assertEqual(result, EXIT_OPERATION_ERROR)
        self.assertEqual(stdout, "")
        self.assertIn("ERROR:", stderr)
        self.assertNotIn("PASS:", stdout)

    def test_ir_propagates_type_errors(self) -> None:
        source_path = self.write_source(TYPE_ERROR_SOURCE)

        result, stdout, stderr = self.invoke(
            ["ir", str(source_path)]
        )

        self.assertEqual(result, EXIT_OPERATION_ERROR)
        self.assertEqual(stdout, "")
        self.assertIn("ERROR:", stderr)

    def test_check_propagates_semantic_errors(self) -> None:
        source_path = self.write_source(SEMANTIC_ERROR_SOURCE)

        result, stdout, stderr = self.invoke(
            ["check", str(source_path)]
        )

        self.assertEqual(result, EXIT_OPERATION_ERROR)
        self.assertEqual(stdout, "")
        self.assertIn("ERROR:", stderr)
        self.assertNotIn("PASS:", stdout)

    def test_ir_propagates_semantic_errors(self) -> None:
        source_path = self.write_source(SEMANTIC_ERROR_SOURCE)

        result, stdout, stderr = self.invoke(
            ["ir", str(source_path)]
        )

        self.assertEqual(result, EXIT_OPERATION_ERROR)
        self.assertEqual(stdout, "")
        self.assertIn("ERROR:", stderr)

    def test_ir_outputs_valid_json_and_does_not_claim_executable(self) -> None:
        source_path = self.write_source(VALID_SOURCE)

        result, stdout, stderr = self.invoke(
            ["ir", str(source_path)]
        )

        self.assertEqual(result, EXIT_SUCCESS)
        self.assertEqual(stderr, "")

        output = json.loads(stdout)
        self.assertEqual(output["output_kind"], "kupln-ir")
        self.assertFalse(output["executable_generated"])
        self.assertEqual(
            output["module"]["functions"][0]["name"],
            "add",
        )

    def test_ir_propagates_unsupported_construct_errors(self) -> None:
        source_path = self.write_source("class Alpha {}")

        result, stdout, stderr = self.invoke(
            ["ir", str(source_path)]
        )

        self.assertEqual(result, EXIT_OPERATION_ERROR)
        self.assertEqual(stdout, "")
        self.assertIn("ERROR:", stderr)
        self.assertIn("Unsupported top-level construct", stderr)

    def test_package_manifest_accepts_valid_file(self) -> None:
        manifest_path = self.write_manifest()

        result, stdout, stderr = self.invoke(
            ["package", "manifest", str(manifest_path)]
        )

        self.assertEqual(result, EXIT_SUCCESS)
        self.assertIn("PASS: package manifest is valid", stdout)
        self.assertIn("Package: sample-app@1.0.0", stdout)
        self.assertIn("Direct dependencies: 1", stdout)
        self.assertIn("alpha@1.2.3", stdout)
        self.assertEqual(stderr, "")

    def test_package_manifest_reports_missing_file(self) -> None:
        missing_path = self.root / "missing.toml"

        result, stdout, stderr = self.invoke(
            ["package", "manifest", str(missing_path)]
        )

        self.assertEqual(result, EXIT_OPERATION_ERROR)
        self.assertEqual(stdout, "")
        self.assertIn("ERROR:", stderr)
        self.assertIn("not found", stderr)

    def test_package_manifest_rejects_invalid_file(self) -> None:
        manifest_path = self.write_manifest(
            '[package]\nname = "sample-app"\nversion = "invalid"\n'
        )

        result, stdout, stderr = self.invoke(
            ["package", "manifest", str(manifest_path)]
        )

        self.assertEqual(result, EXIT_OPERATION_ERROR)
        self.assertEqual(stdout, "")
        self.assertIn("ERROR:", stderr)
        self.assertNotIn("PASS:", stdout)

    def test_package_lock_accepts_valid_file(self) -> None:
        lockfile_path = self.write_lockfile()

        result, stdout, stderr = self.invoke(
            ["package", "lock", str(lockfile_path)]
        )

        self.assertEqual(result, EXIT_SUCCESS)
        self.assertIn("PASS: package lockfile is valid", stdout)
        self.assertIn("Package: sample-app@1.0.0", stdout)
        self.assertIn("Locked dependencies: 1", stdout)
        self.assertIn(f"sha256={'a' * 64}", stdout)
        self.assertEqual(stderr, "")

    def test_package_lock_reports_missing_file(self) -> None:
        missing_path = self.root / "missing.lock"

        result, stdout, stderr = self.invoke(
            ["package", "lock", str(missing_path)]
        )

        self.assertEqual(result, EXIT_OPERATION_ERROR)
        self.assertEqual(stdout, "")
        self.assertIn("ERROR:", stderr)
        self.assertIn("not found", stderr)

    def test_package_lock_rejects_invalid_file(self) -> None:
        invalid_data = {
            "lockfile_version": 1,
            "package": {
                "name": "sample-app",
                "version": "1.0.0",
            },
            "dependencies": [
                {
                    "name": "alpha",
                    "version": "1.2.3",
                    "sha256": "invalid-digest",
                },
            ],
        }
        lockfile_path = self.write_lockfile(invalid_data)

        result, stdout, stderr = self.invoke(
            ["package", "lock", str(lockfile_path)]
        )

        self.assertEqual(result, EXIT_OPERATION_ERROR)
        self.assertEqual(stdout, "")
        self.assertIn("ERROR:", stderr)
        self.assertNotIn("PASS:", stdout)

    def test_package_commands_use_default_filenames(self) -> None:
        self.write_manifest()
        self.write_lockfile()

        previous_directory = Path.cwd()
        try:
            import os

            os.chdir(self.root)

            manifest_result, manifest_stdout, manifest_stderr = self.invoke(
                ["package", "manifest"]
            )
            lock_result, lock_stdout, lock_stderr = self.invoke(
                ["package", "lock"]
            )
        finally:
            os.chdir(previous_directory)

        self.assertEqual(manifest_result, EXIT_SUCCESS)
        self.assertIn("PASS: package manifest is valid", manifest_stdout)
        self.assertEqual(manifest_stderr, "")

        self.assertEqual(lock_result, EXIT_SUCCESS)
        self.assertIn("PASS: package lockfile is valid", lock_stdout)
        self.assertEqual(lock_stderr, "")

    def test_unavailable_command_returns_unavailable_exit_code(self) -> None:
        result, stdout, stderr = self.invoke(["build"])

        self.assertEqual(result, EXIT_UNAVAILABLE)
        self.assertEqual(stdout, "")
        self.assertIn("UNAVAILABLE: build:", stderr)
        self.assertIn("backend", stderr)

    def test_unavailable_commands_do_not_claim_success(self) -> None:
        commands = (
            "run",
            "test",
            "package",
            "publish",
            "format",
            "lint",
            "debug",
        )

        for command in commands:
            with self.subTest(command=command):
                result, stdout, stderr = self.invoke([command])

                self.assertEqual(result, EXIT_UNAVAILABLE)
                self.assertEqual(stdout, "")
                self.assertIn(
                    f"UNAVAILABLE: {command}:",
                    stderr,
                )

    def test_missing_source_argument_is_rejected(self) -> None:
        result, stdout, stderr = self.invoke(["check"])

        self.assertEqual(result, EXIT_ARGUMENT_ERROR)
        self.assertEqual(stdout, "")
        self.assertIn("usage:", stderr)


if __name__ == "__main__":
    unittest.main()
                                  
