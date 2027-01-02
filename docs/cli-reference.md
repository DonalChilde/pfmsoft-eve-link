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
| `--version`                    | Print eve-link and dependency versions without initialization. |
| `--install-completion`         | Install completion for the current shell.                    |
| `--show-completion`            | Print completion script for the current shell.               |
| `--help`                       | Show help.                                                   |

The application directory is selected in this order: `--application-directory`,
`PFMSOFT_EVE_LINK_APPLICATION_DIRECTORY`, `.env.dev`, `.env`, then the
platform-specific default. Commands that initialize the application create
missing configuration and logging directories for eve-link, eve-auth, and
eve-sd, but do not initialize authorization or SDE databases. `config init`
performs that configuration-and-logging initialization explicitly. Root help
(`eve-link --help`) and eager `--version` bypass initialization; `--version`
prints the versions of eve-link and its two dependencies. Help for non-config
subcommands such as `run`, `validate`, `auth-manager`, and `eve-sd` initializes
settings before displaying help and can create those configuration and logging
directories. Pass `--application-directory PATH` to isolate these side effects.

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
| `--archive PATH`              | Save a ZIP archive of result envelopes to a separate file.                                           |
| `--input-format json\|jsonl`  | Explicit input format. Required for stdin and filenames without a recognized extension.             |
| `--output-format json\|jsonl` | Explicit result format. Otherwise inferred from the destination extension; stdout defaults to JSON. |
| `--schema FILE`               | Use this local OpenAPI schema. Mutually exclusive with `--date`.                                    |
| `--date YYYY-MM-DD\|latest`   | Restrict schema selection to this cached compatibility date or the latest cached date.               |
| `--details`                   | Include timing and safe response-header metadata in successful results.                             |
| `--indent N`                  | Indent JSON output.                                                                                 |
| `--overwrite`                 | Allow replacing existing output and archive files.                                                   |
| `--quiet`                     | Suppress progress and informational messages. Errors and warnings remain visible.                   |

Eligible GET responses are cached. Requests also use shared rate-limit admission
and collect paginated responses. With no `--schema` or `--date`, the CLI uses its
schema cache, refreshing it if empty. A request may specify `compatibility_date`
in its JSON object. `--date` restricts the schema selection available to the job;
it does not replace a request's explicit `compatibility_date`.

