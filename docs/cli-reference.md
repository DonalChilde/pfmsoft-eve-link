# CLI Reference

The `eve-link` command is the standalone interface for request execution, schema
management, configuration, and runtime cache administration. Run `eve-link --help`
or append `--help` to any command for the options available in the installed
version.

For request-file formats and end-to-end examples, see
[Making Requests Via the CLI](./making-requests-cli.md). For setup guides, see
[Installation](./installation.md) and [Authentication](./authentication.md).

## Global options

```text
eve-link [OPTIONS] COMMAND
```

| Option                         | Description                                                  |
| ------------------------------ | ------------------------------------------------------------ |
| `--application-directory PATH` | Use a specific application data and configuration directory. |
| `--version`                    | Print eve-link, eve-auth, and eve-sd versions and exit.      |
| `--help`                       | Show help.                                                   |

The application directory can also be selected with
`PFMSOFT_EVE_LINK_APPLICATION_DIRECTORY`. Commands other than `config` and
eager `--version` initialize the composed application settings on startup,
including eve-auth and eve-sd under the selected directory. Startup creates their
configuration and logging directories but does not initialize authorization or
SDE databases.
The eager root `--version` option prints all three package versions and exits
without initializing application settings.

## Request commands

### `run`

```text
eve-link run [OPTIONS]
```

Validate and execute one or more requests. Input and output default to stdin and
stdout (`-`).

| Option                        | Description                                                                                         |
| ----------------------------- | --------------------------------------------------------------------------------------------------- |
| `--from PATH`                 | Input file, or `-` for stdin.                                                                       |
| `--to PATH`                   | Result file, or `-` for stdout.                                                                     |
| `--input-format json\|jsonl`  | Explicit input format. Required for stdin and filenames without a recognized extension.             |
| `--output-format json\|jsonl` | Explicit result format. Otherwise inferred from the destination extension; stdout defaults to JSON. |
| `--schema FILE`               | Use this local OpenAPI schema. Mutually exclusive with `--date`.                                    |
| `--date YYYY-MM-DD`           | Restrict schema selection to this cached compatibility date.                                        |
| `--details`                   | Include timing and safe response-header metadata in successful results.                             |
| `--indent N`                  | Indent JSON output.                                                                                 |
| `--overwrite`                 | Allow replacing an existing output file.                                                            |
| `--quiet`                     | Suppress progress and informational messages. Errors and warnings remain visible.                   |

Eligible GET responses are cached. Requests also use shared rate-limit admission
and collect paginated responses. With no `--schema` or `--date`, the CLI uses its
schema cache, refreshing it if empty. A request may specify `compatibility_date`
in its JSON object.

### `validate`

```text
eve-link validate [OPTIONS]
```

Decode and validate requests without executing them against ESI. It accepts
`--from`, `--to`, `--input-format`, `--output-format`, `--schema`, `--date`,
`--indent`, `--overwrite`, and `--quiet` with the same meanings as `run`.
`--schema` and `--date` are mutually exclusive. Schema cache initialization may
still fetch schemas if the local cache is empty.

### `samples`

```text
eve-link samples --to DIRECTORY [--indent N] [--overwrite]
```

Write example single-request files and JSON/JSONL batch examples to the specified
directory. Existing files are left untouched unless `--overwrite` is supplied.
The examples include public, authenticated, paginated, body-bearing, and
intentionally invalid requests.

## Configuration commands

### `config init`

Create missing eve-link, eve-auth, and eve-sd configuration files under the
selected application directory through each application's own settings API.
Existing files are not replaced.

### `config reset`

Restore eve-link configuration defaults after saving a backup. The command asks
for confirmation unless `--force` is supplied; `--force` skips confirmation but
does not skip the backup. By default, this resets eve-link configuration only.
Pass `--eve-auth` and/or `--eve-sd` to also delegate a separately backed-up reset
to the selected child application's settings API.

```bash
eve-link config init
eve-link config reset
eve-link config reset --eve-auth --eve-sd
```

## Runtime cache commands

The cache group manages response and rate-limit stores, not cached ESI schemas.
Choose `responses`, `rate-limit`, or `all` with `--scope` where supported.

### `cache status`

Report whether selected runtime stores exist, their entry counts and size, and
storage metadata. `--scope` defaults to `all`; `--json` emits JSON. `--indent`
sets JSON indentation, and `--indent -1` requests compact JSON.

