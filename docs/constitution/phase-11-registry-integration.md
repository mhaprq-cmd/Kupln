# Phase 11 — Registry Integration

Status: Planned — Architecture and Integration Contract

Project: Kupln

## 1. Purpose

Phase 11 defines the architecture and integration contracts for connecting the Kupln Package Manager to package registries and external dependency sources.

The design must support the future growth of Kupln without requiring every project to use the same registry, build system, programming language, or dependency source.

This document defines requirements and intended architecture. It does not claim that all described capabilities are implemented.

## 2. Core Requirements

The integration architecture must define:

- Registry provider interfaces and metadata contracts.
- Package and version discovery.
- Package metadata retrieval and validation.
- Compatibility with `kupln.toml` and `kupln.lock`.
- Explicit handling of missing packages, unavailable versions, network failures, timeouts, and invalid metadata.
- Artifact download and integrity verification requirements.
- A future path for package installation and publication.
- Optional integration with external build systems and libraries from other programming languages.
- Security boundaries for registry access, artifact integrity, and publisher verification.

## 3. Registry Provider Architecture

Registry communication must be separated from the package resolver, compiler, and Kupln language core.

The architecture must support multiple registry providers through a defined interface rather than hard-coding a single service into the language.

GitHub may serve as an optional initial provider, but Kupln must not depend permanently on GitHub or any other specific hosting platform.

The provider interface should define the operations and data contracts required to:

- Discover packages.
- Retrieve package metadata and available versions.
- Retrieve metadata for a specific package version.
- Locate downloadable artifacts.
- Report provider-specific failures through consistent package-manager errors.

Adding another compatible provider should not require rewriting the compiler or the core dependency-resolution algorithm.

## 4. Package Metadata and Version Compatibility

Registry metadata must have a documented, validated schema.

The integration must preserve compatibility with the existing `kupln.toml` manifest and `kupln.lock` lockfile foundations.

Package identity, version, source, artifact location, integrity information, and any required compatibility metadata must have clearly defined representations before they are used by the package manager.

The initial implementation must respect the current exact-version dependency model. Version ranges, automatic upgrades, and other version-selection policies must not be assumed to exist unless separately implemented and tested.

The resolver must remain separate from registry transport. It should consume validated package metadata supplied by an appropriate provider rather than performing network requests directly.

Lockfiles should support reproducible dependency selection and record the information required by the implemented locking model. They must not contain credentials, access tokens, private keys, or other secrets.

## 5. External Build Systems

Gradle and other external build systems must remain optional integrations, not mandatory components of the Kupln language.

A Kupln project may use Gradle when its target platform, dependencies, or build process benefits from it. Projects that do not need Gradle must not be forced to install or use it merely to use Kupln.

The architecture should allow future adapters or integration mechanisms for external build tools without making a particular build system part of the language core.

External build-tool execution must have explicit configuration, error handling, and documented requirements. Any required tool must be detected or reported clearly rather than assumed to be available.

Documenting this integration does not mean that Gradle invocation, build-file generation, or external build execution is already implemented.

## 6. Cross-Language Dependencies

Kupln should be designed to consume libraries written in other programming languages when the target platform, artifact format, runtime, and interoperability mechanism support them.

Potential dependencies may include Java, Kotlin, and other languages, subject to the compatibility of their compiled artifacts and runtime requirements.

Cross-language support must not imply that every foreign library can be imported or executed automatically.

For each supported integration path, the implementation and documentation must define the applicable requirements, including:

- Supported artifact formats and dependency sources.
- Target platform and runtime compatibility.
- Required runtimes, toolchains, or external build systems.
- Transitive dependency resolution.
- API and ABI compatibility at language boundaries.
- Required interop adapters, bindings, or generated interfaces.
- Build-time and runtime failure behavior.

Cross-language dependency support must be implemented and tested for each claimed integration path. A library being available in a registry is not, by itself, proof that Kupln can use it.

## 7. Downloading and Installation

The architecture must distinguish package discovery, metadata retrieval, artifact downloading, integrity verification, and installation as separate responsibilities.

Downloads must use explicit timeouts and handle interrupted transfers, unavailable artifacts, and other network failures safely.

