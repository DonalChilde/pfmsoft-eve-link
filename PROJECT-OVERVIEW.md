# PROJECT-OVERVIEW.md

## Project Overview

Pfmsoft EVE Link is a beta Python package that provides both a CLI and a library API
for constructing and executing EVE Online ESI requests. It uses ESI OpenAPI schemas to
resolve operations, validate inputs, add compatibility-date and language headers,
handle authenticated and paged requests, and produce successful or failed response
objects.

The main user-facing entry point is `eve-link`. The package can also be reused
programmatically through `EsiLink`, `SimpleRequests`, `EsiRequest`, `EsiRequestGroup`,
`EsiSchema`, and settings helpers exported from `pfmsoft.eve_link`.

Python 3.15 or newer is authoritative in `pyproject.toml`; the package uses modern
typing, dataclasses, async context managers, Pydantic models, and Google-style
docstrings.

## Repository URL

https://github.com/DonalChilde/pfmsoft-eve-link

## Architecture and Key Files

- `src/pfmsoft/eve_link/`
  - `__init__.py` exports the main library types and settings helpers.
  - `configuration.py` provides side-effect-free, typed settings resolution,
    explicit atomic initialization, and coordinated, backed-up reset for the
    in-progress rewrite. Reset retains `.config.toml.lock` for process
    coordination and cannot exclude an external editor between its final check and
    replacement. The current CLI and API still use `settings.py`.
  - `api.py`, `protocols.py`, `progress.py`, and `errors.py` provide the initial
    rewrite facade boundary, replaceable HTTP/cache/auth protocols, progress
    snapshots, and typed job errors. The legacy `EsiLink` API remains separate.
  - `http.py` provides diskcache-oxide and httpx2 backend adapters with explicit
    storage errors, typed cached responses, redirect-disabled HTTP, and 60-second
    transport deadlines.
  - `request_runtime.py` converts validated schema operations into transport URLs,
    effective query values, and deterministic cache keys.
  - `schema_selection.py` resolves exact or `latest` compatibility dates and pins
    immutable operation indexes for repeated requests.
  - `schema_provider.py` initializes from cached schemas and refreshes advertised
    compatibility dates through the protocol HTTP transport.
  - `auth.py` adapts eve-auth 0.5.0 payload lookup to the async authentication
    protocol without exposing tokens in public results.
  - `api.py` provides EveLinkJob cancellation, progress snapshots, one-active-stream
    enforcement, and explicit close behavior for queued results.
  - `cli/rewrite.py` provides an isolated rewrite JSON/JSONL run adapter. It remains
    available as `eve-link rewrite run` alongside the replaced legacy `eve-link run`
    command for migration testing.
  - `snippets/` contains externally maintained code snippets. Do not edit files in
    this package without explicit permission.
  - `models.py` contains in-progress rewrite request and result models.
  - `request_decoding.py` decodes individual rewrite request records and incrementally
    reads JSONL streams, rejecting duplicate keys and redacting caller-supplied
    authorization headers in invalid records.
  - `json_input.py` incrementally frames JSON objects and arrays for the rewrite.
  - `schema/operation_index.py` indexes immutable operations, parameter descriptors,
    and their compatibility date for the rewrite. Local path-item and parameter
    references are resolved during indexing; local schema references can be resolved
    on demand against the pinned document. Declared X-Pages responses are identified
    without classifying other operations as unpaginated.
  - `schema/parameter_validation.py` validates a subset of OpenAPI 3.0 and OpenAPI
    3.1 base-dialect parameter schemas and explicitly rejects unsupported constraints
    and dialects.
  - `schema/request_parameters.py` checks submitted parameter maps against the pinned
    operation index, including runtime ownership of X-Pages page parameters. Full
    request validation and integration with the existing CLI and API remain future work.
  - `schema/references.py` resolves local reference-object chains for the rewrite
    without recursively expanding schemas.
  - Complete rewrite request validation and server-error redaction are not yet
    implemented.
  - `esi_link.py` contains `EsiLink`, the async request executor, and `SimpleRequests`,
    a convenience wrapper for one-off or short-lived scripts.
  - `esi_request/models.py` defines request, runtime-request, response, and request-group
    dataclasses and their Pydantic serialization roots.
  - `esi_request/runtime_builder.py` converts a validated `EsiRequest` plus `EsiSchema`
    into a runtime URL, HTTP method, headers, query parameters, cache key, and rate-limit
    key.
  - `esi_request/validate.py` validates requests against operation-specific schema rules.
  - `schema/models.py` dereferences and indexes ESI OpenAPI schemas for operation lookup,
    pagination, caching, authentication, and response metadata.
  - `schema/cache/schema_cache_disk.py` manages compatibility-date and schema JSON files
    in the local application data directory.
  - `settings.py` builds application, logging, schema-cache, authentication, and HTTP
    request settings from environment variables and `.env` files.
  - `cli/main_typer.py` initializes settings and logging, then registers the request,
    schema, and authentication CLI groups.
  - `cli/config.py` contains a reusable rewrite configuration-reset command; it is
    registered in the standalone CLI. It includes `init` for eve-link plus nested
    eve-auth configuration and `reset` for eve-link configuration only. The root
    callback bypasses legacy initialization for these commands.
