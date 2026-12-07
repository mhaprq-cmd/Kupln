Phase 9 — Developer Tools

1. Document Status

1. Document Status

Phase: 9
Name: Developer Tools
Status: Implemented and Validated — Initial Scope
Project: Kupln
Source Extension: ".kpl"
Repository: https://github.com/mhaprq-cmd/Kupln
Primary Branch: "main"
Document Location: "docs/constitution/phase-9-developer-tools.md"

This document defines the architecture, implementation boundaries, validation requirements, and acceptance criteria for Kupln Developer Tools.

The initial Python-based CLI implementation provides source-analysis and intermediate-representation commands, help and version reporting, argument validation, diagnostic handling, documented exit codes, and explicit reporting of unavailable capabilities.

The initial scope has been implemented and its automated tests have passed in the verified GitHub Actions workflow. This status applies only to the initial scope and does not claim that planned compiler, runtime, packaging, publishing, formatting, linting, or debugging capabilities are operational.

The exact behavior and limitations of every command must remain consistent with the repository implementation and verified test results.

---

2. Purpose

Kupln Developer Tools will provide a consistent interface through which developers interact with the Kupln language and its toolchain.

The tools are intended to make it possible to inspect projects, invoke available compiler capabilities, validate source code, run tests, and eventually build, package, debug, and publish applications.

Developer Tools must operate as a separate architectural component rather than embedding the entire compiler, runtime, package manager, or platform backend inside the CLI.

The tools must call the appropriate existing subsystem and report its actual result.

They must not simulate unavailable capabilities or report success when an operation has not been completed.

---

3. Architectural Position

The intended relationship between the language and its developer tools is:

Kupln Source (".kpl")
|
v
Kupln Developer Tools
|
v
Command Dispatch and Validation
|
v
Available Kupln Toolchain Interfaces
|
v
Lexer / Parser / Type Checking /
Semantic Analysis / Intermediate Representation
|
v
Future Compiler and Platform Components

This diagram describes the intended architectural relationship. It does not imply that every component required for a complete application build is currently available.

Developer Tools must reuse existing compiler infrastructure wherever appropriate.

They must not duplicate parsing, type checking, semantic analysis, or IR lowering merely to provide a command-line interface.

---

4. Dependencies and Preconditions

Before implementation begins, the following repository components must be inspected:

- The existing bootstrap entry points.
- The current source-processing pipeline.
- The type-checking interface.
- The semantic-analysis interface.
- The Phase 8 Intermediate Representation implementation.
- Existing Project Guard rules.
- Existing unit tests and GitHub Actions validation.
- Existing project and language documentation.

The implementation must use the actual interfaces found in the repository rather than assuming that a proposed API or file exists.

Phase 9 depends on the capabilities already established by the preceding language and compiler stages.

Future build, execution, packaging, and publishing operations also depend on their respective compiler, runtime, backend, and package-management components.

A dependency that has not been implemented must be reported as unavailable rather than silently bypassed.

---

5. Initial Scope

The initial Phase 9 scope is the foundation of the Kupln command-line developer experience.

It is intended to establish:

- A clearly defined CLI entry point.
- A consistent command-dispatch mechanism.
- A documented command and argument structure.
- Help and usage information.
- Version reporting based on an explicitly defined source.
- Input and argument validation.
- Consistent diagnostic output.
- Predictable process exit codes.
- Integration with available Kupln compiler interfaces.
- Automated tests for supported commands and error conditions.
- Documentation of supported capabilities and limitations.

The implementation must remain small enough to validate independently and must not introduce unnecessary architectural layers.

The initial scope does not require every future CLI command to be functional.

---

6. Command-Line Interface

Kupln's official command-line interface is expected to use the command name:

"kupln"

The exact invocation format, option names, aliases, and compatibility rules must be finalized before they are treated as a stable public interface.

The command structure should be understandable, consistent, and suitable for automation.

Commands should have clearly defined responsibilities and must not perform unrelated operations implicitly.

6.1 Initial Interface Requirements

The initial CLI foundation must establish:

- How the executable or entry point is invoked.
- How commands and options are parsed.
- How invalid arguments are detected.
- How help and usage information are displayed.
- How command results and errors are returned.
- How commands delegate work to existing subsystems.

The implementation must not assume that a native Kupln executable already exists. The actual bootstrap invocation must be determined from the repository's current build and execution arrangements.

6.2 Help

The help interface must describe the commands and options that are actually available.

It must distinguish supported commands from planned commands.

Help output must not advertise a feature as operational when its underlying subsystem is missing.

Invalid command usage should provide an understandable diagnostic and, where useful, a reference to the relevant help information.

6.3 Version Information

Version reporting must use a defined, maintainable source of version information.

