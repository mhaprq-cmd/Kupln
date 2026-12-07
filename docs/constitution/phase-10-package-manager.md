Phase 10 — Package Manager

Status: Planned
Project: Kupln
Repository: https://github.com/mhaprq-cmd/Kupln

1. Purpose

Phase 10 defines the architecture and initial requirements for the official Kupln Package Manager.

It will eventually manage project dependencies, package versions, dependency resolution, and package integrity.

This document is a specification, not a claim that the package manager has been implemented.

2. Core Requirements

The Package Manager must support, as its architecture develops:

- Project metadata through "kupln.toml".
- Dependency version declarations.
- Deterministic dependency resolution.
- Lock files through "kupln.lock".
- Package integrity verification.
- Clear dependency and configuration errors.
- Integration with Kupln Developer Tools.
- Future integration with the Kupln Registry.

3. Architecture

The Package Manager must remain separate from the compiler and CLI.

It must use documented interfaces and must not duplicate compiler responsibilities.

GitHub may serve as an initial storage provider, but it must not define the permanent architecture of the Kupln Registry.

The core language and essential development capabilities should remain free to use.

4. Security and Validation

The implementation must validate package metadata, versions, checksums, and dependency information.

It must not silently accept corrupted packages or hide dependency-resolution failures.

Existing Project Guard and GitHub Actions protections must remain unchanged unless explicitly authorized.

5. Out of Scope

This phase does not automatically implement a public Registry, cloud hosting, paid services, or a complete package website.

These require separate implementation and verification.

6. Acceptance Criteria

Phase 10 may be closed for its approved scope only when:

- Package metadata and lock-file formats are defined.
- Dependency resolution is deterministic.
- Integrity checks are implemented and tested.
- Errors are reported clearly.
- Developer Tools integration is verified.
- Existing tests and Project Guard pass.
- Documentation matches the actual implementation.

7. Development Rule

Inspect the repository and its previous phases before implementation. Work file by file, validate each change, and never describe planned functionality as completed.

Final Status: Planned — Documentation Baseline.
