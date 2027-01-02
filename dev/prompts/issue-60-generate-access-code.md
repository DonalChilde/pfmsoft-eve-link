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

## Travel Checkpoint

**Status:** Paused for travel. The worktree was clean before this checkpoint
update. The latest commit was `879c1a9` (`Refactor request factory parameter
handling`). This checkpoint update is uncommitted.

Completed:

- The unified schema generator, CLI, safe publication, generated models and
  validators, caller-owned integration guide, and retirement of the old builder
  are implemented. The user updated dependency floors, including
  diskcache-oxide 1.0.12.
- Generated factory docstrings include schema descriptions and use
  triple-double quotes. Factories share `AcceptLanguage`; required parameter
  maps use direct dictionaries, empty maps use `{}`, and optional values are
  omitted only when `None`.
- The pinned `2026-11-19` full-schema test resource supports offline generation
  and import checks. The user confirmed that keeping it in the repository is
  acceptable.
- The tracked public example and its generated package are in
  `dev/proof-scripts/access-code-example/`. Commit `879c1a9` also updated its
  generated factory files. Before that change, a live run validated status,
  Lonetrek Tritanium market history, and a read-only universe name lookup.
  No authorized characters were used.
- The full suite passed 1,186 tests before the later validator and parameter-map
  changes. After those changes, the focused factory, access-code, and schema CLI
  checks passed 54 tests. A freshly generated full-schema package passed Ruff
  and Ty. A full-suite run after the latest changes is still needed.

Resume:

1. Review the current worktree and commit history before changing anything.
   The example's generated package is tracked; preserve user changes.
2. Run focused code-generation checks, then the full suite and applicable
   Ruff, formatting, and type checks. Verify any final package smoke test
   without overwriting existing output. For ignored output, Ruff needs
   `--no-respect-gitignore`; Ty needs `--no-respect-ignore-files` and the
   generated package's parent as an `--extra-search-path`.
3. Update the Unreleased changelog for verified user-facing changes, including
   the generator, retired builder API, and relevant dependency changes.
4. Reconcile this plan's historical stage checkpoints with current results.
   Issues #60, #61, #62, and #63 were open at this checkpoint; #58 and #59
   were closed. Review issue status again before taking any GitHub action.
   Issue #64 is separate and remains deferred. Ask before pushing or opening
   pull requests; do not close issues without an explicit decision.
5. Cache-format compatibility across older diskcache-oxide releases is based
   on the upstream changelog, not an independently tested rolling upgrade or
   a cache written by 0.5.8. Do not claim those tests were performed. Ask before
   installing, removing, or syncing dependencies.

Live checks are optional unless the remaining verification requires them. Use
only a reasonable number of requests; for paginated market endpoints, select a
small region rather than The Forge. Keep executable scripts under
`dev/proof-scripts/` or a named script subdirectory, not in `proof-output/`.

## Planning Checkpoint: 2026-12-31

**Historical status:** Planning paused on 2026-12-31. No issue 60 application code, tests, or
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

The planned async result envelope mentioned at the time of this checkpoint was
superseded by the decision below on 2027-01-01.

At this checkpoint, the plan was an untracked working file. The generated package
under `dev/tmp` is ignored temporary output, not a maintained fixture.

## Status and Decisions

**Historical status before the travel checkpoint:** The #63 timestamp refactor
passed full-suite, Ruff, and Pylance checks, and the user-action reset
checkpoint is confirmed complete.
Stage 2 has added safe response-schema analysis and metadata. Stage 4 model
generation is complete locally. Stage 5 shared validation and tag-grouped
validator generation are implemented locally and pass focused tests. The
generated package smoke test compiles and imports all 208 response models and
208 validators from the cached `2026-11-19` schema. The full project suite
passed with 1,124 tests at this checkpoint. The in-memory unified generator and request
factory renderer are now implemented locally. A mocked eve-link workflow checks
the generated date and user correlation; all 121 generated Python files compile
against the cached schema. The unified CLI and staged publication are now
implemented and tested locally. The old builder API, templates, and unregistered
command have been retired with user approval. The user updated the dependency
floors and environment, including diskcache-oxide 1.0.12; the full suite passes.
The maintained integration guide and expanded mocked integration coverage are
in place. A pinned full-schema test resource exercises offline generation and
imports. One live status response passed its generated validator. The full
suite passed 1,186 tests; focused Ruff and whitespace checks passed. The user-approved
exceptions for
`GetCorporationsProjectsDetail` and `GetFreelanceJobsDetail` remain narrowly
guarded; other unsupported schemas still fail closed. Issues #61 and #62 are
committed locally. The initial response support and ownership of shared
validation types are approved.

- **Dependency:** Issue #61 tracks a runtime compatibility-date mismatch. Its
  fix must be verified before claiming end-to-end date pinning.
- **Related issue:** Issue #62 tracks tightening `EsiSuccess.http_status` so a
  successful result must have a status. It is not a prerequisite for the defensive
  validator contract, but completing it first avoids changing that public model
  during generator integration.
- **Approved:** For #62, require an integer HTTP status from `200` through `299`
  in `EsiSuccess`. Reject missing values, `None`, booleans, and non-2xx statuses
  at construction and decoding boundaries. Keep the existing bodyless,
  non-cacheable `204` rule.
- **Dependency:** Issue #63 tracks the approved timestamp refactor. Implement and
  run focused isolated tests before the development-install reset; verify the
  fresh installation before final generator integration.
- **Related issue:** Issue #64 tracks preserving non-X-Pages `page` query
  parameters in runtime requests and cache keys. It is not a prerequisite for
  #60 while the approved generation safeguard remains in place.
- **Approved:** Reuse suitable existing request-builder code and templates.
- **Approved:** The final code generator supersedes the existing builder. Retire
  its Python API without a compatibility wrapper.
- **Approved:** Generate separate `request_factory`, `models`, and `validation`
  subpackages as one complete package for third-party consumers. Callers
  integrate them with eve-link.
- **Approved:** Provide maintained documentation examples of this integration.
  Do not generate a `requests` execution subpackage.
- **Approved:** Register the unified generator as `eve-link schema generate`.
  `--to` names the parent directory for the generated package; `--package-name`
  can override its date-derived name.
- **Approved:** Create the `--to` directory and any missing ancestors. Leave
  created parent directories in place if publication later fails.
- **Approved:** A batch using generated code must use one generated package.
  Document this caller responsibility and the optional `user_data` correlation
  field.
- **Superseded:** The earlier proposal to generate async request functions and
  their `ValidatedResult[T]` envelope. Execution and result handling belong to
  callers; do not add another integration envelope.
- **Approved:** Pin the compatibility date without a caller override. Include
  operation IDs in generated function docstrings.
- **Approved:** Omit the query parameter `page` from X-Pages factories because
  eve-link owns it. Fail generation if an operation declares `page` without a
  recognized X-Pages contract.
- **Approved:** Fail generation for caller-supplied nullable path, query, or
  header parameters until their wire behavior is supported.
- **Approved:** Create a safe dereferencer for generator input before analyzing
  response schemas. Preserve supported reference siblings and provenance;
  diagnose unsupported or cyclic references instead of losing information.
- **Approved:** Use named `Literal` type aliases rather than enums for request
  arguments with finite schema-defined values.
- **Approved:** Expose a single package-level `AcceptLanguage` literal type
  for request factories instead of per-operation language aliases.
- **Approved:** Generate triple-double-quoted docstrings, including schema
  operation and parameter descriptions where available.
- **Approved:** Document each success status and its result shape in generated
  request factory and validation function docstrings.
- **Approved:** All release metadata constants are required. Fail generation
  with a clear diagnostic if any value is missing. Accept
  `--schema-received-at` for file or stdin input lacking a receipt timestamp.
- **Approved:** Resolve file and stdin receipt timestamps before schema loading.
  Treat missing and null envelope timestamps alike, compare supplied and input
  timestamps as instants, and reject malformed or conflicting values.
- **Approved:** Stage and validate the package in a temporary sibling directory.
  With `--overwrite`, replace the whole destination using a backup and restore
  it where possible on failure. Do not claim the replacement is atomic.
- **Approved:** Validation returns a generic `ValidatedSuccess[T]` containing
  the typed `validated_model` and the original `EsiSuccess`.
- **Approved:** `ValidationFailure` preserves the original `EsiSuccess` and a
  sanitized validation error, distinct from a request failure.
- **Approved:** `ValidationFailure` exposes `success`, `operation_id`, `code`,
  and a safe `message`.
- **Approved:** Validators return `ValidatedSuccess[T]` or `ValidationFailure`
  for response data that does not match the model. Unexpected programming
  errors still raise.
- **Approved:** Use `msgspec.UNSET` to distinguish an omitted optional response
  field from an explicitly null field.
