Kupln

Kupln (كوبلن) is a general-purpose, native-first programming language and developer platform designed to make application development simple, powerful, safe, and scalable.

Kupln is not an Android framework, WebView wrapper, scripting layer, or frontend-only technology.

It is intended to become a complete programming language ecosystem with its own compiler, runtime, SDKs, standard library, package manager, registry, development tools, and native platform backends.

---

1. Vision

Kupln is being designed as a complete programming language and toolchain rather than as a thin layer over another programming language.

The long-term goal is:

Kupln Source Code
        ↓
Kupln Toolchain
        ↓
Kupln Runtime / Platform Integration
        ↓
Native Platform Capabilities
        ↓
Application

A developer should be able to write an application using Kupln without needing to understand the internal implementation of every target platform.

For example, application code may express operations such as:

open camera
access contacts
send a network request
open an application
store data
play audio
display a UI

Kupln tools are responsible for translating these high-level language and platform abstractions into the appropriate native operations supported by the target platform.

The developer should work with Kupln APIs and abstractions rather than being forced to manually implement platform-specific internals for every operation.

---

2. Core Principle

Kupln follows one fundamental rule:

«Build the language and its foundations first, build the tools that execute and develop the language second, and only then build the application ecosystem on top of those tools.»

The project therefore does not begin by building sample applications, Android applications, Web applications, or other end-user products.

The first objective is to create Kupln itself and the complete foundation required to use it.

---

3. What the Kupln Project Produces

The Kupln repository is primarily responsible for producing the Kupln language ecosystem and its developer tools.

The project is expected to contain and eventually produce:

- Kupln compiler
- Kupln runtime
- Kupln standard library
- Kupln SDK
- Kupln command-line tools
- Kupln package manager
- Kupln package format
- Kupln Registry integration
- Kupln Language Server Protocol implementation
- formatter
- linter
- debugger
- testing tools
- build tools
- diagnostics system
- platform SDKs
- native platform bridges
- interoperability and FFI tooling
- development and validation tools
- Project Guard
- bootstrap toolchain
- eventually, a self-hosted Kupln toolchain

The repository itself is not an application repository.

---

4. Kupln Toolchain

The Kupln Toolchain is the collection of tools required to develop, validate, build, run, test, debug, package, and distribute Kupln software.

The conceptual architecture is:

                    Kupln
                      │
              ┌───────┴────────┐
              ↓                ↓
          Language          Toolchain
                              │
        ┌─────────┬───────────┼───────────┐
        ↓         ↓           ↓           ↓
     Compiler   Runtime      SDKs       Tools
        │         │           │           │
        └─────────┴───────────┴───────────┘
                          ↓
                    Platform Backends
                          ↓
                 Native Platform APIs

The Toolchain must remain modular.

No single external technology is allowed to become the identity or architectural foundation of Kupln.

External technologies may be used internally during bootstrap or backend implementation when technically appropriate, but Kupln's language model, specifications, package model, and developer experience remain controlled by Kupln.

---

5. Compiler

The Kupln compiler is responsible for transforming Kupln source code into executable target representations.

The intended compiler pipeline is:

.kpl Source
    ↓
Lexer
    ↓
Parser
    ↓
AST
    ↓
Semantic Analysis
    ↓
Type Checking
    ↓
HIR
    ↓
Kupln IR
    ↓
Optimization
    ↓
Platform Backend
    ↓
Target Output

The Kupln Intermediate Representation must remain independent of any specific operating system or device platform.

This allows the same language core to support multiple targets.

---

6. Runtime

The Kupln Runtime provides the execution foundations required by compiled Kupln programs.

It will eventually cover areas such as:

- memory management
- ownership and references
- task execution
- asynchronous operations
- concurrency
- error propagation
- strings
- collections
- runtime metadata
- platform integration
- resource management

The runtime must be designed for safety and performance.

It must not make Kupln dependent on a single external runtime such as the JVM or .NET runtime.

---

7. SDK

The Kupln SDK is the official development interface through which Kupln programs interact with capabilities provided by supported platforms and services.

The SDK architecture must separate:

Kupln API
    ↓
Kupln Platform Abstraction
    ↓
Target Backend
    ↓
