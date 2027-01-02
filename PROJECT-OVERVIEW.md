# PROJECT-OVERVIEW.md

## Project Overview

Pfmsoft EVE Link is a beta Python package that provides both a CLI and a library API
for constructing and executing EVE Online ESI requests. It uses ESI OpenAPI schemas to
resolve operations, validate inputs, add compatibility-date and language headers,
handle authenticated and paged requests, and produce successful or failed response
objects.

The main user-facing entry point is `eve-link`. The library API exposes
`EveLink`, `EsiRequest`, `EsiResult`, `EsiSuccess`, `EsiFailure`, progress snapshots,
and protocol-based HTTP/cache/auth backends from `pfmsoft.eve_link`.

Python 3.15 or newer is authoritative in `pyproject.toml`; the package uses modern
typing, dataclasses, msgspec models, async context managers, and Google-style
docstrings.

## Repository URL

https://github.com/DonalChilde/pfmsoft-eve-link

## Architecture and Key Files

- `src/pfmsoft/eve_link/`
  - `__init__.py` exports the main library types, settings helpers, and the
    settings-driven `create_eve_link()` factory.
  - `settings.py` resolves one typed eve-link/eve-auth/eve-sd snapshot without
    creating files, initializes each application's configuration through its own
    API, and provides coordinated, backed-up eve-link configuration reset. Reset
    retains `.config.toml.lock` for process coordination and cannot exclude an
    external editor between its final check and replacement.
  - `factory.py` composes the standard transport, response cache, rate-limit
    state, schema provider, pagination, and eve-auth adapter. It owns and closes
    factory-created resources; direct backend injection remains caller-owned.
  - `api.py`, `protocols.py`, `progress.py`, and `errors.py` provide the public
    facade and job lifecycle, replaceable HTTP/cache/auth/rate-limit/pagination
    protocols, progress snapshots, and typed job errors.
  - `http.py` provides diskcache-oxide and httpx2 backend adapters with explicit
    storage errors, typed cached responses, redirect-disabled HTTP, and 60-second
    transport deadlines.
  - `user_agent.py` composes validated host identities with eve-link's product,
    version, and project URL for CLI and embedded transport User-Agent headers.
  - `request_runtime.py` converts validated schema operations into transport URLs,
    effective query values, and deterministic cache keys.
  - `schema_selection.py` resolves exact or `latest` compatibility dates and pins
    immutable operation indexes for repeated requests.
  - `schema_provider.py` initializes from cached schemas and refreshes advertised
    compatibility dates through the protocol HTTP transport.
  - `auth.py` adapts eve-auth settings-driven manager creation to the async
    authentication protocol without exposing tokens in public results.
  - `blocking.py` keeps cache, rate-limit, and authentication worker calls alive
    through cancellation until their cleanup completes; worker failures during
    cancellation are surfaced without exposing backend error text.
  - `snippets/` contains externally maintained code snippets. Do not edit files in
    this package without explicit permission.
  - `models.py` contains strict request, validation, cache-status, success, and
    failure result models.
  - `request_decoding.py` decodes individual request records and incrementally
    reads JSONL streams, rejecting duplicate keys and redacting caller-supplied
    authorization headers in invalid records. Facade jobs accept decoded records
    and retain per-record errors and sanitized submitted objects.
  - `json_input.py` incrementally frames JSON objects and arrays for request input.
  - `schema/operation_index.py` indexes immutable operations, parameter descriptors,
    and their compatibility date. Local path-item and parameter
    references are resolved during indexing; local schema references can be resolved
    on demand against the pinned document. Declared X-Pages responses and rate-limit
    metadata are identified without inferring absent metadata or enforcing limits.
    Documented minute/hour rate-limit windows can be interpreted on demand.
  - `schema/parameter_validation.py` validates a subset of OpenAPI 3.0 and OpenAPI
    3.1 base-dialect parameter schemas and explicitly rejects unsupported constraints
    and dialects.
  - `schema/request_parameters.py` checks submitted parameter maps against the pinned
    operation index, including runtime ownership of X-Pages page parameters.
    Request parameter and JSON body validation are integrated into request handling.
  - `schema/references.py` resolves local reference-object chains without
    recursively expanding schemas.
  - `codegen/` generates schema-pinned request factories, response models, and
    validators, and safely stages generated packages before publication.
  - Request parameter and JSON body validation cover the supported OpenAPI subset.
    Public and authenticated server errors are recursively redacted, including
    known access-token values in string fields.
  - `schema/models.py` dereferences and indexes ESI OpenAPI schemas for operation lookup,
    pagination, caching, authentication, and response metadata.
  - `schema/cache/schema_cache_disk.py` manages compatibility-date and schema JSON files
    in the local application data directory.
  - `cli/main_typer.py` initializes the composed settings and logging for standalone
    commands and registers request, schema, cache, config, auth-manager, and
    delegated eve-sd command surfaces. `eve-link --version` bypasses normal
    settings initialization.
  - `cli/config.py` registers `config init` for all owned application settings and
    `config reset` for eve-link by default, with explicit child-reset options.