- **Approved:** Check every `oneOf` branch against the original schema, then
  convert the sole matching branch. Zero or multiple matches are invalid,
  except for the documented freelance parameters exception.
- **Approved:** For the known `2026-11-19` freelance parameters schema, validate
  only the parameter map and object shapes. Document that the objects' contents
  and their `oneOf` variants are not validated.
- **Approved:** For `GetCorporationsProjectsDetail` in the known `2026-11-19`
  schema, represent only
  `configuration.oneOf[16].unknown.data` as `object`. Preserve its decoded JSON
  value without validating its inner shape. Verify that the schema still has
  the approved description/examples-only shape at the exact path; otherwise
  fail generation. Document this limited guarantee. Other unsupported shapes
  continue to fail generation.
- **Approved:** Enforce `uniqueItems` using JSON value equality while retaining
  arrays as ordered lists. Include this constraint when checking `oneOf` branches.
- **Approved:** Treat response `format` values as type annotations initially;
  document that integer bounds and date or UUID syntax are not format-validated.
- **Approved:** Validated models provide a data-shape guarantee but need not
  mirror the original JSON shape one-to-one. Preserve the original ESI response
  body separately in the retained success.
- **Approved:** Validation failure codes are `invalid_status`,
  `unsupported_status`, and `invalid_response`, with safe messages.
- **Approved:** Reject undefined extra response properties. Where the schema
  defines an `additionalProperties` value schema, validate the extra values and
  include them in the validated model, except for the documented freelance
  parameters exception.
- **Approved:** Represent map-only objects as typed dictionaries. Represent
  objects with both declared and additional properties as frozen structs with a
  typed, collision-safe `additional_properties` field.
- **Approved:** For now, skip schemas containing
  `additionalProperties: true` and list skipped schemas and reasons in the
  generated package's top-level docstring.
- **Approved:** Fail generation with a clear diagnostic for other unsupported
  constructs, statuses, and media types. Leave existing output untouched.
- **Approved:** An `EsiSuccess` with `http_status=None` is invalid response data,
  even if its body matches a generated model.
- **Approved:** Validate schema-declared `200` and `201` JSON bodies by status;
  require a bodyless `204` and return `None`; use a union for differing success
  shapes; return `ValidationFailure` for undeclared statuses.
- **Approved:** Defer other success statuses and media types. Report unsupported
  schema declarations clearly during generation.
- **Approved:** Generated object models use frozen `msgspec.Struct` types,
  except for map-only objects. Lists and dictionaries remain mutable;
  immutability is shallow.
- **Approved:** Use operation-named object models and response type aliases for
  map-only objects, arrays, scalars, and bodyless successes.
- **Approved:** Nested models are public within their tag module, with
  deterministic names and collision detection.
- **Approved:** Provide both precisely typed direct validator imports and a
  generated lookup for dynamic operation IDs. Dynamic lookup uses a read-only
  success protocol with `validated_model: object`.
- **Approved:** Place shared validation result and lookup protocol types in
  `pfmsoft.eve_link.validation`. Re-export `ValidatedSuccess` and
  `ValidationFailure` from `pfmsoft.eve_link`. Record the generating version,
  but do not restrict use to it or promise a wider compatibility range.
- **Approved:** Use `whenever.Instant` for UTC timestamp arithmetic where
  practical, and ISO strings from `Instant.format_iso()` for eve-link timestamps
  in serialized models. Preserve received headers and ESI response bodies.
  Breaking changes are acceptable; existing installations and stored data can
  be reset manually.
- **Proposed:** Remaining model details and implementation stages below require
  further design and approval.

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

The later user edits bring the datetime review into scope. The 2027-01-01
decision supersedes the earlier plan for generated execution functions.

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

1. Identifies the exact ESI compatibility date and sets it on generated requests.
2. Provides typed request-builder functions by operation ID.
3. Provides msgspec response models for supported ESI schemas.
4. Provides operation-named validation or decoding functions.
5. Groups generated modules by ESI tag.
6. Uses deterministic sorting and stable file names.
7. Works from a cached schema or a schema file.
8. Refuses to overwrite existing output without an explicit overwrite option.
9. Reports unsupported OpenAPI constructs instead of silently producing wrong types.
10. Supports caller-owned integration with eve-link's execution results.
11. Preserves or explicitly exposes validation failure.
12. Documents operation IDs, release metadata, and integration for consumers.

## Non-goals

The first implementation does not need to:

- Generate an eve-link client class for every package.
- Generate request-execution functions or a `requests` subpackage.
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

Retire this API as part of the replacement without a compatibility wrapper.
Document migration to the new generator and generated imports. The
request-builder command implementation is currently unregistered. Do not
describe it as an available command or register it solely for compatibility.

Register the unified CLI as `eve-link schema generate`. For example:

```bash
eve-link schema generate --date 2026-11-19 --to ./generated
```

By default, this creates `./generated/esi_schema_2026_11_19/`. Use `--from`
for a schema file and `--package-name` to override the generated package name.

The unified command always generates the full package, including request
factories, models, and validation, with one pinned compatibility date.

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

`request_factory` builds `EsiRequest` objects. `models` provides msgspec models,
and `validation` converts successful responses to validated output. The caller
executes requests through eve-link.

The package initializer defines these required release constants:

| Constant | Source |
| --- | --- |
| `COMPATIBILITY_DATE` | Schema `info.version` |
| `SCHEMA_RECEIVED_AT` | Cached or supplied schema receipt timestamp |
| `AVAILABLE_LANGUAGES` | Schema's `Accept-Language` enum |
| `DEFAULT_LANGUAGE` | Schema's `Accept-Language` default |
| `DEFAULT_TENANT` | Schema's `X-Tenant` default |
| `GENERATOR_VERSION` | Installed eve-link version at generation |

Fail generation with a clear diagnostic naming any missing value. Do not invent
timestamps or silently substitute defaults. For file or stdin input without
receipt metadata, accept an explicitly supplied receipt timestamp through a
`--schema-received-at` option. Accept an ISO 8601 timestamp with an offset and
normalize it to UTC. Resolve and validate receipt timestamps before passing
input to the existing loader, where applicable; its timestamp argument alone
does not override envelope timestamps.

Apply the following rules to raw schemas and both envelope forms
(`dereferenced_schema`, optionally with `raw_schema`, and `schema`). Treat an
omitted timestamp field like `null` in an otherwise valid envelope:

| Input timestamp | CLI timestamp | Result |
| --- | --- | --- |
| Present | Omitted | Use the input timestamp |
| Missing or null | Present | Use the CLI timestamp |
| Present | Same instant | Use the timestamp, normalized to UTC |
| Present | Different instant | Fail clearly |
| Missing or null | Omitted | Fail clearly |

Reject malformed input or CLI timestamps, including when another timestamp is
valid. Compare instants rather than their string formatting. Document the
accepted input forms. The receipt timestamp is when the schema was received,
not its publication time.
`DEFAULT_LANGUAGE` and `DEFAULT_TENANT` are defaults, not compatibility-date
pins.

The initializer's module docstring must also list skipped schemas and the
reasons for skipping them, as described under Additional Properties.

This layout changes the existing generated imports. Decide and document any
migration guidance.

## Proposed Generator Source Layout

This layout is for the generator maintained in eve-link, not the package it
generates. Names and file boundaries are proposals; keep the implementation
smaller if separate files are not needed.

```text
src/pfmsoft/eve_link/
    codegen/
        __init__.py
        generator.py
        schema.py
        names.py
        request_factory.py
        models.py
        validation.py
    templates/
        codegen/
            package_init.py.j2
            request_factory_init.py.j2
            request_factory_tag.py.j2
            models_init.py.j2
            models_tag.py.j2
            validation_init.py.j2
            validation_tag.py.j2
    cli/
        schema/
            generate.py

tests/pfmsoft/eve_link/
    codegen/
        test_generator.py
        test_schema.py
        test_request_factory.py
        test_models.py
        test_validation.py
    cli/
        schema/
            test_generate.py
```

Suggested responsibilities:

- `generator.py` coordinates schema analysis, rendering, and an in-memory
  collection of generated files. It does not execute ESI requests.
- `schema.py` derives the shared, pinned generation metadata and response
  shapes. Reuse the existing operation index and safe reference-resolution
  primitives where applicable. Use the new safe dereferencer before analyzing
  response schemas.
- `names.py` handles deterministic Python names and collision diagnostics
  shared across generated modules.
- `request_factory.py`, `models.py`, and `validation.py` prepare and render
  their respective generated subpackages. They use shared schema metadata and
  naming decisions rather than indexing the schema independently.
- `templates/codegen/` contains Jinja templates. Reuse suitable existing
  request-builder templates and keep templates focused on rendering.
- `cli/schema/generate.py` is a proposed thin CLI adapter for schema input,
  output options, and safe publication. Register it as
  `eve-link schema generate`.