Native Platform API

Examples of possible capabilities include:

- camera
- microphone
- notifications
- filesystem
- networking
- contacts
- Bluetooth
- location
- sensors
- graphics
- audio
- application lifecycle
- storage
- permissions
- accessibility

The exact implementation is platform-specific, but the public Kupln programming model should remain consistent whenever the underlying capability can reasonably be abstracted.

---

8. Platform Independence

The Kupln language core must not be designed around Android.

Android is the first major native application target, but it is only one backend.

The long-term architecture includes independent support for:

- Android
- iOS
- Windows
- Linux
- macOS
- Web/WASM
- additional targets as the platform evolves

The architecture must therefore avoid embedding platform-specific assumptions inside the language core.

---

9. Native Development

Kupln is native-first.

The project does not use WebView or PWA technology as a substitute for native application development.

When Kupln supports a native platform, the target backend should integrate with the platform's actual native capabilities.

For Android, the goal is real native Android application development.

For iOS, the goal is real native iOS application development.

For desktop systems, the goal is native or platform-appropriate compiled applications.

For Web, WebAssembly and appropriate web technologies may be used as an independent backend.

---

10. Programming Language

Kupln is a general-purpose programming language.

Its design combines:

- procedural programming
- object-oriented programming
- functional programming

Core language characteristics include:

- static typing
- type inference
- explicit type annotations
- generics
- Unicode identifiers
- immutable and mutable bindings
- classes
- structs
- records
- interfaces
- functions
- lambdas
- higher-order functions
- ownership and memory safety
- exception handling
- Result
- Option
- asynchronous programming
- structured concurrency

The language syntax and semantics will be formally specified before production compiler implementation expands significantly.

---

11. Memory Safety

Kupln is designed to be memory-safe by default.

The memory model will use ownership and borrowing principles together with automatic resource management.

The architecture is intended to prevent classes of problems such as:

- use-after-free
- double-free
- invalid references
- unsafe shared mutable state
- data races where they can be prevented statically

Low-level control remains an architectural goal, but unsafe operations must be explicit and controlled.

---

12. Concurrency and Async

Concurrency is a first-class part of Kupln.

The architecture includes:

- async
- await
- tasks
- structured concurrency
- cancellation
- task hierarchies
- channels
- synchronization
- safe shared state
- error propagation

Concurrency rules must be designed together with the memory and ownership system.

They must not be added later as an unrelated library feature.

---

13. Interoperability

Kupln includes a general Interoperability / FFI architecture.

Potential interoperability targets include:

- C
- C++
- Rust
- Java
- Kotlin
- Swift
- Objective-C
- native ABIs
- platform-specific APIs

These are interoperability targets, not dependencies that define the Kupln language.

The FFI architecture must preserve safety boundaries and clearly distinguish safe Kupln code from externally controlled or unsafe interfaces.

---

14. Package Management

Kupln will have an official package manager.

A Kupln project will eventually use project metadata similar in concept to:

kupln.toml

and dependency locking through:

kupln.lock

The package system must support:

- dependencies
- versions
- transitive dependencies
- deterministic resolution
- lock files
- checksums
- integrity verification
- package metadata
- platform requirements
- optional dependencies
- development dependencies
- compatibility rules

---

15. Kupln Registry

Kupln will have an official Registry architecture independent of GitHub.

The Registry is responsible for package metadata, versions, dependencies, integrity information, and distribution coordination.

GitHub may be used as an initial storage backend, but GitHub is not the architectural identity of the Kupln Registry.

The architecture must allow future storage backends without breaking the package manager or existing projects.

The future Kupln package website will act as a frontend over the Registry rather than forcing users to navigate to the underlying storage provider.

---

16. Developer Tools

Kupln will provide official developer tools, including:

kupln
├── build
├── run
├── test
├── package
├── publish
├── format
├── lint
├── debug
└── other development commands

The exact CLI interface will be formally defined during toolchain development.

Kupln does not require a dedicated IDE.

Any capable editor or development environment should be able to work with Kupln source files.

LSP support will provide advanced editor integration.

---

17. Project Guard

Project Guard is a fundamental part of the Kupln development architecture.

It is not merely a build script.