The CLI must not invent a version number or silently report a placeholder as an official release version.

If version metadata is unavailable, the behavior must be explicitly documented.

---

7. Command Responsibilities

The long-term Kupln Developer Tools architecture includes the following command categories.

The names below reflect the intended direction described by the project architecture. Their final syntax and availability must be confirmed during implementation.

7.1 Build

Intended command category:

"kupln build"

The build command will eventually coordinate compilation and target generation.

Its responsibilities may include:

- Validating project inputs.
- Invoking the appropriate compiler pipeline.
- Selecting an explicitly supported target.
- Reporting compilation diagnostics.
- Reporting the output location.
- Returning a failure status when compilation fails.

A successful IR-generation operation must not be represented as successful executable generation.

Until the necessary code-generation and backend capabilities exist, the CLI must clearly identify the limitation.

7.2 Run

Intended command category:

"kupln run"

The run command will eventually execute a supported program through an available execution mechanism.

It must not claim to run a program merely because its source parsed or its IR was generated.

Actual execution requires a defined and implemented execution path.

If no compatible execution mechanism is available, the command must report that limitation clearly.

7.3 Test

Intended command category:

"kupln test"

The test command is intended to provide a consistent interface for running supported project tests.

Its final behavior must define:

- How tests are discovered.
- How test execution is invoked.
- How results are reported.
- How failures affect the process exit code.
- How test output is separated from tool diagnostics.

A dedicated Kupln test framework must not be assumed to exist until it has been designed and implemented.

The initial CLI may integrate with an existing validated test mechanism where appropriate, provided that the distinction between bootstrap tests and tests written in Kupln is explicit.

7.4 Package

Intended command category:

"kupln package"

The package command will eventually coordinate the creation of distributable project artifacts.

It depends on a defined package format, artifact-generation mechanism, and relevant target capabilities.

These requirements are not satisfied merely by creating a CLI command.

Packaging must remain unavailable until its required implementation is present and verified.

7.5 Publish

Intended command category:

"kupln publish"

The publish command will eventually coordinate publishing supported packages or artifacts to an authorized destination.

Its future requirements include explicit destination configuration, authentication handling, validation of publishing inputs, and clear reporting of success or failure.

The initial Developer Tools phase must not implement a publishing service or assume that the Kupln Registry is already operational.

Publishing must not occur without explicit user intent and the required authorization.

7.6 Format

Intended command category:

"kupln format"

The formatter will eventually apply documented formatting rules to Kupln source files.

Its specification must define formatting behavior, file selection, error handling, and whether files are modified in place.

Formatting rules must be consistent and testable.

The initial CLI foundation must not silently modify source files when the requested operation is informational or diagnostic.

7.7 Lint

Intended command category:

"kupln lint"

The linter will eventually report configured source-code issues that are distinct from the compiler's mandatory parsing, type-checking, and semantic-validation errors.

Its rules, severity levels, configuration, and diagnostic format must be documented before they are treated as stable.

The linter must not misrepresent unimplemented checks as completed analysis.

7.8 Debug

Intended command category:

"kupln debug"

Debugging tools will eventually provide an interface to supported debugging facilities.

Their capabilities depend on compiler metadata, execution support, and any required platform integration.

A complete debugger, breakpoint system, runtime inspection interface, or source-level debugging subsystem is not part of the initial CLI foundation unless separately approved.

---

8. Project and Source Input Handling

Developer Tools must define how commands identify their project and source inputs.

The implementation must establish:

- How source-file paths are accepted.
- How missing files are reported.
- How invalid paths are handled.
- How project-root discovery works, if required.
- How relative paths are interpreted.
- How command behavior differs between project-based and single-file operations.
- How paths are handled consistently across supported environments.

The implementation must not assume that a project manifest already exists.

The future package manager may introduce project metadata such as "kupln.toml", but Phase 9 must not invent or implement a competing package-management format.

Any initial project configuration required by Developer Tools must have a clearly defined purpose and must be reviewed against the future package-management architecture.

---

9. Diagnostics and Error Handling

Developer Tools must provide clear, predictable diagnostics.

A diagnostic should identify the failed operation and provide enough information to help the developer understand what happened.

Where source coordinates are available, compiler-related diagnostics should preserve relevant file and source-position information.

The CLI must distinguish between:

- Invalid command-line arguments.
- Missing or inaccessible input files.
- Source parsing errors.
- Type-checking errors.
- Semantic-analysis errors.
- IR-lowering errors.
- Missing compiler or execution capabilities.
- Internal tool errors.

The CLI must preserve the meaning of errors returned by existing compiler subsystems.

It must not convert a failed operation into a successful result, silently discard exceptions, or replace a specific compiler error with an unrelated generic message.