- Tests mirror the generator and cover generated package imports and behavior,
  plus the registered CLI. Split test files only where helpful.

Place `ValidatedSuccess`, `ValidationFailure`, `ValidatedSuccessView`, and
`Validator` in `pfmsoft.eve_link.validation` for generated packages to import.
Re-export `ValidatedSuccess` and `ValidationFailure` from `pfmsoft.eve_link`.
This shared module is separate from each generated package's `validation`
subpackage. Record the generating eve-link version as `GENERATOR_VERSION`. For
now, do not claim compatibility beyond the generating version, and do not enforce
an exact-version restriction. The recorded version is provenance and does not
by itself prove runtime compatibility.
The existing `request_builder/` package, its templates, and its tests are
starting points for reuse; retire the existing Python API without a wrapper.
Do not edit the externally maintained `snippets/` package.

## Compatibility-Date Pinning

The generated package targets one compatibility date. Generated callers must not
be able to select a different date through function arguments or headers.

The existing runtime selects schemas using `EsiRequest.compatibility_date`
and owns the `X-Compatibility-Date` header. The old template instead exposes
that header and does not set the request field. The replacement must set the
request's compatibility-date field to the generated date and let the runtime
construct its header. If that date is unavailable at execution, surface the
failure instead of falling back to `latest`.

Issue #61 tracks a known gap: when eve-link uses a directly injected schema
index, it can currently ignore a different explicit request date. The guarantee
is not yet true for that runtime configuration. Fix and verify that issue
before claiming the generator is pinned end to end.

Generated requests are mutable, and validators receive `EsiSuccess` without
request context. Callers must not change a generated request's compatibility
date and must select the matching package and operation validator. When request
context is available, check its date and operation before dispatching; handle
missing context explicitly. The validator cannot independently prove the
request's date or operation from `EsiSuccess` alone.

Test a generated factory used with eve-link when the runtime's latest schema
differs from the generated date. Also test that no generated argument can
override the date. Before completion, verify the #61 fix and test that a
mismatched injected index is rejected before transport.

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

For an operation whose pagination is identified as X-Pages, omit its `page`
query parameter from the generated factory; eve-link supplies it internally.
If an operation declares a `page` query parameter but is not identified as
X-Pages, fail generation with a diagnostic naming the operation. Do not
silently omit the parameter or publish a partial package. The cached
`2026-11-19` schema has 38 operations with a `page` query parameter, all
identified as X-Pages.

Issue #64 tracks the separate runtime fix for non-X-Pages `page` values. Keep
the generation safeguard unless a later decision changes this plan after that
runtime behavior is verified.

For caller-supplied path, query, and header parameters, fail generation when
the schema permits `null`. Name the operation, parameter, and location in the
diagnostic, and leave existing output untouched. Do not silently omit an
explicit null or serialize it as the Python string `"None"`. Preserve the
existing omission behavior for optional, non-nullable parameters. The cached
`2026-11-19` schema has no nullable request parameters.

Future support requires an agreed wire encoding and a way to distinguish
omission from an explicit null, such as `msgspec.UNSET`. It is not part of the
first generator implementation.

Generated request factories must let callers supply the optional `user_data`
string and pass it to `EsiRequest` without inventing an identifier or requiring
one. When omitted, preserve the request model's omitted-field semantics.

For supported finite schema-defined request argument values, generate a named
`Literal` alias and use it in the request factory signature.
For example:

```python
from typing import Literal

type OrderType = Literal["buy", "sell"]
```

Callers pass the underlying values directly. Type hints do not enforce values at
runtime: retain schema-based request validation and surface invalid values.
Handle supported optional parameters according to their schema and the policy
above. Report unsupported literal values or naming collisions explicitly. This
decision applies to request arguments; response model representation remains
a separate decision.

Generated factory and validation function docstrings must identify the original
ESI operation ID.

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
- Explicit arrays, including `uniqueItems`
- `oneOf` branches with exactly-one-match semantics
- Schema-constrained additional properties, including nested map values

Unsupported constructs must produce a clear diagnostic rather than an `Any`
model. Apply the specific skip policy for `additionalProperties: true` below.
Fail the entire generation for other unsupported constructs, leaving any
existing destination untouched.

Treat response `format` as a type annotation initially: `int64` maps to `int`,
and date, date-time, and UUID values remain `str`. Do not claim that format
alone validates integer bounds or date and UUID syntax. Preserve the strings
without normalization. Continue to enforce the supported schema requirements,
including required fields, enums, and `oneOf`. Document this scope instead of
claiming complete OpenAPI value validation.

### Array Uniqueness

When `uniqueItems` is `true`, reject duplicate items with `invalid_response`.
When it is `false` or omitted, allow duplicates. Reject an invalid
`uniqueItems` declaration during generation.

Compare original JSON values, including nested arrays and objects, using JSON
value equality: `1` and `1.0` are equal, but `true` and `1` are not. Object
member order does not affect equality. Apply the same rule when checking
original-schema `oneOf` branches. Review the existing parameter validator's
JSON equality logic for reuse or extraction.

Return lists in their original order, not sets. Uniqueness is checked at
validation time; callers can still mutate the lists afterward.

### Safe Dereferencing

Create a safe dereferencer for generator input. Prefer the raw schema when it
is available, including in cached envelopes, and dereference it before response
schema analysis. Ensure the input path does not first pass raw input through the
existing lossy dereferencer.

The dereferencer must:

- Resolve supported local references using the existing reference-resolution
  primitives where applicable.
- Preserve the semantics of supported sibling fields, including descriptions
  and examples on schema references. Do not silently discard validation
  keywords or use a naive dictionary merge that changes their meaning.
- Reject unsupported sibling constraints and unsupported reference forms with a
  clear diagnostic, rather than weakening the schema.
- Detect cyclic references and reject them clearly for the first release.
- Retain source reference provenance for deterministic names and diagnostics.

The current `resolve_internal_refs()` replaces an entire reference object with
its target, dropping sibling fields. Do not use its output as evidence that the
original schema had no sibling constraints. If only an already-dereferenced
schema is supplied, use the supplied shape and document that previously lost
information cannot be recovered or checked.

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

Primary and nested models must be publicly importable from their tag module.
Expose tag modules through `models/__init__.py`; do not re-export every model at
the package root.

### Model Shape

Generated object models must be frozen `msgspec.Struct` types, except for
map-only objects with schema-defined additional values.

Example object shape:

```python
import msgspec


class GetStatusResponse(msgspec.Struct, frozen=True):
    players: int
    server_version: str
    start_time: str
```

`frozen=True` prevents field reassignment but does not freeze nested lists or
dictionaries. Keep those containers mutable rather than adding deep-freezing
machinery. Document that immutability is shallow and callers should treat
validated nested values as read-only when sharing results. Space savings come
primarily from `msgspec.Struct`, not necessarily from freezing.

The plan may add field-name aliases when an ESI field cannot be represented as a
Python identifier. Apply the approved additional-properties policy below.

Represent required non-nullable fields as `T` and required nullable fields as
`T | None`. For optional fields, use `msgspec.UNSET` as the missing-value
default: `T | msgspec.UnsetType` for non-nullable fields and
`T | None | msgspec.UnsetType` for nullable fields. An omitted optional
non-nullable field is valid; an explicit `None` is not. Do not invent schema
defaults.

The intended response type name is the operation ID with `Response` appended.
The following response representations are **approved**:

- Object with declared properties: an operation-named `msgspec.Struct`.
- Map-only object: an alias such as `type ExampleResponse = dict[str, int]`.
- Array: an alias such as `type GetHistoryResponse = list[GetHistoryItem]`,
  without adding an `items` wrapper absent from the ESI response.
- Scalar: an alias for the schema type, such as
  `type ExampleResponse = str`.
- Bodyless success: an alias for `None`.

For multiple success shapes, the approved approach is a union of the applicable
response types, such as `type GetBidsResponse = list[GetBidsItem] | None`.

The validator selects the applicable shape by HTTP status before validating the
body; it must not guess the status from the shape.

### Additional Properties

Generated validators must apply this policy to response objects at every nesting
level, except for the documented freelance parameters exception below:

- If `additionalProperties` is omitted, reject extra properties with
  `ValidationFailure`; do not ignore or silently discard them.
- If an `additionalProperties` value schema exists, validate every extra value
  against it and include those values in the validated model. Invalid values
  return `ValidationFailure`.
- If `additionalProperties` is `false`, reject extra properties.
- If `additionalProperties` is `true`, skip the affected schema at generation
  time and report it as unsupported.

Rejecting extras when the keyword is omitted is an intentionally stricter
generated-validator policy than the schema's default allowance. Document that
distinction and the possibility that a newly added ESI field causes validation
to fail.