### `cache clear`

Clear selected runtime stores. The default scope is the rebuildable `responses`
cache. `--dry-run` reports what would be cleared without changing data.
`--force` skips confirmation. Clearing `rate-limit` state can forget active
coordination and allow excess ESI traffic, so use care.

### `cache expire`

Remove expired entries from the selected store without clearing live entries.
The default scope is `responses`.

### `cache check`

With no `--from`, check the integrity of the selected runtime cache (`responses`
by default, or `rate-limit` / `all`). `--fix` attempts to repair reported
integrity issues; stop every process using the selected cache before repair.
Repairs require confirmation unless `--force` is supplied.

With `--from REQUESTS`, check the logical response-cache state for one or more
requests instead. This mode validates and normalizes requests but does not send
HTTP requests or change cache contents. It accepts the request options `--to`,
`--input-format`, `--output-format`, `--schema`, `--date`, `--indent`,
`--overwrite`, and `--quiet` (which suppresses the request-check summary). In this
mode, `--fix`, `--force`, and non-default `--scope` cannot be used. `--quiet` has
no effect when checking cache integrity.

For cache status meanings and examples, see [Caching](./caching.md).

## Schema commands

Schema commands work with the local compatibility-date cache.

| Command                                                             | Description                                                                                                           |
| ------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| `schema list`                                                       | List compatibility dates currently in the local schema cache.                                                         |
| `schema check`                                                      | Check whether a usable schema cache exists and whether its compatibility-date check is current.                       |
| `schema refresh [--quiet]`                                          | Fetch the current compatible schemas and changelog into the cache.                                                    |
| `schema doc --date DATE [--to FILE] [--overwrite] [--quiet]`        | Generate Markdown documentation for one cached date. Output defaults to stdout; `--to` names a file, not a directory. |
| `schema changelog [--to FILE] [--indent N] [--overwrite] [--quiet]` | Emit the changelog associated with the cached schema publication as JSON.                                             |
| `schema export (--date DATE \| --all) [OPTIONS]`                    | Export cached schema documents.                                                                                       |

`schema export` options:

| Option                             | Description                                                                                                   |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| `--date YYYY-MM-DD`                | Export one cached compatibility date.                                                                         |
| `--all`                            | Export every cached compatibility date; requires `--to DIRECTORY`.                                            |
| `--format raw\|dereferenced\|both` | Select the original schema, processed schema, or both. The default is `raw`.                                  |
| `--to PATH`                        | Write one export to a file, or all-date exports into a directory. Without this option, output goes to stdout. |
| `--indent N`                       | Indent JSON output.                                                                                           |
| `--overwrite`                      | Allow replacing output files.                                                                                 |
| `--quiet`                          | Suppress saved-file status messages.                                                                          |

Exactly one of `--date` and `--all` is required. All-date exports use filenames
such as `schema_YYYY-MM-DD_raw.json` inside the destination directory. `schema
doc` and `schema changelog` also refuse to replace an existing output unless
`--overwrite` is specified. `--quiet` suppresses saved-file status messages.

## Authentication manager

`auth-manager` is provided by the eve-auth dependency and manages stored ESI
credentials and character authorizations:

```bash
eve-link auth-manager --help
eve-link auth-manager credentials --help
eve-link auth-manager characters --help
```

See [Authentication](./authentication.md) for the setup flow used by eve-link.

## Static data

The reusable eve-sd command application is mounted at `eve-link eve-sd`.
Eve-link initializes and passes the composed eve-sd settings snapshot; the
delegated commands remain responsible for opening or initializing the selected
SDE storage.

```bash
eve-link eve-sd --help
eve-link eve-sd remote --help
eve-link eve-sd db --help
```

For example, `eve-link eve-sd db init` explicitly creates the managed local
database. Merely starting eve-link or running another command does not create
that database. See the eve-sd documentation for download, storage, and database
operations.

## Output safety and exit status

Request commands stream JSON or JSONL results. File destinations are staged and
published atomically; existing files require `--overwrite`, and outputs cannot
replace their input file. A request-level failure is included in the output and
causes the command to return a nonzero exit status. Ctrl-C during `run` or
`validate` cancels accepted work, writes available results, and exits with status 130.

The `--plain` option is currently accepted by `run` and several `schema` commands,
but has no effect on their output.