Error messages should be suitable for human users while remaining stable enough for automated tooling where the interface promises that stability.

---

10. Process Exit Codes

Every implemented command must define its exit-code behavior.

At minimum, the command interface must distinguish successful completion from unsuccessful completion.

Additional categories may be introduced when their meaning is documented and consistently applied.

The CLI must not return a successful exit code when the requested operation fails.

Examples include:

- Invalid arguments must not be reported as success.
- Failed source validation must not be reported as success.
- Failed compilation must not be reported as success.
- An unavailable execution backend must not be reported as a successful run.
- A failed test operation must not be reported as a successful test run.

The exact numeric exit-code mapping must be specified and tested before it becomes a public compatibility commitment.

---

11. Output and Automation

Developer Tools must produce predictable output that works for both interactive use and automation.

The interface should distinguish ordinary command output from diagnostics and errors.

Where appropriate, the architecture may support structured output formats in future work, but the initial implementation must not add unnecessary output modes without a concrete requirement.

Output must accurately reflect the operation performed.

The CLI must not report generated artifact paths, successful package publication, completed tests, or successful execution unless those results have actually been established.

The same input and tool version should produce consistent output where determinism is required by the relevant command contract.

---

12. Architecture and Separation of Responsibilities

Developer Tools must remain a separate interface layer over the underlying Kupln subsystems.

The intended responsibilities are:

CLI Layer

- Accept command-line input.
- Validate command syntax.
- Select the appropriate operation.
- Present results and diagnostics.
- Return the documented exit code.

Compiler and Toolchain Layer

- Perform parsing and analysis.
- Generate IR through the established pipeline.
- Provide compiler capabilities that are actually implemented.
- Return structured results or documented errors.

Future Subsystems

- Provide execution, target generation, formatting, linting, packaging, publishing, and debugging capabilities as those subsystems are implemented.

The CLI must not become the sole owner of compiler semantics or duplicate the internal rules of other subsystems.

A command should use the existing subsystem interface whenever one is available and appropriate.

---

13. Platform Independence

Kupln is designed as a native-first, platform-independent programming language.

Developer Tools must not make the language core dependent on a single operating system, processor architecture, or application platform.

The CLI architecture should separate general command behavior from platform-specific operations.

Where an operation requires a platform-specific backend, the selected target and its availability must be explicit.

Android, iOS, Windows, Linux, macOS, and Web/WASM are long-term platform directions documented by the project. Their mention here does not mean that Phase 9 implements or validates support for them.

The initial CLI foundation must use only the platform capabilities required by its approved scope.

---

14. Security and Integrity

Developer Tools must preserve the project's existing validation and repository protections.

The initial implementation must:

- Avoid executing source programs as a side effect of help or informational commands.
- Avoid unexpected network access.
- Avoid modifying source files unless the requested command explicitly requires it.
- Avoid unexpected repository-state changes.
- Avoid exposing secrets in command output.
- Avoid placing credentials in ordinary logs.
- Validate user-controlled paths and arguments.
- Preserve compiler and validation failures.
- Avoid bypassing Project Guard.
- Avoid weakening existing GitHub Actions checks.

Future commands that access networks, publish packages, install dependencies, or execute programs require their own security requirements and authorization boundaries.

Those future capabilities must not be treated as automatically approved by the existence of the CLI foundation.

---

15. Testing Requirements

Phase 9 must include automated tests for the implemented CLI behavior.

The tests must follow the repository's existing test structure and conventions after those conventions have been inspected.

The initial test scope should cover:

- Command and argument parsing.
- Help and usage output.
- Version reporting, where implemented.
- Invalid commands.
- Missing or invalid input paths.
- Exit-code behavior.
- Diagnostic presentation.
- Delegation to existing compiler interfaces.
- Propagation of parser, type-checking, semantic-analysis, and IR-lowering failures where applicable.
- Reporting of unavailable capabilities.
- Protection against false success results.
- Preservation of existing compiler behavior.

Tests must use controlled inputs and must not depend on undocumented network access.

The implementation must not introduce unnecessary test frameworks when existing project infrastructure is sufficient.

A passing CLI test suite does not prove that a compiler backend, runtime, package manager, or other unavailable subsystem has been implemented.

---

16. Project Guard and Regression Protection

Project Guard remains a fundamental part of Kupln's development process.

Phase 9 must preserve existing repository validation and testing procedures.

GitHub Actions workflows must not be weakened, bypassed, or modified merely to make the new Developer Tools implementation pass.

Before Phase 9 is declared complete, the applicable existing Project Guard and repository test suite must pass for the relevant revision.

If a validation failure occurs, the cause must be investigated and corrected at its source.

A successful workflow run validates only the checks that actually executed for that revision.

It must not be interpreted as proof of unsupported functionality.

---