For `additionalProperties: true`, including when nested or referenced:

- Record each skipped schema's name or schema path and the reason in the
  generated package's `__init__.py` module docstring. Include every skipped
  schema and use stable ordering; say when none were skipped.
- Identify affected operations or generated artifacts in the report. Do not
  emit imports or lookup entries that refer to skipped code.
- If a response model depends on a skipped schema, omit that model and its
  validator rather than substitute `Any` or claim full validation. Unaffected
  code should still be generated. A request factory can remain available if it
  does not depend on skipped code.
- Ensure the resulting package imports successfully, and report these omissions
  in maintained usage documentation. Do not expose caller-supplied secrets in
  the report.

The cached `2026-11-19` schema contains 500 explicitly typed object schemas that
omit the keyword and two schema-valued declarations:

- `MetaChangelog.changelog` maps arbitrary keys to arrays of
  `MetaChangelogEntry`.
- `FreelanceJobsDetailConfiguration.parameters` maps arbitrary keys to values
  described by `oneOf`.

The `oneOf` alternatives in the latter overlap. Under the general
exactly-one-match and strict extra-property rules, no value in a nonempty
`parameters` map can pass. Apply the approved exception below to that known
schema rather than silently producing an unusable validator.

Elsewhere, evaluate exactly-one-match semantics against the original schema;
do not make alternatives artificially exclusive by applying the stricter
omitted-property policy during branch selection. Validate all branches
individually against the original schema and convert the sole matching branch
to its typed model. Return an `invalid_response` failure for zero or multiple
matches. Do not rely on direct msgspec conversion of unions of untagged structs.
Apply the documented format-as-annotation policy when checking branches. If a
construct cannot be supported faithfully within this scope, fail generation
explicitly rather than claiming the response is fully validated.

#### Freelance Parameters Exception

For `FreelanceJobsDetailConfiguration.parameters` in the known `2026-11-19`
schema, represent the value as `dict[str, dict[str, object]]`. Require a
string-keyed map whose values are string-keyed objects, but do not validate the
contents of those objects or select among their `oneOf` branches. Preserve those
contents without mutating the original response. Return `invalid_response` if
the map or one of its values does not have the required shape.

Limit this exception to that compatibility date and component path. Verify that
the schema matches the known component and variant structure before applying
the exception; if it differs, fail generation with a clear diagnostic instead
of applying it blindly. Other schemas retain the normal `oneOf` rules.

Document the reduced guarantee in the generated package and the affected
validator, as well as in maintained usage documentation. Continue normal
validation of all other response fields and retain the original `EsiSuccess`.

#### Corporation Project Data Exception

For `GetCorporationsProjectsDetail` in the known `2026-11-19` schema, the
`configuration.oneOf[16].unknown.data` schema declares only `description` and
`examples`. Represent that field as `object`, preserving its decoded JSON value
without validating its inner shape. Apply the exception only when the operation,
compatibility date, exact schema path, and annotation-only shape match. If the
schema changes, fail generation rather than broadening the exception. Other
fields and `oneOf` branches retain normal validation. Document the reduced
guarantee in the generated model and validator and in maintained usage
documentation. The original `EsiSuccess` body remains available separately.

Use these approved representations for schema-defined additional properties:

- If the object is map-only, use a typed dictionary such as
  `dict[str, list[MetaChangelogEntry]]`.
- If the object has both declared and additional properties, use a frozen
  `msgspec.Struct` with its declared fields and a typed dictionary field named
  `additional_properties`. If that attribute name collides with a declared
  field, choose a deterministic, collision-safe alternative and document it.
- Partition declared and additional keys without mutating the response body.
  Validate each additional value against its schema before including it in the
  dictionary. Preserve all extra keys, including one named
  `additional_properties`. Invalid values return `ValidationFailure`.

The validated model need not serialize to the original JSON shape; the retained
success preserves the original response body separately. Test nested objects,
key collisions, `oneOf` ambiguity, and invalid map values.

### Response Statuses

The following initial status handling is **approved**:

- For schema-declared `200` and `201` responses, validate the JSON body using
  the schema for that status.
- For `204`, require a bodyless response and validate it as `None`.
- For multiple declared success statuses, select the status-specific response
  schema and expose a union when the success shapes differ.
- Report an undeclared response status as a `ValidationFailure`.

Defer support for other declared statuses and media types. Fail generation with
a clear diagnostic for unsupported schema declarations, leaving any existing
destination untouched; do not generate a misleading validator or guess a
response shape.

The cached `2026-11-19` ESI schema declares only `200`, `201`, and `204`
success statuses. Its `200` and `201` responses declare `application/json`.
Most `204` responses have no content declaration; two declare an empty JSON
schema. Treat `204` as bodyless despite that empty schema. Other releases may
declare additional statuses or media types.

The validator receives an `EsiSuccess`, whose detailed headers are optional.
Do not assume it can inspect a response content-type header. Define media-type
support using the schema and available response data, and document any runtime
limitations.

Generated validation functions must not treat HTTP failures as successes.
Until #62 tightens the model, it can be constructed with `http_status=None`.
Validators must report that value or another invalid status as a
`ValidationFailure` if such an invalid success reaches them, retaining the
original success and a safe diagnostic. They must not infer a status from the
body. After #62, test rejection at the public model boundary and exercise the
defensive validator path with an appropriate invalid test double if necessary;
do not weaken the model contract to construct the test case. A valid 2xx status
that a particular validator does not support remains `unsupported_status`.

Document each declared success status and its response shape in the generated
request factory and validation function docstrings. Include the schema's description
when available, and distinguish an empty array from a bodyless response. Ensure
the documentation reflects the actual generated return contract. Do not invent
descriptions for statuses that lack them.

For example, the cached `2026-11-19` schema describes
`GetContractsPublicBidsContractId` as returning a bid array for `200` and a
bodyless response for `204` when the contract expired or was recently accepted.
`GetContractsPublicItemsContractId` has the same pair of success statuses.
A possible response type for the bids operation is
`list[GetContractsPublicBidsContractIdItem] | None`.

## Validation and Result API

Operation-named validation functions accept `EsiSuccess`, validate its data
using msgspec, and return `ValidatedSuccess[T]` or `ValidationFailure`:

```python
@dataclass(slots=True, kw_only=True)
class ValidatedSuccess[T]:
    validated_model: T
    success: EsiSuccess
```

These shared result types and the lookup protocol live in eve-link, not in each
generated package. Generated packages record the generating eve-link version;
they do not promise a wider compatibility range or restrict use to that version.

The original success retains HTTP status, timestamps, cache status, optional
details, and the unvalidated payload. The wrapper must not treat a failure as a
success or execute a request. Generated validation functions should have
operation-specific names such as `validate_get_status` and document the
operation ID.

The earlier `ValidatedResult[T]` design served generated async functions and is
superseded. Do not add a separate result envelope for caller-owned integration.

The approved `ValidationFailure` design is:

```python
@dataclass(slots=True, kw_only=True)
class ValidationFailure:
    success: EsiSuccess
    operation_id: str
    code: str
    message: str
```

Use these `code` values for programmatic handling:

- `invalid_status`: the status is `None`, a boolean, not an integer, or not a
  successful HTTP status.
- `unsupported_status`: the success status is not declared or supported for
  the operation.
- `invalid_response`: the body does not match the expected schema, including
  unexpected properties.

Report unsupported schemas during generation rather than as response-validation
failures. `message` must be a safe explanation that does not contain response
values. Do not expose raw msgspec error text by default; it may contain response
data. Add a field path only if it can be obtained reliably without parsing
unstable error strings.

The retained `success.data` may contain sensitive information. Document that
callers must take care when logging the failure or original response. Unexpected
programming errors must not be converted into validation failures. Define
behavior for bodyless successes, multiple success statuses, arrays, and scalar
responses.

### Validator Lookup and Typing

Offer two paths:

- Import an operation-specific validator directly to retain its exact response
  type, such as `ValidatedSuccess[GetStatusResponse] | ValidationFailure`.
- Look up a validator by operation ID for dynamic dispatch. An unknown operation
  ID must raise a clear error.

The dynamic lookup uses this broader, read-only structural interface:

```python
from collections.abc import Callable
from typing import Protocol

class ValidatedSuccessView(Protocol):
    @property
    def validated_model(self) -> object: ...

    @property
    def success(self) -> EsiSuccess: ...

type ValidationOutcome = ValidatedSuccessView | ValidationFailure
type Validator = Callable[[EsiSuccess], ValidationOutcome]
```

The lookup returns `Validator`. It preserves the success/failure distinction but
does not claim a precise model type when the operation ID is known only at
runtime. Direct imports keep precise static types. The read-only protocol does
not require `ValidatedSuccess` itself to be immutable or covariant.

