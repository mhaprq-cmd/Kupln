"""Kupln command-line developer tools.

This CLI exposes only capabilities backed by the current
bootstrap implementation. It does not claim to generate
executables, execute Kupln programs, or create distributable
packages.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import fields, is_dataclass
from enum import Enum
from pathlib import Path
from typing import Any

from bootstrap.host.source_loader import (
    SourceLoadError,
    load_source,
)
from bootstrap.ir.lowering import IRLoweringError
from bootstrap.lexer.lexer import LexerError
from bootstrap.packages.errors import (
    LockfileError,
    ManifestError,
)
from bootstrap.packages.lockfile import load_lockfile
from bootstrap.packages.manifest import load_manifest
from bootstrap.parser.parser import ParserError
from bootstrap.pipeline import analyze_source, compile_to_ir
from bootstrap.semantic.analyzer import SemanticAnalysisError
from bootstrap.types.declaration_checker import TypeCheckError


EXIT_SUCCESS = 0
EXIT_ARGUMENT_ERROR = 2
EXIT_OPERATION_ERROR = 1
EXIT_UNAVAILABLE = 3

VERSION_UNAVAILABLE = (
    "Kupln CLI version: unavailable "
    "(version metadata is not configured)"
)

UNAVAILABLE_COMMANDS = {
    "build": (
        "Executable generation is unavailable because a compiler "
        "backend has not been implemented."
    ),
    "run": (
        "Program execution is unavailable because a Kupln runtime "
        "or execution backend has not been implemented."
    ),
    "test": (
        "Kupln source-test execution is unavailable. The existing "
        "repository tests validate the Python bootstrap, not tests "
        "written in Kupln."
    ),
    "package": (
        "Distributable package creation is unavailable because the "
        "package format and artifact-generation subsystem are not "
        "implemented. Manifest and lockfile validation are available "
        "through 'package manifest' and 'package lock'."
    ),
    "publish": (
        "Publishing is unavailable because the package publishing "
        "and Registry integration are not implemented."
    ),
    "format": (
        "Formatting is unavailable because the Kupln formatter "
        "and its formatting rules are not implemented."
    ),
    "lint": (
        "Linting is unavailable because a dedicated Kupln linter "
        "and its rules are not implemented."
    ),
    "debug": (
        "Debugging is unavailable because a supported execution "
        "engine and debugging facilities are not implemented."
    ),
}


def _serialize(value: Any) -> Any:
    """Convert supported IR model values into JSON-compatible data."""
    if is_dataclass(value) and not isinstance(value, type):
        return {
            item.name: _serialize(getattr(value, item.name))
            for item in fields(value)
        }

    if isinstance(value, Enum):
        return value.name

    if isinstance(value, tuple):
        return [_serialize(item) for item in value]

    if isinstance(value, list):
        return [_serialize(item) for item in value]

    if isinstance(value, dict):
        return {
            str(key): _serialize(item)
            for key, item in value.items()
        }

    return value


def _build_parser() -> argparse.ArgumentParser:
    """Create the documented initial CLI command structure."""
    parser = argparse.ArgumentParser(
        prog="kupln",
        description=(
            "Kupln Developer Tools: inspect supported source, "
            "generate the supported intermediate representation, "
            "and validate package metadata files."
        ),
        epilog=(
            "Supported commands: check, ir, and package manifest/lock "
            "validation. Other listed commands remain unavailable."
        ),
    )
    parser.add_argument(
        "--version",
        action="version",
        version=VERSION_UNAVAILABLE,
        help="show version metadata status and exit",
    )

    commands = parser.add_subparsers(
        dest="command",
        metavar="COMMAND",
    )

    check_parser = commands.add_parser(
        "check",
        help="parse, type-check, and semantically analyze a .kpl file",
        description=(
            "Validate a Kupln source file using the existing "
            "bootstrap analysis pipeline."
        ),
    )
    check_parser.add_argument(
        "source",
        help="path to a Kupln .kpl source file",
    )

    ir_parser = commands.add_parser(
        "ir",
        help="analyze a .kpl file and print its supported IR as JSON",
        description=(
            "Generate the currently supported platform-independent "
            "intermediate representation. This does not generate "
            "an executable."
        ),
    )
    ir_parser.add_argument(
        "source",
        help="path to a Kupln .kpl source file",
    )

    package_parser = commands.add_parser(
        "package",
        help=(
            "validate package metadata; artifact creation remains "
            "unavailable"
        ),
        description=UNAVAILABLE_COMMANDS["package"],
    )
    package_parser.set_defaults(unavailable_command="package")

    package_commands = package_parser.add_subparsers(
        dest="package_action",
        metavar="PACKAGE_ACTION",
    )

    manifest_parser = package_commands.add_parser(
        "manifest",
        help="validate a kupln.toml manifest",
        description=(
            "Load and validate package metadata and exact dependency "
            "version declarations. This does not download dependencies."
        ),
    )
    manifest_parser.add_argument(
        "path",
        nargs="?",
        default="kupln.toml",
        help="manifest path (default: kupln.toml)",
    )
    manifest_parser.set_defaults(
        unavailable_command=None,
        package_action="manifest",
    )

    lock_parser = package_commands.add_parser(
        "lock",
        help="validate a kupln.lock lockfile",
        description=(
            "Load and validate the lockfile format, pinned versions, "
            "and SHA-256 digest fields. This does not install packages "
            "or verify downloaded package contents."
        ),
    )
    lock_parser.add_argument(
        "path",
        nargs="?",
        default="kupln.lock",
        help="lockfile path (default: kupln.lock)",
    )
    lock_parser.set_defaults(
        unavailable_command=None,
        package_action="lock",
    )

    for command, description in UNAVAILABLE_COMMANDS.items():
        if command == "package":
            continue

        planned_parser = commands.add_parser(
            command,
            help=f"planned command; currently unavailable ({command})",
            description=description,
        )
        planned_parser.set_defaults(unavailable_command=command)

    return parser


def _load_source_text(path: str) -> tuple[Path, str]:
    """Load and validate a source file through the existing host API."""
    source_file = load_source(path)
    return source_file.path, source_file.content


def _run_check(source_path: str) -> int:
    """Validate source through the existing analysis pipeline."""
    path, source = _load_source_text(source_path)
    analyze_source(source)
    print(f"PASS: source analysis succeeded: {path}")
    return EXIT_SUCCESS


def _run_ir(source_path: str) -> int:
    """Generate and print supported IR without claiming executable output."""
    path, source = _load_source_text(source_path)
    module = compile_to_ir(source)

    print(
        json.dumps(
            {
                "source": str(path),
                "output_kind": "kupln-ir",
                "executable_generated": False,
                "module": _serialize(module),
            },
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
    )
    return EXIT_SUCCESS


def _run_package_manifest(manifest_path: str) -> int:
    """Validate and report a project manifest."""
    manifest = load_manifest(manifest_path)

    print("PASS: package manifest is valid")
    print(f"Path: {Path(manifest_path)}")
    print(f"Package: {manifest.name}@{manifest.version}")
    print(f"Direct dependencies: {len(manifest.dependencies)}")

    for name, version in manifest.dependencies.items():
        print(f"  {name}@{version}")

    return EXIT_SUCCESS


def _run_package_lockfile(lockfile_path: str) -> int:
    """Validate and report a package lockfile."""
    lockfile = load_lockfile(lockfile_path)

    print("PASS: package lockfile is valid")
    print(f"Path: {Path(lockfile_path)}")
    print(f"Package: {lockfile.name}@{lockfile.version}")
    print(f"Locked dependencies: {len(lockfile.dependencies)}")

    for dependency in lockfile.dependencies:
        print(
            f"  {dependency.name}@{dependency.version} "
            f"sha256={dependency.sha256}"
        )

    return EXIT_SUCCESS


def main(argv: list[str] | None = None) -> int:
    """Run the CLI and return its documented process exit code."""
    parser = _build_parser()
    arguments = parser.parse_args(argv)

    if arguments.command is None:
        parser.print_help()
        return EXIT_ARGUMENT_ERROR

    unavailable_command = getattr(
        arguments,
        "unavailable_command",
        None,
    )
    if unavailable_command is not None:
        print(
            f"UNAVAILABLE: {unavailable_command}: "
            f"{UNAVAILABLE_COMMANDS[unavailable_command]}",
            file=sys.stderr,
        )
        return EXIT_UNAVAILABLE

    try:
        if arguments.command == "check":
            return _run_check(arguments.source)

        if arguments.command == "ir":
            return _run_ir(arguments.source)

        if arguments.command == "package":
            if arguments.package_action == "manifest":
                return _run_package_manifest(arguments.path)

            if arguments.package_action == "lock":
                return _run_package_lockfile(arguments.path)

        print(
            f"ERROR: unsupported command: {arguments.command}",
            file=sys.stderr,
        )
        return EXIT_ARGUMENT_ERROR

    except (
        SourceLoadError,
        LexerError,
        ParserError,
        TypeCheckError,
        SemanticAnalysisError,
        IRLoweringError,
        ManifestError,
        LockfileError,
    ) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return EXIT_OPERATION_ERROR
    except OSError as exc:
        print(f"ERROR: file operation failed: {exc}", file=sys.stderr)
        return EXIT_OPERATION_ERROR
    except Exception as exc:
        print(
            f"ERROR: internal CLI failure: "
            f"{type(exc).__name__}: {exc}",
            file=sys.stderr,
        )
        return EXIT_OPERATION_ERROR


if __name__ == "__main__":
    raise SystemExit(main())