- `src/pfmsoft/eve_link/cli/request/` contains request execution, validation, and
  sample generation.   `run` and `validate` use the default factory composition and accept one request,
  a JSON array, or JSONL records, returning correlated result envelopes. Stdin and unrecognized
  filenames require `--input-format`. Results stream to stdout or privately staged
  files; `run --archive` optionally publishes a separate private ZIP of those
  envelopes, including partial results after interruption. Output filenames
  without a `.json` or `.jsonl` extension require
  `--output-format`. Regular JSON files used with `run` are pre-counted for progress
  by parsing the complete document before the streaming execution pass.
- `src/pfmsoft/eve_link/cli/cache.py` provides runtime cache `status`, `clear`,
  `expire`, and `check` commands. `cache check --from` checks logical request-cache
  status without making ESI requests; without `--from`, it checks cache integrity.
- `src/pfmsoft/eve_link/cli/schema/__init__.py` registers schema `list`, `check`,
  `refresh`, `doc`, `changelog`, `export`, and `generate`. Other schema cache and
  utility modules are not registered as standalone commands.
- `docs/` contains maintained user and API documentation.
- `tests/pfmsoft/eve_link/` mirrors the source package and contains unit and CLI tests.
- `dev/` contains development documentation, proof scripts, test logs, local app data,
  temporary files, and scripts. Files under `dev/` are not authoritative application docs.
- `pyproject.toml` is the authoritative source for Python compatibility, dependencies,
  the `eve-link` script entry point, pytest settings, and Ruff configuration.

## Key Dependencies

- [pfmsoft-eve-auth-manager](https://github.com/DonalChilde/pfmsoft-eve-auth-manager)
  0.5.1 or newer provides SQLite-backed EVE character
  credentials, access-token refresh, and a settings-driven service factory; its
  reusable CLI is registered as `eve-link auth-manager`.
- [pfmsoft-eve-sd](https://github.com/DonalChilde/pfmsoft-eve-sd)
  0.6.1 or newer provides EVE static data client/storage APIs and
  settings-driven constructors; its settings and reusable CLI are composed under
  eve-link without implicitly opening SDE storage.
- Both dependencies are independently installable projects with their own Python
  APIs and standalone CLIs; using them does not require eve-link.
- `httpx2` supplies the HTTP client used by schema and request operations.
- Pydantic and pydantic-settings are not direct eve-link dependencies. Pydantic may
  remain transitively available through the Typer dependency.
- `typer` and `rich` implement the CLI and console output.
- `jinja2`, `pyyaml`, `whenever`, and `mdformat` support schema processing,
  serialization, time handling, and generated documentation.
- `pytest`, `pytest-cov`, `ruff`, `mkdocstrings-python`, and `zensical` provide the
  development, test, lint, and documentation toolchain.

Runtime data is rooted in the application directory: eve-link logs, schema cache,
HTTP response cache, rate-limit state, and dedicated `eve_auth_manager/` and
`eve_sd/` child directories. `get_settings()` resolves settings without creating
files; `initialize_settings()` initializes each application's configuration and
logging through its owner without creating auth or SDE databases. Standalone CLI
startup uses the same composed settings snapshot, while child commands remain
responsible for opening or initializing their selected storage.

## Project-Specific Commands

Use `uv` and the repository-root `.venv`. Package and dependency changes require
explicit approval before running `uv sync` or changing the dependency manifests.

```bash
uv sync
uv run eve-link --help
uv run pytest
uv run ruff check
uv run ruff format --check
uv run ruff format
uv run zensical build --clean
```

The installed application entry point is:

```bash
eve-link
```

Common CLI workflows include:

```bash
eve-link samples --to ./sample-requests/ --overwrite
eve-link run --from ./sample-requests/get-status.request.json
cat ./sample-requests/get-status.request.json | eve-link run --input-format json
eve-link validate --from ./sample-requests/get-status.request.json
eve-link cache status
eve-link cache check --from ./sample-requests/get-status.request.json
eve-link cache expire
eve-link schema refresh
eve-link schema list
eve-link schema export --all --to ./schema-exports/
eve-link auth-manager --help
```