Do not generate hundreds of overloads in the initial implementation. Consider
them later if needed, after measuring type-checker performance. Verify the
generated annotations with the project's type checker.

## Caller-Owned Integration

Consumers compose the generated code with eve-link:

```text
request builder -> eve-link execution -> decode result -> typed model
```

- Build an `EsiRequest` with the matching factory, preserving its pinned date.
- Execute it through the caller's eve-link instance and consume the job in an
  async context manager.
- Inspect `EsiResult`, preserve its warnings and request context, and handle
  `EsiFailure` separately from response validation failures.
- Check the request date and operation against the generated package when
  context is available. Select the matching validator and validate only
  `EsiSuccess`; do not change a generated request's date.
- Use a direct validator import when the operation is known statically, or the
  generated lookup for dynamic dispatch.
- For batches, use factories and validators from one generated package only.
  This is a caller responsibility, not an enforcement feature of the lookup.
- Results can arrive out of order. Select the matching operation validator using
  the returned request context; `input_index` correlates the submitted position.
  An optional caller-supplied `user_data` string can identify a particular
  request when its submitted request is available in the result.
- Handle a missing `result.request` explicitly for invalid or unsafe input;
  such a result cannot supply `user_data` or an operation ID. The caller owns
  identifier uniqueness and must not put secrets in `user_data`.

Maintained documentation must show a complete integration example and explain
job lifecycle, result and failure handling, the single-package batch limitation,
and operation and `user_data` correlation. Explain that `user_data` appears in
`result.request`, not as a top-level result field, and may be absent.
It must use the final approved validator contract, not invent one in advance.

## Datetime Review and Refactor

Review current datetime use across maintained application code, public APIs,
protocols, persisted data, and tests. Do not edit the externally maintained
`snippets` package without explicit permission.

The current `EsiSuccess.received_at` and `expires_at` are timezone-aware
`datetime | None` values normalized to UTC. Store UTC timestamps in serialized
models as strings produced by `Instant.format_iso()`. Retain existing `None` and
unset behavior where appropriate. Validate or construct timestamps through
`Instant` so strings representing eve-link timestamps are UTC.

Use `Instant.now()` for a new local receipt time and `Instant` for UTC timestamp
arithmetic where practical. Preserve an available transport receipt time and
reuse the stored receipt time for a cache hit; do not generate a fresh time for
the hit. Calculate expiry from HTTP cache policy, and leave it absent when no
expiry is available. Preserve received HTTP headers and ESI response bodies,
including timestamp strings in those bodies.

Use the appropriate parser at each input boundary. `Instant.parse_iso()` accepts
ISO strings with UTC offsets; `Instant.parse_rfc2822()` accepts common HTTP
dates but does not accept every historical HTTP-date format. Preserve supported
HTTP parsing behavior and test it before replacing a parser.

Review related public timestamps such as `EsiCacheStatus.expires_at`, and account
for cache, rate-limit, archive, CLI, serialization, and documentation impacts.
Durations and date-only values are not UTC instants. Public API breaking changes
are allowed. Existing installations and stored data may be reset manually;
document the fresh-install procedure instead of requiring a data migration.

## CLI Requirements

The implementation should:

- Add and register a unified command as part of the replacement.
- Accept input from `--from`, stdin, or the cached schema.
- Accept `--date` for a pinned cached schema.
- Accept `--schema-received-at` for file or stdin input, including when
  comparing it with existing receipt metadata.
- Require `--to` as the parent directory for package output.
- Create the output parent and missing ancestors when needed.
- Support `--package-name`.
- Support `--overwrite`.
- Support `--quiet`.
- Detect the final output directory before writing any files.
- Generate and validate the complete package in a temporary sibling directory
  before publishing.
- Write only package files, no temporary files in the generated package.

Without `--overwrite`, never replace an existing destination, including when
one appears concurrently. With `--overwrite`, move the existing package
directory aside as a backup, publish the staged package, and remove the backup
after publication. Replacing the whole directory also removes any caller-added
files it contained; document this behavior.

If publication fails, restore the backup where possible and report the error
and any recovery location. Surface backup removal or restoration failures
explicitly and describe the actual state of the destination. An interruption
may leave a backup requiring manual recovery. Do not describe the multi-step
replacement as atomic.

Evaluate whether any of the unregistered command's input and output handling can
be reused. Do not retain a separate command unless that is explicitly decided.

## Proposed Order of Work

The stages below group work by topic. Follow this order rather than treating
their numbers as execution dependencies. The five issues are open as of
2027-01-01. The #61 and #62 implementations are tested locally; no issue
closure or development-install reset is recorded here. Track #64 independently
of the ordered work below.

The project `.venv` loads an editable installation from this checkout; no
`eve-link` executable was found on the shell's current `PATH`. The focused
request-builder baseline passed 8 tests. The #61 schema-selection and facade
test files passed 216 tests. The #62 model and facade test files passed 245
tests. The full suite passed 1,055 tests after those changes. These checks did
not sync dependencies.

### Historical pause checkpoint: 2027-01-01

The #61 and #62 changes are in local commit `f183cf0`. The #63 changes are
uncommitted and incomplete. The new
`src/pfmsoft/eve_link/_timestamps.py` file is untracked and must be included
if the worktree is saved in a work-in-progress commit.

Work in progress:

- Success and cache-status models use UTC ISO strings, and HTTP cache
  calculations and cache entries preserve receipt-time precision.
- Transport receipt times, pagination metadata, schema check times, and parts
  of persistent rate-limit timestamp handling use `Instant` or canonical ISO
  strings. Focused tests cover these changes, including CLI archive output.
- The latest unfinished change also normalizes the transport response's
  `retry_after`, `error_limit_reset`, and `monolith_retry_after` fields to ISO
  strings. Its consumers and backend contracts have not yet been reconciled.
- Related API, caching, reset, and changelog documentation is drafted but must
  be checked against the finished implementation.

**Known blocker:** `EveLink._persist_response_cooldown()` can pass an ISO string
to `PersistentRateLimitState.set_cooldown()`, which currently requires an aware
`datetime`. The isolated shared-state 420 test sends a second request instead
of honoring the first response's cooldown. Do not send live requests with this
editable worktree until the integration is fixed and verified.

The full suite passed 1,071 tests before the latest pagination and transport
cooldown changes; that result does not validate the current worktree. At the
pause point:

- `uv run --no-sync pytest -q tests/pfmsoft/eve_link/test_rewrite_api.py -k 420_reset_blocks_other_routes_in_shared_state --tb=short`
  fails: the second request is sent.
- The focused fake-backend cooldown test also fails because it receives a
  string instead of the expected `datetime`.
- Ruff reports an unused `ceil` import in `http.py` and formatting changes
  needed in `protocols.py` and `test_http_backends.py`.

On resumption, define and implement one consistent timestamp contract for
transport cooldown metadata, the facade, built-in and custom rate-limit
backends, and error reporting. Preserve cooldown precision and fail closed.
Update dependent tests and documentation, rerun focused rate-limit and
transport tests, then run the full suite and relevant Ruff and Pylance checks.
Do not treat #63 as complete until these checks pass. The documentation build
was not run because its normal output directories already exist.

At the historical pause, the project `.venv` was editable and loaded this checkout.
With the shell settings and no explicit directory argument, the selected application
directory resolves to `dev/app-dir`; the runtime stores are its `http_cache`
and `rate_limit` directories, and schemas are in `schema_cache`. Other flags,
environments, or processes may select different locations. No installation,
data reset, issue closure, or live request was performed.

### Resumed implementation checkpoint: 2027-01-01

Resolved the cooldown integration mismatch. `HttpResponse` exposes cooldown
deadlines as UTC ISO strings, and the `RateLimitBackend.set_cooldown` contract
accepts aware `datetime`, `whenever.Instant`, or offset ISO 8601 strings. The
built-in backend validates these inputs and persists canonical UTC ISO strings.
Rate-limit reservations, capacity deadlines, persisted-ledger comparisons,
transport retry deadlines, and HTTP date parsing now use `Instant` where
appropriate. `RateLimitReservation` timestamps and
`RateLimitCapacityError.available_at` are also `Instant` values. The historical
HTTP-date parser remains in place for legacy HTTP date forms.

Validation completed:

- The focused rate-limit, HTTP transport, API, pagination, schema-provider,
  and CLI adapter suites passed: 480 tests.
- The full suite passed: 1,071 tests.
- Ruff check and format checks passed for all changed Python files.
- Pylance reported no errors in the changed Python files.
- Shared-state 420 and fake-backend cooldown regressions are covered by the
  passing focused suite.

No install, data reset, issue closure, or live request was performed. The
implementation is ready for the user-action checkpoint in step 5 below. Recheck
the selected application and data paths before any later reset; do not clear
shared rate-limit state or mix old and new processes without the user's
confirmation.