Project Guard is the project's continuous validation and protection system.

Its purpose is to detect architectural and implementation problems as early as possible.

The validation model is:

Change
  ↓
Project Guard
  ↓
Structure
  ↓
Syntax
  ↓
Semantics
  ↓
Types
  ↓
Dependencies
  ↓
Architecture
  ↓
Tests
  ↓
Build
  ↓
Security / Integrity
  ↓
PASS / FAIL

The Guard will evolve together with Kupln.

Early stages will validate repository structure, documentation, configuration, and bootstrap tooling.

As the compiler becomes available, the Guard will validate actual Kupln source code.

As additional subsystems become available, the Guard will validate:

- compiler behavior
- runtime behavior
- package integrity
- dependency resolution
- ABI compatibility
- platform backends
- reproducible builds
- security requirements
- regression tests

A known detectable problem must be fixed before the project continues to grow on top of it.

---

18. Build Philosophy

Kupln development follows:

Inspect
  ↓
Implement
  ↓
Validate
  ↓
Build
  ↓
Test
  ↓
Fix root cause
  ↓
Validate again
  ↓
Continue

The project must not accumulate known structural problems.

Temporary patches are not considered architectural solutions.

If a problem originates in an earlier design decision, the root design must be corrected rather than repeatedly patching downstream files.

---

19. Bootstrap and Self-Hosting

Kupln will initially require an existing implementation language or toolchain to bootstrap its first compiler and tools.

This is a temporary bootstrap dependency, not a permanent architectural dependency.

The long-term progression is:

Existing Language
        ↓
Bootstrap Kupln Compiler
        ↓
Kupln Compiler understands Kupln
        ↓
Kupln builds more Kupln tooling
        ↓
Kupln Toolchain becomes increasingly self-hosted
        ↓
Kupln Self-Hosting

The final architecture should minimize dependence on the original bootstrap language.

---

20. Documentation

Documentation is part of the engineering system, not an afterthought.

Major architectural specifications will be maintained separately and cross-referenced.

Expected documentation areas include:

docs/
├── constitution/
├── language/
├── type-system/
├── memory/
├── concurrency/
├── modules/
├── packages/
├── abi/
├── compiler/
├── runtime/
├── sdk/
├── security/
└── testing/

Documentation must describe actual implemented behavior.

The project must not claim that a feature exists when it is only planned.

---

21. Compatibility

Kupln will distinguish between:

- source compatibility
- language compatibility
- compiler compatibility
- standard-library compatibility
- package compatibility
- binary compatibility
- ABI compatibility
- runtime compatibility

Versioning and migration rules will be designed before the ecosystem becomes large.

Breaking changes must be explicit, controlled, documented, and accompanied by migration strategies where practical.

---

22. Security

Security is part of the architecture from the beginning.

Important areas include:

- memory safety
- package integrity
- checksums
- signatures
- dependency security
- FFI boundaries
- runtime capabilities
- permissions
- build integrity
- reproducible builds

Kupln must not rely on users discovering security problems only after deployment.

---

23. Monetization Philosophy

Kupln is designed around a free core.

An ordinary developer should be able to:

- obtain Kupln
- write Kupln code
- build projects
- test projects
- run projects
- use the core toolchain
- use public packages
- complete an application

without being forced to pay.

Paid services are intended to provide additional value rather than artificially disabling the core language.

Potential future revenue sources include:

- faster cloud builds
- additional build resources
- parallel cloud builds
- private registries
- enterprise package management
- enterprise security
- cloud services
- hosting services
- CI/CD services
- marketplace services
- professional support
- training
- certification
- enterprise services

The monetization architecture must be designed so that paid services can be introduced without breaking the free core or forcing developers to pay simply to improve or use the language.

---

24. Future Kupln Platform

The long-term vision may expand beyond the language and toolchain into a broader Kupln platform.

Possible future components include:

- Kupln Studio
- advanced development environments
- cloud services
- package marketplace
- enterprise platform
- additional platform SDKs
- additional native targets
- specialized development environments
- potentially a future Kupln operating environment

These are future possibilities.

They must not distort the architecture of the initial language and toolchain.

---

25. Current Scope

The current project is focused on establishing the Kupln language and its complete tooling foundation.

