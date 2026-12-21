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
    explicit atomic initialization, and coordinated, backed-up reset. Reset
    retains `.config.toml.lock` for process coordination and cannot exclude an
    external editor between its final check and replacement.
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
  - `auth.py` adapts eve-auth 0.5.0 payload lookup to the async authentication
    protocol without exposing tokens in public results.
  - `blocking.py` keeps cache, rate-limit, and authentication worker calls alive
    through cancellation until their cleanup completes; worker failures during
    cancellation are surfaced without exposing backend error text.
  - `snippets/` contains externally maintained code snippets. Do not edit files in
    this package without explicit permission.
  - `models.py` contains strict request, validation, cache-status, success, and
    failure result models.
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
    operation index, including runtime ownership of X-Pages page parameters.
    Request parameter and JSON body validation are integrated into the rewrite
    request workflow.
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
  - `cli/main_typer.py` initializes nested configuration and logging for standalone
    commands and registers the request, schema, cache, config, and auth-manager
    command surfaces. `eve-link --version` and `eve-link version` bypass normal
    settings initialization.
  - `cli/config.py` registers `config init` for eve-link and nested eve-auth
    configuration, plus `config reset` for eve-link configuration only.
- `src/pfmsoft/eve_link/cli/request/` contains request execution, validation, and
  sample generation. `run` and `validate` accept one request, a JSON array, or
  JSONL records and return correlated result envelopes. Stdin and unrecognized
  filenames require `--input-format`. Results stream to stdout or privately staged
  files; output filenames without a `.json` or `.jsonl` extension require
  `--output-format`. Regular JSON files used with `run` are pre-counted for progress
  by parsing the complete document before the streaming execution pass.
- `src/pfmsoft/eve_link/cli/cache.py` provides runtime cache `status`, `clear`,
  `expire`, and `check` commands. `cache check --from` checks logical request-cache
  status without making ESI requests; without `--from`, it checks cache integrity.
- `src/pfmsoft/eve_link/cli/schema/__init__.py` registers schema `list`, `check`,
  `refresh`, `doc`, `changelog`, and `export`. Other schema cache and utility modules
  are not registered as standalone commands.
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

Runtime data is rooted in the application directory: logs, schema cache, HTTP
response cache, and rate-limit state. The nested eve-auth configuration selects its
authorization database. `get_settings()` only resolves settings; standalone CLI
startup initializes missing configuration and command backends create their own
runtime stores as needed.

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
eve-link schema export --date YYYY-MM-DD --to ./schema.json
eve-link schema doc --date YYYY-MM-DD --to ./schema-docs/esi-api.md
eve-link samples --to ./sample-requests/
eve-link auth-manager --help
```

Choose a `YYYY-MM-DD` value reported by `eve-link schema list` for the
date-specific schema commands.
