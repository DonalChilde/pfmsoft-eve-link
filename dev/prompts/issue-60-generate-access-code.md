# Issue 60: Generate Typed Access Code

## Purpose

Add a generator that creates a release-pinned Python package for an ESI schema.
The package should make requests, typed response models, and result validation
available from a stable, operation-oriented API for third-party applications and
scripts. The generated package is not intended for use inside eve-link itself.

Issue 60 should reuse suitable parts of the existing request-builder generator.
The final code-generation capability will supersede that builder. Its API,
generated layout, and implementation may change as needed for the unified
design.

## Planning Checkpoint: 2026-12-31

**Status:** Planning is paused. No issue 60 application code, tests, or
maintained documentation have been changed. The implementation stages below
remain pending; the initial review of the existing builder is partial.

Work completed:

- Reviewed issue 60, its comment, the existing generator and templates, and the
  current request and result APIs.
- Confirmed that the old request-builder CLI implementation is not registered
  in the active schema command group.
- Generated and inspected a temporary request-builder package from the cached
  `2026-11-19` schema. Its 40 Python files compiled, and the package imported;
  individual operations were not functionally verified.
- Examined success responses in that cached schema. Two operations document both
  an array-valued `200` and a bodyless `204`; no operation has two different
  non-empty success schemas in that snapshot.
- Recorded the approved package structure, pinned date, request argument types,
  success documentation, result wrappers, and datetime review below.

**Resume here:** Decide whether standalone validation functions return
`ValidationFailure` or raise on invalid data. Then define the
`ValidatedResult[T]` fields and its relationship to `EsiResult`. Continue with
the other open questions before implementing the affected stages.

The plan is an untracked working file. The generated package under `dev/tmp` is
ignored temporary output, not a maintained fixture.

## Status and Decisions

- **Approved:** Reuse suitable existing request-builder code and templates.
- **Approved:** The final code generator supersedes the existing builder.
- **Approved:** Generate separate `request_factory`, `requests`, `models`, and
  `validation` subpackages for third-party consumers. The layout below is the
  proposed file-level organization.
- **Approved:** Generated async request functions execute requests and return
  validated models on success. Validation functions accept a successful response.
- **Approved:** Pin the compatibility date without a caller override. Include
  operation IDs in generated function docstrings.
- **Approved:** Use named `Literal` type aliases rather than enums for request
  arguments with finite schema-defined values.
- **Approved:** Document each success status and its result shape in generated
  request and validation function docstrings.
- **Approved:** Validation returns a generic `ValidatedSuccess[T]` containing
  the typed `validated_model` and the original `EsiSuccess`.
- **Approved:** Async request functions return a typed `ValidatedResult[T]`
  envelope that preserves request context and contains `ValidatedSuccess[T]`,
  `EsiFailure`, or `ValidationFailure`.
- **Approved:** `ValidationFailure` preserves the original `EsiSuccess` and a
  sanitized validation error, distinct from a request failure.
- **Approved:** Review datetime use and use `whenever.Instant` where practical.
  Public API breaking changes are acceptable. Prefer ISO strings derived from
  `Instant` for `EsiSuccess.received_at` and `EsiSuccess.expires_at`.
- **Proposed:** Model details, standalone validation error handling, and
  implementation stages below require further design and approval.
- **Open:** Decide whether to retain a compatibility wrapper for the existing
  Python API. Breaking changes are allowed, but do not assume removal is required.
  The old CLI command is not registered.

## Source Issue