Downloaded artifacts must be verified against trusted integrity metadata before being accepted for installation.

Installation must not be described as atomic, reproducible, or secure unless the corresponding behavior has been implemented and tested.

Remote discovery, downloading, and installation are not considered available merely because their interfaces or contracts have been documented.

## 8. Security

Registry metadata must be validated before it influences dependency resolution or artifact handling.

The package manager must distinguish between:

- Metadata validation.
- Artifact integrity verification.
- Publisher identity verification.
- Authentication and authorization.
- Digital signature verification.

Checksums can detect differences between an artifact and its expected digest, but they do not independently prove who published the artifact or whether its metadata came from a trusted publisher.

Publisher authentication, trusted signing keys, signature verification, and trust policies require explicit designs and implementations before they can be claimed as supported.

Credentials and private keys must not be stored in package manifests, lockfiles, or published package metadata. Authentication secrets must be handled through an appropriate secure mechanism when authenticated registry access is implemented.

External build tools and downloaded dependencies must not be treated as trusted solely because they are referenced by a manifest or hosted by a known service.

## 9. Error Handling and Reliability

The registry integration must provide consistent, actionable errors for at least the following conditions:

- Registry unavailable or unreachable.
- Network timeout or interrupted transfer.
- Package not found.
- Requested version unavailable.
- Invalid or unsupported metadata.
- Incompatible package or artifact format.
- Integrity verification failure.
- Missing external build tool or incompatible runtime, where applicable.
- Unsupported cross-language interoperability requirements.

Errors should identify the failing operation and relevant package or provider without exposing credentials or other sensitive information.

Where multiple providers are supported, provider-specific failures must be distinguishable without leaking provider-specific implementation details into the language core.

## 10. Testing Requirements

Tests must verify implemented behavior rather than merely confirm that interfaces or documentation exist.

Depending on the implementation scope, tests should cover:

- Valid and invalid registry metadata.
- Package and exact-version discovery.
- Compatibility with manifest and lockfile data.
- Resolver behavior using validated provider metadata.
- Missing packages and unavailable versions.
- Network failures, timeouts, and interrupted downloads.
- Artifact integrity verification and rejection of mismatched artifacts.
- Provider independence and consistent error behavior.
- Optional external build-tool integration.
- Supported cross-language dependency paths and their compatibility boundaries.
- Protection against credentials being written into manifests or lockfiles.

Tests must not require live network services when deterministic local fixtures or controlled test providers can verify the same behavior.

## 11. Scope Boundaries

This phase establishes the architecture and contracts needed for Registry integration.

It does not claim that the following capabilities are already implemented:

- A production-ready public Kupln Registry.
- Remote package discovery or version retrieval.
- Registry-backed dependency resolution.
- Package downloading or installation.
- Package publication.
- Publisher authentication or signature verification.
- Gradle invocation or general external build-system integration.
- Automatic support for arbitrary Java, Kotlin, or other foreign-language libraries.
- Version ranges, automatic upgrades, or universal cross-platform compatibility.

Each capability must be implemented, tested, and documented before it is presented as available.

Existing Project Guard and GitHub Actions protections must remain unchanged unless explicitly authorized.

## 12. Acceptance Criteria

The architecture baseline for this phase is acceptable when:

- Registry provider interfaces and metadata contracts are documented.
- Multiple providers are supported by the intended architecture without permanent dependence on one hosting platform.
- Boundaries between registry access, dependency resolution, and the language core are explicit.
- Integration requirements for `kupln.toml` and `kupln.lock` are documented.
- Gradle and other external build systems are explicitly optional.
- Cross-language dependency support is bounded by documented runtime and interoperability requirements.
- Download, integrity, authentication, and publisher-verification responsibilities are clearly separated.
- Expected errors and security requirements are documented.
- Acceptance tests are defined for each implemented integration capability.
- Documentation accurately reflects the actual repository state.
- Existing Project Guard and CI protections remain intact.

## Final Status

Planned — Architecture and Integration Contract.

Registry integration, external build-tool execution, downloading, installation, publication, authentication, and cross-language interoperability must not be considered implemented until their respective code and tests demonstrate the claimed behavior.