The initial order is:

1. Documentation / Architecture
2. Project Guard
3. Bootstrap infrastructure
4. Language foundations
5. Compiler
6. Runtime
7. Standard Library
8. SDK
9. Developer Tools
10. Package Manager
11. Registry integration
12. Platform backends
13. Native application support
14. Progressive self-hosting

The exact implementation order may be refined by Project Guard and architectural dependencies.

---

26. What This Repository Does Not Claim Yet

At the beginning of development, the following must not be falsely represented as completed:

- production Kupln compiler
- production runtime
- self-hosting
- Android backend
- iOS backend
- Web backend
- desktop backends
- production SDKs
- public package registry
- production cloud services
- dedicated IDE
- Kupln operating system

Features are considered complete only when their implementation and validation requirements have actually been satisfied.

---

27. Development Rule

Every new component must answer four questions:

1. Why does this component exist?
2. Which architectural specification defines it?
3. Which existing components depend on it?
4. How will Project Guard validate it?

If a component cannot answer these questions, it should not be added merely to make the repository appear more complete.

---

28. Project Status

Current Stage: Compiler Foundations and Initial Developer Tools

Kupln is being developed through controlled phases. Each phase is evaluated against its documented scope and verified acceptance criteria. Completion of an individual component does not imply completion of the entire language or toolchain.

Completed and Validated Foundations

The repository includes the following foundational components:

- Project Guard: Repository validation integrated into GitHub Actions.
- Bootstrap Infrastructure: Initial source-loading and host-side development foundations.
- Lexer: Initial lexical-analysis implementation and tests.
- Parser and AST: Initial parsing infrastructure and abstract syntax tree.
- Phase 6 — Type System: Type definitions, type environments, declaration checking, expression checking, and the main type checker.
- Phase 7 — Semantic Analysis: Semantic-analysis implementation, pipeline integration, and dedicated tests.
- Phase 8 — Intermediate Representation (IR): Initial platform-independent IR model, lowering implementation, pipeline integration, and tests.
- Phase 9 — Developer Tools: Initial Python-based CLI, supported source-analysis and IR commands, help and version reporting, explicit reporting of unavailable capabilities, documented exit behavior, and automated CLI tests.
- Phase 10 — Package Manager Foundations: Manifest and lockfile validation, deterministic dependency resolution against supplied package metadata, SHA-256 integrity utilities, structured package errors, CLI validation commands, and automated tests within the implemented scope. Package installation, artifact distribution, and Registry integration remain unavailable.

These components are complete only within their implemented and validated scope. They do not establish that every planned language feature or compiler capability is complete.

Current CLI Capabilities

The bootstrap CLI currently supports the following operations:

- "check <source.kpl>" — analyzes a Kupln source file using the implemented analysis pipeline.
- "ir <source.kpl>" — analyzes a source file and emits the currently supported intermediate representation as JSON.
- "package manifest [path]" — validates a package manifest and reports its package metadata and dependencies.
- "package lock [path]" — validates a package lockfile and reports its package metadata and locked dependencies.
- "--help" — displays CLI usage information.
- "--version" — reports that version metadata is not configured.

The package commands use these default filenames when no path is supplied:

- "kupln.toml" for "package manifest".
- "kupln.lock" for "package lock".

The CLI can be invoked through Python from the repository root:

python -m bootstrap.cli --help
python -m bootstrap.cli --version
python -m bootstrap.cli check path/to/program.kpl
python -m bootstrap.cli ir path/to/program.kpl
python -m bootstrap.cli package manifest
python -m bootstrap.cli package lock

Replace "path/to/program.kpl" with the path to an existing Kupln source file. A different manifest or lockfile path may be supplied as an argument to its corresponding package command.

The repository does not yet establish an installed standalone "kupln" executable. The commands shown above use the Python bootstrap module directly.

The IR command produces an inspection artifact, not an executable program.

The package commands validate metadata files. They do not download, install, or publish packages.

Planned CLI Commands

The CLI recognizes additional planned commands, including:

- "build"
- "run"
- "test"
- "publish"
- "format"
- "lint"
- "debug"

These commands report that their capabilities are unavailable. Their presence in the CLI does not mean the corresponding subsystems have been implemented.