### Fresh environment and Stage 2 checkpoint: 2027-01-01

The user confirmed the development-install replacement and runtime reset. The
selected environment is the project `.venv` with Python 3.15. Package metadata
reports version `0.5.1` and an editable install from this checkout; the imported
module loads from `src/pfmsoft/eve_link`. `eve-link --version` reports `0.5.1`.
The resolved application directory is `dev/app-dir`; `http_cache` and
`rate_limit` are absent. The schema cache remains and contains the pinned
`2026-11-19` schema with its recorded receipt timestamp
`2027-01-01T15:59:23.215579821Z`. No live request was made.

Stage 2 is complete locally. The internal codegen schema analyzer resolves
supported local schema references, preserves supported reference annotations
and provenance, rejects unsupported or cyclic references, extracts
status-specific response metadata and object fields, groups deterministic
operation response names, and records unsupported or skipped schemas. Analysis
of the cached pinned schema produced 210 status-specific responses, 208
operation-level response candidates, and no diagnostics. The focused codegen
and schema-reference tests passed: 61 tests. Ruff and Pylance checks passed.

Stage 4 response model generation is now in progress. The current code changes
remain uncommitted; do not treat this checkpoint as a commit.

The model renderer creates deterministic tag modules with strict, frozen
`msgspec.Struct` classes, typed map-only models, optional-field
`msgspec.UNSET`, nullable types, enums, nested models, aliases, arrays, and
bodyless status unions. It implements the approved, guarded `object` exception
for `GetCorporationsProjectsDetail.configuration.oneOf[16].unknown.data`.
Focused codegen tests pass (19). The pinned schema generated 40 model files
across 39 tag modules for all 208 operation candidates; each generated module
compiled and imported in an isolated temporary package. The full test suite
passed (1,090), and Ruff and Pylance checks passed. The generated modules were
temporary validation output and were removed.

1. **Establish the baseline (completed).** Review the existing builder and reusable tests
   (stage 1). Confirm the active development installation and project environment
   are distinct or shared; do not assume the installation is editable. Run
   focused baseline checks without syncing or installing dependencies.