17. Documentation Requirements

The Developer Tools documentation must describe:

- The supported commands.
- The arguments and options accepted by each implemented command.
- Required inputs and configuration.
- The behavior of each command.
- Output and diagnostic conventions.
- Exit-code semantics.
- Dependencies on other Kupln subsystems.
- Known limitations.
- How to run the relevant tests.

The project README may summarize the Developer Tools architecture and current status, but this phase specification remains the detailed reference for Phase 9.

Documentation must distinguish between implemented commands, planned commands, and unavailable capabilities.

The existence of a command name in documentation must never be presented as proof that the command works.

---

18. Out of Scope

The initial Phase 9 scope does not automatically include:

- A dedicated graphical IDE.
- A full language server implementation.
- A production debugger.
- A complete formatter or linter before their rules are specified.
- A production compiler backend.
- Native machine-code generation.
- A runtime execution engine.
- A complete package manager.
- A public Kupln Registry.
- Cloud build infrastructure.
- Cloud publishing services.
- Application packaging for every platform.
- Self-hosting.
- A new language or compiler architecture unrelated to Developer Tools.
- Unnecessary duplication of existing compiler infrastructure.

These capabilities may be addressed by later phases or separately approved work.

Their future existence must not be assumed when designing the initial CLI.

---

19. Implementation Discipline
Implementation must follow the project's established development cycle:
Inspect → Implement → Validate → Test → Fix Verified Issues → Validate Again
Before changing any file:
Inspect the actual repository state.
Confirm the relevant architecture and existing interfaces.
Identify the exact file and purpose of the change.
Determine its dependencies and regression risks.
Define how the change will be tested.
Changes must then be implemented incrementally.
The working procedure is file by file:
Identify one file to create or modify.
Provide its exact repository-relative path.
Explain whether it is new or existing.
Supply complete contents for a new file.
For an existing file, identify the exact section or code range to change.
Validate the change before proceeding to unrelated files.
Inspect the actual test and Project Guard results.
Fix verified failures before continuing.
Repository files must not be changed directly without explicit authorization.
GitHub Actions procedures must remain unchanged unless the project owner explicitly authorizes a specific modification.

---

20. Acceptance Criteria
Phase 9 may be declared complete for its approved initial scope only when all applicable criteria have been verified:
The Developer Tools architecture is documented.
The CLI entry point and command-dispatch mechanism are implemented.
The initial supported command interface is documented.
Help and usage information accurately describe available functionality.
Version reporting behaves according to its documented contract, where implemented.
Argument and input validation are covered by tests.
Diagnostic output and exit codes follow documented rules.
Existing compiler interfaces are reused where appropriate.
Existing compiler errors are propagated without false success.
Unavailable capabilities are reported honestly.
The CLI does not duplicate compiler semantics unnecessarily.
Security and repository-integrity requirements are preserved.
Automated tests cover the implemented initial scope.
The applicable existing repository tests pass.
Project Guard passes without weakened protections.
Documentation matches the actual implementation and validation results.
Remaining limitations are explicitly recorded.
Completion must be based on verified implementation results, not merely on the existence of documentation or command names.

---

21. Completion Boundary
Completing Phase 9 means that the approved initial Developer Tools scope has been implemented and validated.
It does not mean that every planned command is operational.
It does not mean that Kupln has a production compiler, executable generation, a runtime, a package manager, a public Registry, native platform backends, or a complete IDE.
Each of those capabilities must satisfy its own implementation and validation requirements.
Future changes must preserve the distinction between the CLI interface and the subsystems that provide its functionality.

---
22. Final Status

Phase 9 — Developer Tools: IMPLEMENTED AND VALIDATED — INITIAL SCOPE

The initial Developer Tools scope has been implemented and validated through the repository's automated tests and Project Guard workflow.

The verified initial scope includes:

- A Python-based CLI entry point.
- Command dispatch for supported operations.
- Source analysis through the existing Kupln pipeline.
- Intermediate representation output in JSON format.
- Help and version reporting.
- Argument and input validation.
- Diagnostic handling and documented exit codes.
- Explicit reporting of unavailable capabilities.
- Automated CLI tests covering supported operations and relevant error conditions.
- Documentation of the implemented behavior and known limitations.

This completion status is limited to the initial Developer Tools scope. It does not mean that every planned CLI command is operational, nor does it establish the availability of a production compiler, executable generation, a runtime, a package manager, a public Registry, native platform backends, a complete formatter, a linter, or a debugger.

Future changes must preserve the separation between the CLI interface and the subsystems that provide its functionality. New capabilities must be implemented and validated before they are described as available.

Project Principle: A documented capability is a specification, not an implementation. A capability is considered implemented only when its behavior exists and its applicable requirements have been validated.
