# Phase 10 — Package Manager

**Status: Partially Implemented — Metadata Validation and Core Foundations**

Project: Kupln  
Repository: https://github.com/mhaprq-cmd/Kupln

## 1. Purpose

Phase 10 establishes the architecture and implementation foundations for the official Kupln Package Manager.

The current implementation provides package manifest validation, lockfile validation and serialization, deterministic dependency resolution against explicitly supplied package metadata, SHA-256 integrity utilities, structured package errors, and initial Developer Tools CLI integration.

This phase is not considered fully complete. Package installation, downloadable package distribution, and Registry integration remain unavailable.

## 2. Implemented Capabilities

The repository currently provides the following foundations:

- Project metadata parsing and validation through `kupln.toml`.
- Exact package and dependency version validation.
- Lockfile parsing, validation, deterministic serialization, and file writing through `kupln.lock`.
- Deterministic resolution of direct and transitive dependencies against supplied package metadata.
- Detection of unavailable packages and versions, conflicting versions, dependency cycles, and self-dependencies.
- SHA-256 calculation and verification for bytes and local files.
- Dedicated error types for manifest validation, lockfile validation, dependency resolution, and package integrity.
- CLI validation through `kupln package manifest` and `kupln package lock`.
- Automated tests covering the implemented package-management foundations and CLI validation paths.

These capabilities describe the existing implementation, not a complete package installation or distribution workflow.

## 3. Architecture

The package-management subsystem must remain modular and separate from compiler implementation details.

Its interfaces must allow future integration with the Kupln Developer Tools and Registry without making GitHub, a particular hosting provider, or a specific storage implementation the permanent architectural foundation.

The core language and essential development capabilities should remain free to use.

The package manager must not duplicate compiler responsibilities.

## 4. Manifest and Lockfile

### 4.1 Manifest

The current manifest implementation validates:

- Package name and exact semantic version.
- Declared dependency names and exact versions.
- Supported fields and TOML structure.
- Invalid declarations and self-dependencies.

The current schema is intentionally limited. Additional metadata fields must not be treated as supported unless they are explicitly implemented and tested.

### 4.2 Lockfile

The current lockfile implementation validates:

- Lockfile format version.
- Package name and version.
- Dependency names and exact versions.
- SHA-256 digest syntax.
- Duplicate dependencies and self-dependencies.

Lockfile serialization is deterministic, and writing uses an atomic replacement strategy.

Validating a digest field does not establish that a downloaded package's contents match that digest. Actual package-content verification requires the integrity utilities to be applied to the corresponding bytes or file.

## 5. Dependency Resolution

The current resolver supports exact-version resolution of direct and transitive dependencies against package metadata supplied by the caller.

It returns dependencies in deterministic order and reports missing packages, missing exact versions, conflicting versions, and dependency cycles.

The current resolver does not access a network Registry, discover remote package versions, download dependencies, or install packages.

Version ranges and automatic upgrades are not supported by this implementation.

## 6. Package Integrity and Security

The current integrity utilities calculate and verify SHA-256 digests for byte sequences and local files.

They reject malformed expected digests and report file-access or integrity errors through a dedicated error type.

These utilities provide a foundation for integrity verification. They do not independently establish package authenticity, publisher identity, or trustworthiness.

Digital signatures, publisher verification, Registry security, and end-to-end verification of downloaded package artifacts require separate implementation and testing.

Existing Project Guard and GitHub Actions protections must remain unchanged unless explicitly authorized.

## 7. Developer Tools Integration

The CLI currently supports:

- `kupln package manifest [path]` — validate and report a manifest.
- `kupln package lock [path]` — validate and report a lockfile.

The default filenames are `kupln.toml` and `kupln.lock`, respectively.

The commands report validation errors with a non-success exit code.

The parent command `kupln package` without a supported subcommand remains unavailable for package creation. The CLI does not currently expose a complete dependency-installation, package-download, or publication workflow.

## 8. Out of Scope

The following capabilities must not be described as implemented:

- Package artifact creation and distribution.
- Dependency downloading or installation.
- Network-backed dependency resolution.
- A public Kupln Registry.
- Registry publishing and package website functionality.
- Cloud hosting or paid package services.
- Digital signatures and complete publisher-authentication workflows.
- A complete end-to-end workflow that verifies and installs downloaded packages.

These capabilities require their own implementation, tests, and verification.


## 9. Acceptance Review and Deferred Work

The Phase 10 implementation has been reviewed against the current repository.

The following acceptance items have been completed for the implemented package-management foundations:

- Implement and test manifest validation and lockfile validation.
- Implement deterministic lockfile serialization and atomic file replacement.
- Implement deterministic dependency resolution against explicitly supplied package metadata.
- Implement SHA-256 calculation and verification utilities.
- Provide structured errors for package-management failures.
- Integrate manifest and lockfile validation into the Developer Tools CLI.
- Cover the implemented CLI validation paths with automated tests.
- Update the README to accurately describe the implemented commands and current limitations.
- Review the implemented manifest, lockfile, resolver, integrity, and CLI interfaces for consistency.
- Verify the relevant automated tests and Project Guard results through GitHub Actions.
- Document the boundary between implemented foundations and functionality that remains unavailable.

These results support closing the implemented foundations portion of Phase 10. They do not establish that a complete package manager has been delivered.

The following requirements remain deferred and must not be represented as implemented:

- Package artifact creation and distribution.
- Network-backed dependency resolution.
- Dependency downloading and installation.
- Integration with a public or private Kupln Registry.
- Package publication and registry-hosting workflows.
- Digital signatures and publisher authentication.
- End-to-end verification and installation of downloaded package artifacts.

Deferred requirements must be implemented and validated in their appropriate future phases. Registry integration belongs to Phase 11 and must not be treated as completed by the Phase 10 foundations.

Before proceeding to Phase 11, the updated documentation must pass the repository's required GitHub Actions checks.

Future Registry, hosting, and paid-service work must remain separate from the current Phase 10 implementation scope.


## 10. Development Rule

Inspect the repository before implementation, work one file at a time, and validate every change before proceeding.

Do not describe planned functionality as implemented. Do not declare this phase complete solely because metadata validation or individual tests pass.

**Final Status: Partially Implemented — Metadata Validation and Core Foundations.**