2. **Fix date selection (#61; completed locally).** Test explicit matching and mismatched dates,
   malformed dates, omitted dates, `None`, and `latest`. Verify run, validate,
   and cache-check workflows reject mismatches before HTTP transport. This is
   required before claiming that generated requests are pinned end to end.
3. **Tighten success status (#62; completed locally).** Require an integer from `200` through `299`;
   reject missing, null, boolean, and non-2xx statuses at public construction
   and decoding boundaries. Keep the `204` rules and test live, cache,
   revalidation, and pagination paths. A `304` revalidation uses the cached
   response status, not `304` as an `EsiSuccess` status. This issue is scheduled
   before generator integration to group public-model changes; the generator's
   defensive invalid-status handling does not depend on its completion.
4. **Refactor timestamps (#63; stage 3; implementation complete).** Implement
   the approved `Instant` and serialized-string contract, including cache and
   rate-limit effects. Focused and full tests, Ruff, and Pylance checks pass.
   Breaking changes and reset procedures are documented. Preserve headers and
   response bodies. Do not reset the user's development installation or stored
   data during these tests.
5. **User-action checkpoint (completed).** The user confirmed replacing the
   development install and resetting runtime state. Do not repeat the reset
   without approval. The selected paths and retained schema metadata are
   recorded in the fresh-environment checkpoint above.
6. **Verify the fresh environment (completed).** The `.venv`, installed package
   metadata, imported module path, CLI version, selected application directory,
   runtime store presence, pinned schema, and genuine receipt timestamp were
   checked. Focused timestamp model and transport tests passed.
7. **Build the generator (#60; implemented).** Schema analysis, renderers,
   the unified CLI, safe publication, and builder retirement are implemented
   locally. The #61 mismatch regression is verified for a published factory.
   Expanded caller-owned integration, maintained documentation, and public live
   verification are complete. Final regression and release checks remain.
8. **Evaluate the diskcache-oxide 1.0 dependency floor.** The current minimum is
   `diskcache-oxide>=1.0.12` in `pyproject.toml`, updated by the user. Review the upstream
   [diskcache-oxide changelog](https://github.com/mikeckennedy/diskcache-oxide/blob/main/CHANGELOG.md)
   across the 1.0 release and compare every applicable breaking change with
   eve-link's direct `Cache` use in `http.py`, `rate_limit.py`, and
   `cli/cache.py`, plus the corresponding cache and rate-limit tests. Include
   constructor and method signatures, exception behavior, on-disk compatibility,
   and any protocol or fake-cache implementations. Do not install or sync
   dependencies without user approval.
   The upstream `1.0.12` changelog identifies two breaking changes:
   positional `FanoutCache` arguments and the added `CacheLike.durable_stats()`
   protocol method. The application and tests use neither API. The `0.6.10`
   release adds compressed values that `0.5.8` cannot read, but eve-link does not
   enable the new streaming or compression options. The `1.0.12` changelog says
   the on-disk format remains compatible with caches from `0.2.3` onward.
   The user updated the environment and lockfile to `1.0.12` and raised several
   other dependency floors. The lockfile passes `uv lock --check --offline`.
   With the updated environment, 146 focused HTTP cache, rate-limit, and cache
   CLI tests passed; the full suite passed 1,166 tests. These tests do not
   independently verify a rolling upgrade or opening a cache written by
   `0.5.8`; the format compatibility statement above comes from upstream.
9. **Verify the final development install and release checks.** If the
   development installation is editable, verify it sees the completed changes.
   Otherwise, pause for the user to replace or update it again before the final
   CLI and generated-package smoke tests; #60 also retires the old builder API.
   Ask before any installation or dependency sync. Run focused tests first,
   then the agreed full validation, and document results and any remaining
   blockers.

The existing #60 issue comment mentions possible generated execution functions;
the later approved design supersedes that exploration and leaves execution to
callers. Do not treat it as a new implementation requirement.

## Implementation Stages

### Stage 1: Assess the Existing Request Generator

Purpose: identify reusable behavior and gaps before designing its replacement.

Tasks:

- Review the generator, templates, existing tests, and exploratory output.
- Identify reusable request generation and schema-processing code.
- Record limitations in naming, formatting, parameter inference, and output
  handling.
- Document retirement of the existing Python API and migration of generated imports.
- Establish focused baseline tests for behavior selected for reuse.

Exit criteria:

- Reuse and migration choices are documented and approved.
- Selected baseline behavior is covered by tests.

### Stage 2: Add Schema Metadata for Response Models (completed locally)

Purpose: provide model candidates from the pinned schema.

Tasks:

- Create and test the safe dereferencer, preserving supported siblings and
  reference provenance and reporting unsupported or cyclic references.
- Use the raw schema where available; account for already-dereferenced input
  whose original information cannot be recovered.
- Add immutable response-schema metadata to an internal generator context.
- Extract supported success response metadata for each operation, including
  bodyless responses and operations with multiple success statuses.
- Detect unsupported reference chains and unsupported schemas.
- Build deterministic model names and field metadata.
- Record diagnostics for operations that cannot generate models.

Exit criteria:

- Every proposed model has traceable operation and schema provenance.
- Unsupported schemas have explicit diagnostics.
- Generated output is deterministic.

### Stage 3: Review and Refactor Timestamps (completed locally)

Purpose: complete #63 and establish a clear UTC timestamp contract for generated
result handling.

Tasks:

- Inventory maintained datetime use and identify practical `Instant` conversions.
- Implement the approved `EsiSuccess` ISO timestamp format and missing-value behavior.
- Review affected public models, serialization, persisted data, CLI output,
  archives, and tests. Document breaking changes and migrations.
- Implement and test the approved contract without changing externally maintained
  snippets.

Exit criteria:

- Timestamp values and serialized output follow the documented UTC contract.
- The manual fresh-install reset and affected workflows are documented.

### Stage 4: Generate Response Models (complete locally)

Purpose: add tag-grouped msgspec models.

Tasks:

- Add Jinja templates for `models/__init__.py` and tag modules.
- Generate scalar, enum, array, object, and nullable models.
- Preserve schema-defined and validated additional property values in the
  generated model; reject undefined extras except inside the documented
  freelance parameters exception.
- Skip schemas with `additionalProperties: true` and affected dependent
  artifacts, and include the skipped-schema report in the package docstring.
- Use `msgspec.field(name=...)` for Python-invalid or renamed fields.
- Add forward references only when required for supported non-cyclic schemas.
- Export primary and nested models from each tag module.
- Export tag modules from `models/__init__.py`.

Exit criteria:

- Generated models compile with the project Python version.
- Generated models decode representative fixture data.
- Tests cover nested, array, enum, nullable, and aliased fields.
- Public nested model names are deterministic, importable from their tag
  modules, and checked for collisions.
- Generated struct model fields cannot be reassigned, while map-only models and
  nested lists and dictionaries remain mutable.

Implementation checkpoint: the tag renderer and focused generated-code tests
are present in the worktree. The pinned-schema package import smoke test covers
all generated model modules. Stage 5 now validates exact `oneOf` matches,
converts the selected branch, and tests the approved freelance exception.

### Stage 5: Generate Validation Functions (implemented locally)

Purpose: connect operations to their success response models.

Completed tasks:

- Defined the shared validation types in `pfmsoft.eve_link.validation` and
  re-exported the result types from `pfmsoft.eve_link`.
- Added Jinja templates for `validation/__init__.py` and tag modules.
- Generated `validate_<operation_id>` functions.
- Generated a read-only operation-ID lookup using the broad `Validator` type.
- Used strict msgspec conversion with schema-aware checks, including unique
  original-schema `oneOf` branch selection. Generated object alternatives use
  synthetic msgspec tags to support typed unions. Validators inject the tags
  after schema matching; callers should validate raw response bodies through
  them. msgspec serialization may include the synthetic tag field.
- Checked schema-declared array uniqueness using JSON equality, including during
  `oneOf` branch selection.
- Accepted `EsiSuccess` and returned either `ValidatedSuccess` with the typed value
  and original success or `ValidationFailure`.
- Added clear validation error behavior.
- Returned the approved failure fields with safe messages; did not include raw
  response values or msgspec error text in the message.
- Documented success statuses and their shapes in generated function docstrings.
- Exposed validation modules by tag.
- Added focused generated-package tests for branch conversion, lookup errors,
  bodyless and unsupported statuses, and public result-type exports.
- Accepted the actual pinned freelance schema shape where `additionalProperties`
  omits an explicit `type` but declares the approved object alternatives.

Historical remaining work at the Stage 5 checkpoint, superseded by later
implementation and the travel checkpoint:

- Complete the unified CLI and safe package publication.
- Extend end-to-end generated-package tests to cover the remaining approved
  exceptions and caller-owned eve-link workflow.
- Run the full project suite and final quality checks after integration.

Exit criteria:

- Valid fixtures decode to the typed model.
- Invalid fixtures surface validation errors in the approved form.
- Defined additional property values are validated and retained; undefined
  extra properties fail, including in nested objects, except inside the
  documented freelance parameters exception.
- An invalid success with `http_status=None` returns `ValidationFailure` if it
  reaches the validator, even if its body otherwise matches. After #62, also
  verify rejection at the public model boundary without weakening that boundary.
- Failure diagnostics omit response values while retaining the original success.
- Each generated function uses the matching operation response type, including
  the agreed representation for bodyless successes.
- Direct validators retain specific model types; dynamic lookup uses the
  broader protocol and reports unknown operations.
- Skipped schemas and dependent omissions are reported, and no broken imports
  or lookup entries are emitted.

### Stage 6: Verify Caller-Owned Integration

Purpose: verify that generated factories and validators work with eve-link
without generating execution helpers.

Latest checkpoint: generated factories and validators pass mocked success,
request-failure, invalid-response, omitted `user_data`, and missing-context
workflows. The maintained guide includes executable examples. An isolated
strict documentation build passed and rendered the guide and navigation.
The focused access-code test file passes 22 tests; the full suite passes 1,172.

A versioned copy of the `2026-11-19` cached schema is in `tests/resources/`.
Its raw and derived documents and receipt timestamp are preserved. A new
offline test generates and imports the full package and validates a status
response. ESI's advertised compatibility-date list confirmed that
`2026-11-19` was the newest version on 2027-01-02. Review the EVE Developer
License when distributing the schema resource. The user confirmed that keeping
a copy in the repository is acceptable.

The first bounded live status proof stopped before sending because its guard
expected the wrong URL. An offline probe confirmed that the runtime constructs
`https://esi.evetech.net/latest/status` with the pinned compatibility-date
header. After correcting the guard, one public status request succeeded and its
response passed the generated validator. The proof permits only that endpoint,
date, and one actual HTTP attempt. One separate public request fetched the
compatibility-date list.

Tasks:

- Exercise a generated request factory and its matching validator through a
  mocked eve-link workflow.
- Check the pinned date, operation correlation, successful validation, request
  failure, and validation failure.
- Verify that optional factory `user_data` appears in available submitted
  request context for success and failure, and that omission remains omission.
- Preserve request context and warnings in the integration example, and use the
  existing job lifecycle.

Exit criteria:

- The integration verifies a typed success and shows distinct failure handling.
- A newer available schema does not change the generated request's pinned date.

### Stage 7: Add a Unified Generator and CLI Command

Purpose: provide one access-code generation entry point.

Historical Stage 7 checkpoint: schema-generation input now accepts raw OpenAPI
documents and both schema envelope forms without first dereferencing their contents.
Embedded and supplied receipt timestamps are validated, compared as instants,
and normalized to UTC. The in-memory generator accepts this input directly,
and a regression test confirms unsupported reference siblings are rejected.
The registered CLI supports file, stdin, and cached inputs, timestamp
reconciliation, and package naming. It stages and compiles the complete package,
publishes without replacing a concurrent destination, and uses a recoverable
backup for overwrite. No-replace publication is implemented on Windows and
Linux where the filesystem supports it; other platforms fail explicitly.
Focused tests cover publication races, restoration and cleanup failures, and
the CLI input modes. The full suite passed 1,170 tests. Ruff and targeted `ty`
checks passed. Pylance reports no errors in the new CLI and publication modules.
Including the existing schema analyzer in `ty` reports a pre-existing error at
its undeclared-required-fields sorting expression; Pylance also reports existing
strict-type diagnostics in that analyzer. The registered command generated the
cached `2026-11-19` package without a network request; all 120 generated
submodules imported. A published-package integration test also confirms that a
mismatched injected runtime schema fails before transport. No live requests were
made. The old builder API, templates, and unregistered command were removed with
user approval; the CLI reference includes basic migration and recovery guidance.
After retirement, the focused code-generation and schema CLI suite passed 110
tests, with Ruff and targeted `ty` checks passing. Complete usage documentation
and the remaining integration checks are still needed.

Historical local checkpoint: the in-memory coordinator emits request factories, models,
validators, and required release metadata. The cached `2026-11-19` schema
produced 121 files that compiled. The CLI, safe publication, migration, and
complete input handling remain; no live requests have been made for this work.

Historical resume checkpoint: run the existing focused tests before continuing. The full
suite passed with 1,124 tests, Ruff passed for the code-generation source and
tests, and `ty` passed for the new coordinator, factory renderer, and their tests.
The new source files have no Pylance diagnostics; existing model and validator
files still report strict unknown-type diagnostics. Do not treat compilation
alone as proof that the full generated package works. Implement and test the CLI
and publication path, then complete mocked and live end-to-end checks.

The user approved using `dev/proof-scripts/` for live checks when ready. Keep
actual network requests reasonable. If testing a paginated market endpoint,
choose a smaller region, not The Forge.

Tasks:

- Add a unified internal `GeneratedPackage` result for request factories,
  models, and validation.
- Apply the approved migration decision for `generate_request_builders()`.
- Add the unified CLI command.
- Support all existing input modes.
- Support package output only.
- Stage in a sibling directory and implement the approved replacement and
  recovery behavior.

Exit criteria:

- Tests cover the approved migration behavior and the registered unified command.
- Unified output compiles and imports.
- CLI output does not include private or caller-owned secrets.

### Stage 8: Document the Generated API

Purpose: make the release-pinned package usable.

Latest checkpoint: generated modules, functions, and response classes have
triple-double-quoted docstrings. Factory docstrings include available schema
descriptions and generated arguments. Factories share the package-level
`AcceptLanguage` type. A full-schema package generated under `dev/tmp` passes
the configured Ruff checks; the full project suite passes 1,186 tests.

Follow-up: removed redundant casts from generated validators while retaining
explicit result annotations. The focused validator and access-code tests pass
33 cases. The regenerated package in
`dev/tmp/issue60-docstring-check/generated-typed/` passes Ruff and Ty.
For Ty, use `--no-respect-ignore-files` and add the generated package's parent
with `--extra-search-path` so its relative imports resolve.

Parameter-map follow-up: factories now emit direct dictionaries for required
parameters and empty maps. Only optional values are filtered for `None`;
supplied zero and false values remain. The focused factory, access-code, and
CLI tests pass 54 cases. The full-schema output under
`dev/proof-scripts/proof-output/parameter-map-check/` passes Ruff and Ty.

Public script example: generated the latest cached schema (`2026-11-19`) into
`dev/proof-scripts/access-code-example/generated_esi/`, alongside
`example.py`. The script has a PEP 723 dependency header using this checkout.
It checks the existing schema cache before running and needs no authorized
characters. A live run validated all three responses: status, Tritanium market
history in Lonetrek, and a read-only universe name lookup. Ruff and Ty pass for
the script and generated package. The user moved the example directory out of
`proof-output/`: executable scripts belong in the proof-scripts directory or
named script subdirectories, while `proof-output/` is reserved for script output.

Tasks:

- Document package layout.
- Document compatibility-date behavior.
- Document request-builder usage.
- Document model decoding and validation.
- Explain shallow model immutability and mutable nested containers.
- Document unsupported schema behavior.
- Provide complete examples combining a factory, `EveLink.run()`, and the
  matching validator, including job and client ownership, request failures,
  validation failures, warnings, and result correlation for batches.
- Show both direct validator imports and dynamic lookup, including their
  different static typing guarantees.
- Explain the single-package batch limitation and demonstrate `user_data`
  correlation and missing request context.
- Document the timestamp contract and any public API migration.

Exit criteria:

- Maintained docs provide a complete command and integration example.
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
11. Safe local reference resolution, including supported sibling annotations,
    preserved source provenance, and explicit diagnostics for unsupported
    sibling constraints, invalid or external references, and cycles.
12. Unsupported schema diagnostics.
13. Name collision handling.
14. Strict valid and invalid decoding.
15. CLI file, stdin, cached latest, and cached date inputs.
16. No-overwrite, concurrent destination creation, explicit whole-directory
    overwrite, publication failure, backup recovery, and cleanup failures.
17. Generated package import and compilation.
18. Date pinning when a newer cached schema exists and the pinned date is missing.
19. Successful-response validation, bodyless responses, and failure handling.
20. Caller integration through an eve-link job with mocked external dependencies,
    including success, execution failure, validation failure, and correlation.
21. Timestamp UTC normalization, ISO serialization, missing values, cache-hit
    receipt times, HTTP date parsing, and fresh initialization after a manual reset.
22. Package metadata provenance and generation failure for each missing required
    value, including a schema with no receipt timestamp, plus an explicitly
    supplied receipt timestamp, offset normalization, and conflicting metadata.
23. Named `Literal` aliases and their use in factory signatures,
    including optional arguments and invalid runtime values.
24. Generated docstrings for single and multiple success statuses, including
    status descriptions, empty arrays, and bodyless responses where applicable.
25. Validator lookup for known and unknown operation IDs, success and failure,
    plus type-checking of precise direct imports and broad dynamic results.
26. Failure codes and messages do not expose response values or raw msgspec error
    text; the failure retains the original success and operation ID.
27. Factory `user_data` is preserved in available result request context on
    success and failure; omission and missing request context are handled.
28. An invalid success with `http_status=None` produces a validation failure if
    it reaches the validator, including when its body matches the model. After
    #62, test the tightened public construction and decoding boundaries for 2xx,
    missing, null, boolean, and non-2xx statuses too.
29. Test declared `200` and `201` JSON bodies, bodyless `204`, mixed success
    shapes, and undeclared statuses. Test generation diagnostics for unsupported
    declared success statuses and schema media types.
30. Skip explicit `additionalProperties: true`, including nested and shared
    referenced schemas. Verify the complete, deterministic docstring report,
    dependent omissions, unaffected output, and generated package imports.
31. Verify each approved validation failure code, including missing and
    non-success statuses, undeclared success statuses, and invalid bodies.
32. Validate typed map-only and mixed-property models, including nested values,
    synthetic-field and extra-key collisions, invalid values, exactly-one
    matching, and preservation of the original response body.
33. Verify the generated package records the generating eve-link version and
    works with that version without adding an exact-version restriction.
34. Verify shared validation imports and root result-type re-exports refer to
    the same types.
35. Test required and optional fields independently of nullability, including
    omitted values, explicit nulls, and `msgspec.UNSET`.
36. Test `oneOf` with zero, one, and multiple original-schema matches, including
    nested untagged objects and the omitted-additional-properties distinction.
37. Verify unsupported constructs, statuses, and media types fail generation
    without changing existing output, except for the approved
    `additionalProperties: true` skip policy.
38. Test response format annotations as type-only guarantees, including an
    out-of-range `int64` and invalid date string, without changing their values.
39. Show that callers check available request context and handle a changed date
    or operation and missing context without claiming validator-side enforcement.
40. Verify raw input is analyzed before any lossy dereferencing, including a
    cached envelope with both raw and dereferenced schemas. Test that an
    already-dereferenced-only input is accepted with its documented limitation.
41. Verify `uniqueItems` with scalar and nested values, JSON numeric and boolean
    equality, object member order, false or omitted declarations, invalid
    declarations, and `oneOf` branch selection. Verify list order is retained.
42. Test file and stdin input for raw schemas and both envelope forms. Where
    applicable, cover missing and null timestamps, explicit timestamps,
    equivalent offsets, conflicting instants, and malformed values. Verify the
    loader does not silently discard an explicit timestamp.
43. Verify X-Pages factories omit `page`. Verify an operation with a `page`
    query parameter and no recognized X-Pages contract fails generation with an
    operation-specific diagnostic and leaves existing output untouched.
44. Verify nullable caller-supplied path, query, and header parameters fail
    generation with an operation- and parameter-specific diagnostic and leave
    existing output untouched. Verify optional non-nullable parameters retain
    their omission behavior.
45. Verify the freelance parameters exception accepts object values without
    validating their contents, rejects non-map and non-object values, preserves
    the original response, and leaves other response fields and unrelated
    `oneOf` schemas under their normal validation rules. Verify changed
    component or variant structure fails generation instead of applying the
    exception blindly.

Tests must use mock or fixture schemas. They must not make network requests.

## Validation Commands

Run the smallest focused tests first:

```bash
uv run --no-sync pytest tests/pfmsoft/eve_link/request_builder
uv run --no-sync pytest tests/pfmsoft/eve_link/cli/schema/test_rewrite_request_builders_command.py
uv run --no-sync ruff check src/pfmsoft/eve_link/request_builder src/pfmsoft/eve_link/cli/schema/util
uv run --no-sync ruff format --check src/pfmsoft/eve_link/request_builder src/pfmsoft/eve_link/cli/schema/util
```

After model and validation stages are implemented, run:

```bash
uv run --no-sync pytest tests/pfmsoft/eve_link/request_builder
uv run --no-sync pytest tests/pfmsoft/eve_link/cli/schema
uv run --no-sync pytest
uv run --no-sync ruff check
uv run --no-sync ruff format --check
```

The generator is not expected to require dependencies beyond the existing
Jinja2 and msgspec dependencies. Replacing the development installation may
still require package installation or removal. Ask before installing or removing
packages, changing dependencies, or running a command that syncs them. If a
required tool or dependency is missing, stop and request approval.

## Risks

### OpenAPI Ambiguity

ESI schemas contain broad and evolving constructs. A generator must not guess
ambiguous response types.

Mitigation:

- Support only documented, test-backed constructs.
- Skip `additionalProperties: true` as specified and fail generation for other
  unsupported constructs.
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

- Reuse `resolve_reference_object()` as a resolution primitive where applicable
  and retain the immutable operation index. The safe dereferencer must handle
  supported reference siblings without passing an ambiguous reference object
  directly to that resolver.
- Reject external, cyclic, or unsupported schema scopes for the first release.

### Validation Drift

Strict msgspec decoding can reject payload fields that are present in real ESI
responses but absent from the pinned schema.

Mitigation:

- Test against captured fixtures.
- Apply the approved stricter extra-property policy and document its effect.
- Record schema drift as an issue rather than weakening strict decoding globally.

### Authentication Leakage

Generated code must not store credentials or access tokens in model defaults,
package constants, or source files.

Mitigation:

- Keep authentication values in `EsiAuthorization`.
- Never serialize credentials or tokens into generated source.
- Test sanitized generated output.

## Remaining Design Details

The decisions discussed so far are recorded above. Recommendations that remain
marked as proposals are not approved requirements.

## Definition of Done

Issue 60 is complete when:

- A generated package is pinned to one compatibility date.
- The new generator supersedes the old builder and applies the approved
  migration approach.
- Supported response schemas become tag-grouped msgspec models.
- Operation-named validation functions accept successful responses, return
  validated output, and reject payloads that violate their documented
  validation scope.
- Direct validators expose specific types; dynamic lookup provides the broader
  read-only success interface and reports unknown operations.
- Maintained integration examples show caller-owned execution, validation, and
  handling of distinct failures and result context.
- The datetime review and approved UTC timestamp refactor are complete and
  documented.
- The CLI can generate the package from cached or file-based schemas.
- Output is deterministic and overwrite-safe.
- Generated code and maintained code pass focused and full validation.
- Maintained documentation explains request factories, models, validation,
  caller-owned execution, and migration.