The "package" command currently supports only the "manifest" and "lock" validation subcommands. Invoking "package" without a supported subcommand does not provide a complete package-management workflow.

Current Toolchain Limitations

The current bootstrap CLI is an early developer tool. It does not yet provide:

- Production-native Kupln compiler execution.
- Executable code generation and a complete build pipeline.
- A Kupln runtime capable of executing compiled programs.
- A completed standard library or production SDK.
- Package artifact creation, dependency downloading, or package installation.
- Network-backed dependency resolution or a public Kupln Registry.
- Package publishing and distribution workflows.
- Digital signatures and complete publisher-authentication workflows.
- Production platform backends for native application development.
- A complete formatter, linter, debugger, or test runner for Kupln projects.

The package-management implementation currently provides metadata validation, lockfile handling, deterministic dependency resolution against supplied metadata, SHA-256 utilities, structured errors, and CLI validation commands. These are foundational capabilities, not a complete package manager.

These limitations remain until their corresponding implementations and validation requirements have been satisfied.

Validation Status

GitHub Actions runs the repository's configured Project Guard and bootstrap tests. A successful workflow confirms only the checks that actually executed against that revision.

The initial Developer Tools scope has passed the configured Project Guard and Bootstrap tests in the verified GitHub Actions run for commit "de284071f0c4b4eee4bf57e87b06a82c42612ab1". This result validates that revision and the checks that ran; subsequent revisions must be validated independently.

Validation status must always correspond to the actual commit and workflow results. An earlier successful run must not be treated as proof that a later revision has passed.

Phase Status

- Phase 6 — Type System: Closed within its documented scope.
- Phase 7 — Semantic Analysis: Closed within its documented scope.
- Phase 8 — Intermediate Representation (IR): Implemented and validated within its initial documented scope.
- Phase 9 — Developer Tools: Initial scope implemented and validated. This includes the Python CLI, supported source-analysis and IR operations, error handling, unavailable-command reporting, and automated tests. The phase status does not imply that planned commands or future toolchain subsystems are operational.
- Phase 10 — Package Manager: Partially implemented. Metadata validation, lockfile handling, deterministic resolution against supplied metadata, integrity utilities, and CLI validation commands are implemented within their documented scope. Package installation, artifact distribution, and Registry integration remain unavailable.

Phase completion applies only to the explicitly defined scope. It does not imply completion of later compiler stages or the entire Kupln ecosystem.


Remaining Work

The implemented foundations of Phase 10 have been reviewed against the repository, and the required Project Guard and bootstrap test checks have passed for the verified revisions.

Phase 10 remains partially implemented because its scope does not yet include a complete package creation, distribution, download, or installation workflow.

Phase 11 — Registry Integration is the next planned development phase. It must build on the existing package-management foundations and define the Registry integration architecture before implementing network-backed package discovery or distribution.

The following capabilities remain future work and must not be described as implemented:

- Package artifact creation and distribution.
- Network-backed package and version discovery.
- Dependency downloading and installation.
- Registry integration and package publication.
- Digital signatures and publisher authentication.
- End-to-end verification and installation of downloaded package artifacts.

Each capability must be implemented and validated within its approved phase before being reported as available.

These limitations remain until their corresponding implementations and validation requirements have been satisfied.


Development and Validation Cycle

Kupln follows this development cycle:

Inspect → Implement → Validate → Test → Fix Verified Issues → Validate Again

Each change must build on the actual repository state, preserve previously validated behavior, and remain within its approved scope.

Project Status Principle: Only actual repository state and verified results should be used to describe implementation and validation status. Planned features must not be described as completed.


---

29. Guiding Principle

Kupln is intended to grow from a language into a complete developer platform.

The project therefore prioritizes:

Correct architecture
        ↓
Safety
        ↓
Simplicity
        ↓
Performance
        ↓
Portability
        ↓
Developer freedom
        ↓
Long-term scalability

The objective is not to create a quick prototype that works temporarily.

The objective is to build a foundation that can continue growing without requiring repeated architectural rewrites.

---

Project: Kupln
Arabic name: كوبلن
Language extension: ".kpl"
Status: Foundation / Initial Development
