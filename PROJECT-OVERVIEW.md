# PROJECT-OVERVIEW.md

## Project Overview

Pfmsoft EVE Link is a beta Python package that provides both a CLI and a library API
for constructing and executing EVE Online ESI requests. It uses ESI OpenAPI schemas to
resolve operations, validate inputs, add compatibility-date and language headers,
handle authenticated and paged requests, and produce successful or failed response
objects.

The main user-facing entry point is `eve-link`. The rewrite public API exposes
`EveLink`, `EsiRequest`, `EsiResult`, `EsiSuccess`, `EsiFailure`, progress snapshots,
and protocol-based HTTP/cache/auth backends from `pfmsoft.eve_link`.

Python 3.15 or newer is authoritative in `pyproject.toml`; the package uses modern
typing, dataclasses, msgspec models, async context managers, and Google-style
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
    replacement.
  - `api.py`, `protocols.py`, `progress.py`, and `errors.py` provide the initial
    rewrite facade boundary, replaceable HTTP/cache/auth protocols, progress
    snapshots, and typed job errors.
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
  - `auth.py` adapts eve-auth 0.5.0 payload lookup to the async authentication
    protocol without exposing tokens in public results.
  - `blocking.py` keeps cache, rate-limit, and authentication worker calls alive
    through cancellation until their cleanup completes; worker failures during
    cancellation are surfaced without exposing backend error text.
  - `api.py` provides EveLinkJob cancellation, progress snapshots, one-active-stream
    enforcement, explicit close behavior for queued results, and read-only request
    cache inspection through `EveLink.cache.check(...)`.
  - `snippets/` contains externally maintained code snippets. Do not edit files in
    this package without explicit permission.
  - `models.py` contains in-progress rewrite request and result models.
  - `request_decoding.py` decodes individual rewrite request records and incrementally
    reads JSONL streams, rejecting duplicate keys and redacting caller-supplied
    authorization headers in invalid records. Facade jobs accept decoded records
    and retain per-record errors and sanitized submitted objects.
  - `json_input.py` incrementally frames JSON objects and arrays for the rewrite.
  - `schema/operation_index.py` indexes immutable operations, parameter descriptors,
    and their compatibility date for the rewrite. Local path-item and parameter
    references are resolved during indexing; local schema     references can be resolved
    on demand against the pinned document. Declared X-Pages responses and rate-limit
    metadata are identified without inferring absent metadata or enforcing limits.
    Documented minute/hour rate-limit windows can be interpreted on demand.
  - `schema/parameter_validation.py` validates a subset of OpenAPI 3.0 and OpenAPI
    3.1 base-dialect parameter schemas and explicitly rejects unsupported constraints
    and dialects.
  - `schema/request_parameters.py` checks submitted parameter maps against the pinned
    operation index, including runtime ownership of X-Pages page parameters. Full
    request validation and integration with the existing CLI and API remain future work.
  - `schema/references.py` resolves local reference-object chains for the rewrite
    without recursively expanding schemas.
  - Request parameter and JSON body validation cover the supported OpenAPI subset.
    Public and authenticated server errors are recursively redacted, including
    known access-token values in string fields.
  - `schema/models.py` dereferences and indexes ESI OpenAPI schemas for operation lookup,
    pagination, caching, authentication, and response metadata.
  - `schema/cache/schema_cache_disk.py` manages compatibility-date and schema JSON files
    in the local application data directory.
  - `settings.py` was removed; all settings resolution and initialization now live
    in `configuration.py` and eve-auth 0.5.0 APIs.
  - `cli/main_typer.py` initializes settings and logging, then registers the request,
    schema, and authentication CLI groups.
  - `cli/config.py` contains a reusable rewrite configuration-reset command; it is
    registered in the standalone CLI. It includes `init` for eve-link plus nested
    eve-auth configuration and `reset` for eve-link configuration only. The root
    callback bypasses legacy initialization for these commands.
- `src/pfmsoft/eve_link/cli/request/` contains single/group execution, validation,
  and sample generation. `run` and `validate` use rewrite result envelopes; the
  legacy `run-group` and `uuid` commands are not registered. Both commands use
  strict JSON/JSONL decoding and preserve batch output shape. Both commands stream
  explicitly selected or extension-identified JSON and JSONL input. Stdin and
  unrecognized input filenames require `--input-format`. Completed
  results stream to stdout or privately staged files. Output filenames without a
  `.json` or `.jsonl` extension require `--output-format`. `run` caches eligible
  public and authenticated GET responses on disk and opens rate-limit state only
  for network work. Authenticated cache and rate-limit keys are partitioned by
  stable credential and character identity; protected hits verify local authorization.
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
- Pydantic and pydantic-settings are not direct eve-link dependencies. Pydantic may
  remain transitively available through the Typer dependency.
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
eve-link validate --from ./status.request.json
eve-link cache status
eve-link cache check --from request.json
eve-link cache expire
eve-link schema refresh
eve-link schema list
eve-link schema export --date 2026-11-19 --to ./schema.json
eve-link schema doc --date 2026-11-19 --to ./schema-docs/esi-api.md
eve-link samples --to ./sample-requests/
eve-link auth-manager --help
```