- `src/pfmsoft/eve_link/cli/request/` contains single/group execution, validation,
  sample generation, and request UUID commands. UUID and samples use stdlib-only
  rewrite implementations; schema utilities remain legacy migration targets.
  The `run`, `run-group`, and `validate` commands use rewrite result envelopes;
  remaining utilities are legacy and await migration.
- `src/pfmsoft/eve_link/cli/schema/` contains schema cache management, fetching,
  documentation generation, and request-builder utilities.
  Cache list/clear/update/doc commands use rewrite-owned stdlib/provider adapters.
  Schema fetch/doc/request-builder utilities no longer import eve-snippets.
- `examples/` contains runnable API and script examples.
- `scripts/` contains focused market data example utilities.
- `docs/` contains maintained user and API documentation.
- `tests/pfmsoft/eve_link/` mirrors the source package and contains unit and CLI tests.
- `dev/` contains development documentation, proof scripts, test logs, local app data,
  temporary files, and scripts. Files under `dev/` are not authoritative application docs.
- `pyproject.toml` is the authoritative source for Python compatibility, dependencies,
  the `eve-link` script entry point, pytest settings, and Ruff configuration.

## Key Dependencies

- `pfmsoft-api-request` is no longer a direct project dependency; rewrite-owned
  transport, cache, pagination, and auth protocols replace it.
- `pfmsoft-eve-auth-manager` 0.5.0 or newer provides SQLite-backed EVE character credentials and
  access-token refresh; it is registered as the `eve-link auth-manager` command group.
- `pfmsoft-eve-snippets` is no longer a direct project dependency; rewrite-owned
  HTTP, JSON, downtime, and file helpers replace its direct use.
- `httpx2` supplies the HTTP client used by schema and request operations.
- `pydantic` and `pydantic-settings` support serialized models and environment-backed
  settings.
- `typer` and `rich` implement the CLI and console output.
- `jinja2`, `pyyaml`, `whenever`, and `mdformat` support schema processing,
  serialization, time handling, and generated documentation.
- `pytest`, `pytest-cov`, `ruff`, `mkdocstrings-python`, and `zensical` provide the
  development, test, lint, and documentation toolchain.

Runtime state is primarily stored below the application directory: logs, schema cache,
authentication SQLite data, and HTTP response cache SQLite data are initialized by
`get_settings()`.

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
eve-link run --from ./status.request.json
cat ./status.request.json | eve-link run
eve-link run-group --from ./languages.request-group.json
eve-link schema cache update
eve-link schema cache list
eve-link schema util fetch
eve-link schema util generate-doc --to ./schema-docs/
eve-link samples --to ./sample-requests/
eve-link auth-manager --help
```