The archive can contain private data and is not encrypted. It may be marked
partial after cancellation or a job-level failure. See
[Archive results](./making-requests-cli.md#archive-results) for its contents,
file permissions, and failure behavior.

### `validate`

```text
eve-link validate [OPTIONS]
```

Decode and validate requests without executing them against ESI. Results are
correlated `valid` or `invalid` envelopes, not bare request bodies. It accepts
`--from`, `--to`, `--input-format`, `--output-format`, `--schema`, `--date`,
`--indent`, `--overwrite`, and `--quiet` with the same meanings as `run`.
`--schema` and `--date` are mutually exclusive. An empty schema cache may trigger
schema downloads; validation itself does not send ESI requests, refresh access
tokens, or read the response cache. The command exits with status 1 on failures
and 130 on cancellation.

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

Create missing eve-link, eve-auth, and eve-sd configuration files and logging
directories under the selected application directory through each application's
own settings API. Existing files are not replaced. This does not create or open
authorization or SDE databases.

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
requests instead. This mode accepts JSON, JSONL, or stdin (`--from -`), validates
and normalizes requests, and does not send ESI requests, refresh access tokens,
or change response-cache contents. An empty schema cache may still trigger
schema downloads. It accepts the request options `--to`,
`--input-format`, `--output-format`, `--schema`, `--date`, `--indent`,
`--overwrite`, and `--quiet` (which suppresses the request-check summary). In this
mode, `--fix`, `--force`, and non-default `--scope` cannot be used. `--quiet` has
no effect when checking cache integrity.

For cache status meanings and examples, see [Caching](./caching.md).

## Schema commands

Schema commands work with the local compatibility-date cache. `schema list`,
`schema check`, and `schema changelog` read cached metadata; `schema check` only
checks for recognized schema filenames and does not open or validate their
contents. It exits nonzero when none are found; otherwise it reports the entry
count and warns if the compatibility-date check has not been performed or is
more than a week old. `schema list` shows each schema's fetch time when known.
Older entries without a recorded fetch time have an empty field until refreshed.
Commands that need a selected schema, including
`schema doc` and `schema export`, may fetch schemas to bootstrap an empty cache.
Use `schema refresh` to update the compatible schema set explicitly. A refresh
waits one second between fetches to reduce ESI rate limiting. Expect it to take
at least one second per compatibility date.

| Command                                                             | Description                                                                                                           |
| ------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| `schema list`                                                       | List compatibility dates currently in the local schema cache.                                                         |
| `schema check`                                                      | Check for recognized cached schema filenames; warn when the compatibility-date check is missing or over a week old. |
| `schema refresh [--quiet]`                                          | Fetch the current compatible schemas and changelog into the cache.                                                    |
| `schema doc --date DATE [--to FILE] [--overwrite] [--quiet]`        | Generate Markdown documentation for one cached date. Output defaults to stdout; `--to` names a file, not a directory. |
| `schema changelog [--to FILE] [--indent N] [--overwrite] [--quiet]` | Emit the changelog associated with the cached schema publication as JSON.                                             |
| `schema export (--date DATE \| --all) [OPTIONS]`                    | Export cached schema documents.                                                                                       |
| `schema generate --to DIRECTORY [OPTIONS]`                          | Generate a schema-pinned Python package in a parent directory.                                                        |

`schema generate` creates request factories, response models, and validators.
It reads the latest cached schema by default, or the cached date selected with
`--date`. It does not fetch schemas. Use `--from PATH` or `--from -` to read
schema JSON from a file or stdin instead; these options cannot be combined
with `--date`.

File and stdin input may be a raw OpenAPI document, a `schema` envelope, or an
`EsiSchema` envelope. A receipt timestamp is required. If the input lacks one,
pass `--schema-received-at` with an offset ISO timestamp. If both are present,
they must identify the same instant.

The command creates `--to` and any missing parent directories. These directories
remain if publication fails.

The package name defaults to `esi_schema_YYYY_MM_DD`. Use `--package-name` to
choose another valid Python package name. Without `--overwrite`, the command
refuses an existing destination. With it, the command replaces the whole
package directory, including any files you added. Replacement uses a backup
and is not atomic. If restoration or backup cleanup fails, the error identifies
the recovery path; an interruption can also leave a backup.

Publication requires a no-replace directory rename. It is supported on Windows
and on Linux systems and filesystems that provide `renameat2` with
`RENAME_NOREPLACE`; unsupported systems fail instead of risking a replacement.
`--quiet` suppresses the status message, not errors.

The former `pfmsoft.eve_link.request_builder.generate_request_builders` Python
API has been removed. Use `schema generate` and update imports to use the new
package's `request_factory`, `models`, and `validation` subpackages. The old
parameter-exclusion option has no equivalent.

For package layout and a complete integration example, see
[Generated access code](./generated-access-code.md).

`schema export` options:

| Option                             | Description                                                                                                   |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| `--date YYYY-MM-DD`                | Export one cached compatibility date.                                                                         |
| `--all`                            | Export every cached compatibility date; requires `--to DIRECTORY`.                                            |
| `--format esi_schema\|raw\|dereferenced\|both` | Select the original schema, processed schema, or both. The default `esi_schema` is an alias for `raw`. |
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

Request commands emit correlated result envelopes as JSON or JSONL, not bare ESI
response bodies. Stdout defaults to JSON. File destinations are staged and
published atomically; existing files require `--overwrite`, and outputs cannot
replace their input file. A request-level failure is included in the output and
causes the command to exit with status 1. Ctrl-C during `run` or `validate`
cancels accepted work, writes available results, and exits with status 130.

The `--plain` option is currently accepted by `run` and several `schema` commands,
but has no effect on their output.