- GitHub issue: #60
- Issue title: Generate access code
- Repository: [DonalChilde/pfmsoft-eve-link](https://github.com/DonalChilde/pfmsoft-eve-link)

The issue request has been refined by one comment:

- Generate a Python package folder with the compatibility date defined.
- Generate request functions in modules grouped by tag.
- Use operation IDs for function names with corrected Python casing.
- Make required keywords required and optional keywords optional.
- Generate msgspec models in modules grouped by tag.
- Explore validation functions grouped by tag.
- Explore generated functions that execute requests and return validated results.

The later user edits bring execution functions and the datetime review into this
plan's scope.

## Current State

The repository already contains:

- `pfmsoft.eve_link.request_builder.generate_request_builders()`
- Jinja templates for package and tag modules
- Generator tests for grouped functions, parameter types, excluded parameters,
  request bodies, and authentication
- A request-builder CLI implementation under `schema/util` that is not
  registered with the active `eve-link schema` command
- Pinned compatibility-date handling in generated package constants
- Snake-case operation and parameter-name conversion
- Exclusion of `page`, `If-None-Match`, and `If-Modified-Since` by default

These are request-building capabilities, not yet a complete typed access package.

The implementation currently emits one tag module per tag at the package root.
It is a starting point, not the required final layout.

An exploratory package was generated in
[`dev/tmp/generated_request_builders/`](../tmp/generated_request_builders/)
from the cached `2026-11-19` schema. It contains 40 Python files for 208 schema
operations. The files compiled and the package imported; these checks did not
verify that every generated request works. This ignored temporary output is an
example, not a maintained fixture or authoritative specification. The generated
source also shows formatting that the new generator can improve.

## Goals

The first implementation must produce generated code that:

1. Identifies and enforces the exact ESI compatibility date used for generation.
2. Provides typed request-builder functions by operation ID.
3. Provides msgspec response models for supported ESI schemas.
4. Provides operation-named validation or decoding functions.
5. Groups generated modules by ESI tag.
6. Uses deterministic sorting and stable file names.
7. Works from a cached schema or a schema file.
8. Refuses to overwrite existing output without an explicit overwrite option.
9. Reports unsupported OpenAPI constructs instead of silently producing wrong types.
10. Provides async functions that execute requests and return validated models
    on success.
11. Preserves or explicitly exposes request failure and validation failure.
12. Documents operation IDs and release metadata for generated consumers.

## Non-goals

The first implementation does not need to:

- Generate an eve-link client class for every package.
- Generate code for every OpenAPI keyword.
- Execute requests from generated validation functions.
- Add network calls to the code generator.
- Generate a separate model for every HTTP error status.
- Recreate all ESI enums exactly.
- Edit `src/pfmsoft/eve_link/snippets/`.

## Replacement and Public API

The default package name should be `esi_schema_YYYY_MM_DD`, using the pinned
compatibility date, such as `esi_schema_2026_11_19`. Callers can choose another
valid Python package name.

The existing Python API is:

```python
generate_request_builders(schema=esi_schema, package_name="generated_requests")
```

Decide whether to retain this API as a compatibility wrapper or retire it as
part of the replacement. Do not assume compatibility or removal is approved.
The request-builder command implementation is currently unregistered. Do not
describe it as an available command or register it solely for compatibility.

Design and register a unified CLI for the replacement. Its command name and
location remain open.

The implementation should document whether the unified command generates:

- Request factories only
- Models only
- Request factories and models
- The full package, including async requests and validation

Generation modes are an open design choice. Any supported mode must use the same
pinned compatibility date and consistent package layout.

## Proposed Package Layout

The user proposes separate subpackages by capability:

```text
esi_schema_2026_11_19/
    __init__.py
    request_factory/
        __init__.py
        alliance.py
        market.py
        ...
    requests/
        __init__.py
        alliance.py
        market.py
        ...
    models/
        __init__.py
        alliance.py
        market.py
        ...
    validation/
        __init__.py
        alliance.py
        market.py
        ...
```

`request_factory` builds `EsiRequest` objects. `requests` provides async
execution functions. `models` provides msgspec models, and `validation`
converts successful responses to validated output.

The package initializer defines release metadata: the compatibility date,
schema receipt time when available, tenant, available and default languages,
and the eve-link version used for generation. Define the source and semantics
of each constant before implementation. In particular, raw schema input may
have no receipt timestamp; do not invent one. Determine how tenant and
language metadata are obtained and represent unavailable information explicitly.

This layout changes the existing generated imports. Decide and document any
migration guidance.

## Compatibility-Date Pinning

The generated package targets one compatibility date. Generated callers must not
be able to select a different date through function arguments or headers.

The existing runtime selects schemas using `EsiRequest.compatibility_date`
and owns the `X-Compatibility-Date` header. The old template instead exposes
that header and does not set the request field. The replacement must set the
request's compatibility-date field to the generated date and let the runtime
construct its header. If that date is unavailable at execution, surface the
failure instead of falling back to `latest`.

Test the generated factory and async execution path with a runtime whose latest
schema differs from the generated date. Also test that no generated argument
can override the date.

## Request Builder Requirements

The existing request generator provides useful behavior to evaluate and reuse:

- Group operations by the first operation tag.
- Use `General` when no tag exists.
- Convert operation IDs to lower snake case.
- Sort tags and operation names deterministically.
- Sort module names deterministically and prevent name collisions.
- Define the compatibility date in the package initializer.
- Exclude `page` and cache/auth headers by default.
- Make required parameters required keyword arguments.
- Make optional parameters optional keyword arguments.
- Build path, query, and header dictionaries.
- Omit optional `None` values.
- Include request bodies only for operations that declare one.
- Include authentication arguments only for authenticated operations.
- Add authentication values to `EsiRequest` instead of public result objects.

These behaviors are a baseline for review, not an unconditional compatibility
contract. Request parameter inference is limited in the existing implementation.
The new generator should use the immutable operation index and parameter schemas
where possible. It must not infer unsupported array, object, enum, or format types
as plain strings.

For supported finite schema-defined request argument values, generate a named
`Literal` alias and use it in the request factory and async request signatures.
For example:

```python
from typing import Literal

type OrderType = Literal["buy", "sell"]
```

Callers pass the underlying values directly. Type hints do not enforce values at
runtime: retain schema-based request validation and surface invalid values.
Handle optional and nullable arguments according to their schema, and report
unsupported literal values or naming collisions explicitly. This decision applies
to request arguments; response model representation remains a separate decision.

Generated factory and execution function docstrings must identify the original
ESI operation ID. Validation function docstrings must do the same.

## Model Generator Requirements

### Model Scope

The first model implementation should support the response schema subset already
used by the application:

- Local object references
- Local array references
- Scalar types
- Nullable types
- Enums
- Required and optional fields
- Nested objects
- Explicit arrays
- Additional simple map shapes

Unsupported constructs must fail generation for the operation or schema with a
clear diagnostic. They must not produce an `Any` model silently.

The generator should use the existing schema reference resolver rather than
implementing a second reference system.

### Name Generation

Use deterministic names derived from operation IDs and schema symbols.

One model API should be sufficient for the first release:

- A primary response model named after the operation:
  `GetStatusResponse`
- Schemas without a stable operation name should use a stable component-derived
  name.
- Anonymous nested objects should receive deterministic names derived from the
  operation and field path.
- Array element types should be referenced rather than duplicated when possible.
- Name collisions must be detected and rejected with a suggested disambiguation.

Model names must be exported through the tag module and
`models/__init__.py`.

### Model Shape

Generated object models should be `msgspec.Struct` types. Immutability remains
an open decision.

Example object shape, with immutability proposed:

```python
import msgspec


class GetStatusResponse(msgspec.Struct, frozen=True):
    players: int
    server_version: str
    start_time: str
```

The plan may add field-name aliases when an ESI field cannot be represented as a
Python identifier. Unknown fields should be rejected consistently unless the
ESI schema explicitly documents additional properties.

Field nullability should be represented by `T | None`, not by a model default
without a schema basis.

The intended response type name is the operation ID with `Response` appended.
For array responses, prefer a type alias for a list of generated item models
rather than introducing an `items` wrapper that does not exist in the ESI
response. Scalar and bodyless responses also need appropriate type aliases.
Confirm the exact aliases and validation behavior before implementation.

### Response Statuses

Determine which success statuses and media types to support by inspecting the
ESI schemas and runtime results. Account for operations with different success
schemas and bodyless `204` responses; do not assume each success has an object
model. Define explicit behavior for unsupported responses.

Generated validation functions must not treat HTTP failures as successes.

Document each declared success status and its response shape in the generated
request and validation function docstrings. Include the schema's description
when available, and distinguish an empty array from a bodyless response. Ensure
the documentation reflects the actual generated return contract. Do not invent
descriptions for statuses that lack them.

For example, the cached `2026-11-19` schema describes
`GetContractsPublicBidsContractId` as returning a bid array for `200` and a
bodyless response for `204` when the contract expired or was recently accepted.
`GetContractsPublicItemsContractId` has the same pair of success statuses.
A possible response type for the bids operation is
`list[GetContractsPublicBidsContractIdItem] | None`; the exact handling of
multiple success statuses remains open.

## Validation and Result API

Operation-named validation functions accept `EsiSuccess`, validate its data
using msgspec, and return the approved generic wrapper:

```python
@dataclass(slots=True, kw_only=True)
class ValidatedSuccess[T]:
    validated_model: T
    success: EsiSuccess
```

The original success retains HTTP status, timestamps, cache status, optional
details, and the unvalidated payload. The wrapper must not treat a failure as a
success or execute a request. Generated validation functions should have
operation-specific names such as `validate_get_status` and document the
operation ID.

Async request functions return a generic `ValidatedResult[T]` envelope. It
preserves the outer `EsiResult` context, including the submitted request, input
index, and warnings, with a `ValidatedSuccess[T]` or `EsiFailure` outcome.
It also has a `ValidationFailure` outcome when a successful ESI response does not
match the generated model. This outcome retains the original `EsiSuccess` and
reports a sanitized validation error. Decide the exact fields and how the
envelope relates to the original `EsiResult`.

Decide whether standalone validation functions return `ValidationFailure` or
raise on invalid data. Do not silently discard warnings, cache or pagination
metadata, or validation errors. Define behavior for bodyless successes, multiple
success statuses, arrays, and scalar responses.

## Async Request Functions

The generated `requests` subpackage provides the execution path:

```text
request builder -> eve-link execution -> decode result -> typed model
```

- Build an `EsiRequest` through the corresponding request factory.
- Execute it through eve-link. A caller-supplied instance is the proposed
  ownership model.
- Consume and close the `EveLink.run()` job correctly, including cancellation.
- Validate a successful response using the matching validation function.
- Return the typed envelope with a validated success, execution failure, or
  validation failure.
- Preserve operation IDs and the pinned compatibility date.

Decide the function signatures, envelope fields, and ownership and lifecycle
behavior before implementation. Avoid coupling generated code to CLI output
formatting.

## Datetime Review and Refactor

Review current datetime use across maintained application code, public APIs,
protocols, persisted data, and tests. Do not edit the externally maintained
`snippets` package without explicit permission.

The current `EsiSuccess.received_at` and `expires_at` are timezone-aware
`datetime | None` values normalized to UTC. The user's preference is ISO strings
generated from `whenever.Instant`. Plan the conversion and validation at the
public boundary, retain `None` where appropriate, and specify the exact format.
An ISO string alone does not enforce UTC; validate or construct it through
`Instant` as appropriate.

Identify where `Instant` is practical internally and where stdlib types are
required by libraries, HTTP date parsing, calculations, or persisted formats.
Review related public timestamps such as `EsiCacheStatus.expires_at`, and account
for cache, rate-limit, archive, CLI, serialization, and documentation impacts.
Do not assume every `datetime` must be replaced. Public API breaking changes are
allowed; document the selected contract and migration impact.

## CLI Requirements

The implementation should:

- Add and register a unified command as part of the replacement.
- Accept input from `--from`, stdin, or the cached schema.
- Accept `--date` for a pinned cached schema.
- Require `--to` for package output.
- Support `--package-name`.
- Support `--overwrite`.
- Support `--quiet`.
- Detect the final output directory before writing any files.
- Validate generated files before publishing, and define how write failures and
  partial replacement are handled; staging in memory alone is not atomic.
- Validate the complete package before writing.
- Write only package files, no temporary files in the generated package.

Evaluate whether any of the unregistered command's input and output handling can
be reused. Do not retain a separate command unless that is explicitly decided.

## Implementation Stages

### Stage 1: Assess the Existing Request Generator

Purpose: identify reusable behavior and gaps before designing its replacement.

Tasks:

- Review the generator, templates, existing tests, and exploratory output.
- Identify reusable request generation and schema-processing code.
- Record limitations in naming, formatting, parameter inference, and output
  handling.
- Decide the migration approach for the existing Python API and generated imports.
- Establish focused baseline tests for behavior selected for reuse.

Exit criteria:

- Reuse and migration choices are documented and approved.
- Selected baseline behavior is covered by tests.

### Stage 2: Add Schema Metadata for Response Models

Purpose: provide model candidates from the pinned schema.

Tasks:

- Add immutable response-schema metadata to an internal generator context.
- Resolve local component references.
- Extract supported success response metadata for each operation, including
  bodyless responses and operations with multiple success statuses.
- Detect unsupported reference chains and unsupported schemas.
- Build deterministic model names and field metadata.
- Record diagnostics for operations that cannot generate models.

Exit criteria:

- Every proposed model has traceable operation and schema provenance.
- Unsupported schemas have explicit diagnostics.
- Generated output is deterministic.

### Stage 3: Review and Refactor Timestamps

Purpose: establish a clear UTC timestamp contract for generated result handling.

Tasks:

- Inventory maintained datetime use and identify practical `Instant` conversions.
- Specify the `EsiSuccess` ISO timestamp format and missing-value behavior.
- Review affected public models, serialization, persisted data, CLI output,
  archives, and tests. Document breaking changes and migrations.
- Implement and test the approved contract without changing externally maintained
  snippets.

Exit criteria:

- Timestamp values and serialized output follow the documented UTC contract.
- Existing persisted data and affected workflows are handled explicitly.

### Stage 4: Generate Response Models

Purpose: add tag-grouped msgspec models.

Tasks:

- Add Jinja templates for `models/__init__.py` and tag modules.
- Generate scalar, enum, array, object, and nullable models.
- Use `msgspec.field(name=...)` for Python-invalid or renamed fields.
- Add forward references only when required by cyclic-safe schema handling.
- Export primary models from each tag module.
- Export tag modules from `models/__init__.py`.

Exit criteria:

- Generated models compile with the project Python version.
- Generated models decode representative fixture data.
- Tests cover nested, array, enum, nullable, and aliased fields.

### Stage 5: Generate Validation Functions

Purpose: connect operations to their success response models.

Tasks:

- Add Jinja templates for `validation/__init__.py` and tag modules.
- Generate `validate_<operation_id>` functions.
- Use strict msgspec conversion.
- Accept `EsiSuccess` and return `ValidatedSuccess` with the typed value and
  original success.
- Add clear validation error behavior.
- Document success statuses and their shapes from the pinned schema.
- Expose validation modules by tag.

Exit criteria:

- Valid fixtures decode to the typed model.
- Invalid fixtures surface validation errors in the approved form.
- Each generated function uses the matching operation response type, including
  the agreed representation for bodyless successes.

### Stage 6: Generate Async Request Functions

Purpose: let third-party callers execute generated requests and obtain validated
results through their own eve-link instance.

Tasks:

- Generate `request_factory` and `requests` modules by tag.
- Compose each async function from the corresponding factory, eve-link job, and
  validator.
- Preserve request context and warnings in the typed result envelope on success,
  execution failure, and validation failure.
- Enforce the package compatibility date and document the operation ID.
- Document success statuses and their shapes from the pinned schema.
- Apply the approved success, execution-failure, and validation-failure contracts.
- Handle job cleanup and cancellation according to eve-link's lifecycle.

Exit criteria:

- Mocked execution returns the correct typed success and preserves the agreed
  metadata.
- Failures and cancellation are surfaced without leaking resources.
- A newer available schema does not change the generated request's pinned date.

### Stage 7: Add a Unified Generator and CLI Command

Purpose: provide one access-code generation entry point.

Tasks:

- Add a unified internal `GeneratedPackage` result for request factories,
  requests, models, and validation.
- Apply the approved migration decision for `generate_request_builders()`.
- Add the unified CLI command.
- Support all existing input modes.
- Support package output only.
- Support staged writes and overwrite checks.

Exit criteria:

- Tests cover the approved migration behavior and the registered unified command.
- Unified output compiles and imports.
- CLI output does not include private or caller-owned secrets.

### Stage 8: Document the Generated API

Purpose: make the release-pinned package usable.

Tasks:

- Document package layout.
- Document compatibility-date behavior.
- Document request-builder usage.
- Document model decoding and validation.
- Document unsupported schema behavior.
- Document async execution, result and failure handling, and client ownership.
- Document the timestamp contract and any public API migration.

Exit criteria:

- Maintained docs provide a complete command and library example.
- Generated package API names are stable and documented.

## Test Plan

Add focused unit and CLI tests to the existing test mirrors:

- `tests/pfmsoft/eve_link/request_builder/`
- `tests/pfmsoft/eve_link/cli/schema/`
- A new model-generator test module
- A new validation-generator test module

Required test categories:

1. Deterministic package file generation.
2. Compatibility-date pinning.
3. Tag grouping and sorted operation names.
4. Snake-case operation and parameter names.
5. Required and optional request parameters.
6. Authentication and request-body arguments.
7. Scalar and nullable response fields.
8. Nested object and array response fields.
9. Enum response fields.
10. Aliased response field names.
11. Local reference resolution.
12. Unsupported schema diagnostics.
13. Name collision handling.
14. Strict valid and invalid decoding.
15. CLI file, stdin, cached latest, and cached date inputs.
16. No-overwrite and explicit-overwrite behavior.
17. Generated package import and compilation.
18. Date pinning when a newer cached schema exists and the pinned date is missing.
19. Successful-response validation, bodyless responses, and failure handling.
20. Async job cleanup and cancellation using mocked external dependencies.
21. Timestamp UTC normalization, ISO serialization, missing values, and any
    affected persisted-format compatibility.
22. Package metadata provenance, including a schema with no receipt timestamp.
23. Named `Literal` aliases and their use in factory and async signatures,
    including optional arguments and invalid runtime values.
24. Generated docstrings for single and multiple success statuses, including
    status descriptions, empty arrays, and bodyless responses where applicable.

Tests must use mock or fixture schemas. They must not make network requests.

## Validation Commands

Run the smallest focused tests first:

```bash
uv run pytest tests/pfmsoft/eve_link/request_builder
uv run pytest tests/pfmsoft/eve_link/cli/schema/test_rewrite_request_builders_command.py
uv run ruff check src/pfmsoft/eve_link/request_builder src/pfmsoft/eve_link/cli/schema/util
uv run ruff format --check src/pfmsoft/eve_link/request_builder src/pfmsoft/eve_link/cli/schema/util
```

After model and validation stages are implemented, run:

```bash
uv run pytest tests/pfmsoft/eve_link/request_builder
uv run pytest tests/pfmsoft/eve_link/cli/schema
uv run pytest
uv run ruff check
uv run ruff format --check
```

Package installation or dependency changes are not needed unless the plan
introduces a dependency beyond the existing Jinja2 and msgspec dependencies.
They require explicit approval.

## Risks

### OpenAPI Ambiguity

ESI schemas contain broad and evolving constructs. A generator must not guess
ambiguous response types.

Mitigation:

- Support only documented, test-backed constructs.
- Fail clearly for unsupported constructs.
- Add supported constructs in separate, tested stages.

### Model Name Collisions

Operation IDs and component names can collide after snake-case or Python-name
conversion.

Mitigation:

- Detect collisions before rendering.
- Fail with both source names and target names.
- Do not silently rewrite names.

### Schema Reference Scope

A nested component reference may be ambiguous or cross schema-resource boundaries.

Mitigation:

- Reuse `resolve_reference_object()` and the immutable operation index.
- Reject external, cyclic, or unsupported schema scopes for the first release.

### Validation Drift

Strict msgspec decoding can reject payload fields that are present in real ESI
responses but absent from the pinned schema.

Mitigation:

- Test against captured fixtures.
- Decide unknown-field behavior per schema.
- Record schema drift as an issue rather than weakening strict decoding globally.

### Authentication Leakage

Generated code must not store credentials or access tokens in model defaults,
package constants, or source files.

Mitigation:

- Keep authentication values in `EsiAuthorization`.
- Never serialize credentials or tokens into generated source.
- Test sanitized generated output.

## Open Questions

The following decisions need explicit approval before implementation if they
affect public behavior:

1. Should the existing Python API have a compatibility wrapper, and if so, for
   how long?
2. Should generated models be immutable?
3. Should unknown msgspec fields be ignored or rejected?
4. Which success statuses and media types should be supported, including bodyless
   responses?
5. What fields should `ValidatedResult[T]` expose? Should standalone validation
   functions return `ValidationFailure` or raise on invalid data?
6. Should anonymous nested models be public exports or private implementation types?
7. What should the unified CLI command be named, and where should it be registered?
8. What are the exact sources and missing-value semantics for release metadata?
9. What is the UTC ISO timestamp format, and which related public and persisted
    timestamp representations should change?
10. What signatures and ownership rules should async request functions use?

Recommendations in this plan remain proposals until approved. Resolve
public-behavior questions before implementing the affected stages.

## Definition of Done

Issue 60 is complete when:

- A generated package is pinned to one compatibility date.
- The new generator supersedes the old builder and applies the approved
  migration approach.
- Supported response schemas become tag-grouped msgspec models.
- Operation-named validation functions accept successful responses, return
  validated output, and reject invalid payloads.
- Generated async request functions execute through eve-link and expose the
  agreed typed success and failure behavior.
- The datetime review and approved UTC timestamp refactor are complete and
  documented.
- The CLI can generate the package from cached or file-based schemas.
- Output is deterministic and overwrite-safe.
- Generated code and maintained code pass focused and full validation.
- Maintained documentation explains request factories, async requests, models,
  validation, and migration.
