Phase 11 — Registry Integration

Status: Planned
Project: Kupln

1. Purpose

Phase 11 defines the architecture for integrating the Kupln Package Manager with the official Kupln Registry.

This document defines the intended design, not a claim that Registry integration is implemented.

2. Core Requirements

The integration must define:

- Registry endpoints and metadata formats.
- Package and version discovery.
- Package metadata retrieval.
- Compatibility with "kupln.toml" and "kupln.lock".
- Clear network, missing-package, and invalid-metadata errors.
- A future path for package downloading and publication.

3. Architecture

Registry communication must remain separate from the compiler and core package-resolution logic.

GitHub may be used as an initial provider, but must not become a permanent dependency of the Registry architecture.

The design must allow future Registry providers without requiring changes to the language core.

4. Security

Registry metadata must be validated before use.

Package integrity verification must use the existing Phase 10 foundations where applicable.

Checksums alone do not prove publisher identity. Authentication, digital signatures, and publisher verification require explicit implementation and testing.

5. Scope Boundaries

This phase does not claim that remote discovery, downloading, installation, publication, authentication, or signature verification already work.

These capabilities must be implemented and verified separately before being described as available.

Existing Project Guard and GitHub Actions protections must remain unchanged unless explicitly authorized.

6. Acceptance Criteria

The approved scope may be considered complete when:

- Registry interfaces and metadata contracts are documented.
- Phase 10 integration boundaries are defined.
- Invalid or unavailable Registry responses have clear error behavior.
- Security and integrity responsibilities are documented.
- Tests verify implemented integration behavior.
- Documentation matches the actual repository state.

Final Status: Planned — Documentation Baseline.
