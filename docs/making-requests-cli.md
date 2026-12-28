# Making Requests Via the CLI

The standalone `eve-link` command accepts one request or a stream of requests,
validates them against an ESI OpenAPI schema, and can execute them against ESI.
Use `eve-link --help` or `eve-link run --help` to see the options supported by your
installed version. The [CLI reference](./cli-reference.md) describes the other
commands.

## Create a request

The `samples` command exports ready-to-edit examples:

```bash
eve-link samples --to ./requests
eve-link validate --from ./requests/get-status.request.json
eve-link run --from ./requests/get-status.request.json
```

A request is a JSON object with an `operation_id` from the ESI schema and any
required parameters. For example:

```json
{
  "operation_id": "GetMarketsRegionIdHistory",
  "path_parameters": {
    "region_id": 10000002
  },
  "query_parameters": {
    "type_id": 34
  }
}
```

Other supported fields include `compatibility_date`, `authorization`,
`header_parameters`, and `request_body`. To generate documentation for a cached
schema, choose a date listed by `eve-link schema list` and use the `schema doc`
command, or browse the generated
[ESI API reference](./api/api_index.md). Do not set runtime-managed headers such as
`Authorization`, `User-Agent`, `X-Compatibility-Date`, or conditional-cache
headers in `header_parameters`.

To make an authenticated request, add an `authorization` object containing the
stored credential name and character ID:

```json
{
  "operation_id": "GetCharactersCharacterIdAttributes",
  "authorization": {
    "credential_name": "eve-link",
    "character_id": 10000001
  },
  "path_parameters": {
    "character_id": 10000001
  }
}
```

The character in the path must match the authorized character, and the stored
credential must include the scope required by the ESI operation. Replace the
example credential name and character ID with your own authorized values. See
[Authentication](./authentication.md) for credential setup.

## Validate and run

`validate` checks request decoding and schema parameters but does not execute ESI
requests. It emits correlated `valid` or `invalid` result envelopes. If the
schema cache is empty, schema discovery may download schemas; validation does not
refresh access tokens or read the response cache:

```bash
eve-link validate --from ./requests/get-status.request.json
```

`run` validates and executes requests, emitting correlated result envelopes rather
than bare response bodies. A schema is selected from the local cache; if the cache
is empty, the CLI refreshes it. Use `--date YYYY-MM-DD` or `--date latest` to
restrict the schema selection to a cached date, or `--schema FILE` to use a local
schema. These options cannot be combined. A request may carry its own
`compatibility_date`; `--date` does not rewrite that field, and an explicit
request date must be available in the selected schema set. See
[schema commands](./cli-reference.md#schema-commands) to refresh and inspect the
local cache. If using a specific date, select one reported by
`eve-link schema list`; if using `--schema`, provide the path to your local schema.

```bash
eve-link schema refresh
eve-link run --from ./requests/get-status.request.json
```

By default, successful results contain the ESI response data and cache metadata.
Add `--details` to include request timing and safe response headers where
available; sensitive headers such as authorization and cookies are omitted.
Paginated results include a page count instead of response headers:

```bash
eve-link run --from ./requests/get-status.request.json --details --indent 2
```

`run` uses persistent caching for eligible GET responses, including authenticated
responses partitioned by credential and character. It also applies rate limits and
collects paginated responses. See [Caching](./caching.md) and
[Rate limiting](./rate-limiting.md).

## Batch and streaming input

For JSON input, use one request object for a single result or an array for a batch.
JSONL input contains one request object per line. Requests may be supplied by file
or stdin:

```bash
eve-link samples --to ./requests
eve-link run --from ./requests/market-history.request.json
eve-link run \
  --from ./requests/market-history-three.request.json \
  --to ./results.json \
  --overwrite
eve-link run \
  --from ./requests/market-history-three.requests.jsonl \
  --to ./results.jsonl \
  --overwrite
cat ./requests/market-history.request.json | eve-link run --input-format json
cat ./requests/market-history-three.requests.jsonl | \
  eve-link run --input-format jsonl --output-format jsonl
```

Input format is inferred from a `.json` or `.jsonl` filename. Stdin and filenames
with other extensions require `--input-format json` or `--input-format jsonl`.
Output format is inferred from the destination extension; stdout defaults to JSON.
Use `--output-format` to select explicitly. JSON and JSONL input and results are
processed incrementally. JSONL files are counted line-by-line for progress. To
show a determinate total before `run` starts a regular JSON file, the current CLI
first parses that document to count its requests, then reads it again to execute
them; this pre-count can use memory proportional to the JSON file size. Stdin and
non-regular files are not pre-counted.

Each result is a correlated envelope containing `input_index`, a sanitized
`request`, and a `result`. Batch results are emitted as requests complete, not
necessarily in input order; use `input_index` to correlate them. A JSON array input
produces a JSON array, a single-object input produces one JSON object, and JSONL
output produces one result per line.

## Output, progress, and failures

Results go to stdout unless `--to FILE` is supplied. File output is staged and
published atomically; an existing file is not overwritten unless `--overwrite` is
given. Output is never allowed to replace the input file, including through a
symbolic or hard link. Parent directories are created as needed. `--indent N`
formats JSON output with the requested indentation.

## Archive results

Use `--archive FILE` with `run` to save a ZIP archive in addition to normal
output. The archive destination must differ from the input and normal output,
including through symbolic and hard links. It cannot be `-`. Parent directories
are created as needed. Existing archives require `--overwrite`, which also
allows replacing the normal output file.

```bash
eve-link run --from ./requests/get-status.request.json --archive ./results.zip
```

Each archive contains `manifest.json` and one result member. A single result
uses `results.json`; zero or multiple results use `results.jsonl`. The manifest
records the result member, result count, invalid and error counts, and whether
the archive is `complete` or `partial`. It is complete when the job finishes
normally, even if individual requests fail. Cancellation or a job-level
failure after results produces a partial archive. No archive is published if
either occurs before the first result.

The result envelopes and their completion order match normal output.
`--details` applies to both. The archive format does not depend on
`--output-format` or `--indent`.

The archive and normal output are published separately, with the archive first.
An archive failure is reported on stderr and causes exit status 1; the command
still attempts to publish normal file output. If normal file publication fails
after archive publication, the archive remains. If the normal output stream
fails while results are written, the archive is not published.

ZIP compression does not encrypt data. Archives may contain private responses,
request parameters, and error details. On POSIX, the archive and temporary
result files use mode `0600`. On other platforms, access depends on filesystem
security settings. These permissions do not protect extracted files. Apply any
additional protection you need and dispose of the data safely.

## Progress and failures

When stderr is a terminal, `run` displays progress, elapsed time, the
`network req/s` estimate, cache hits, and an estimated time remaining when the
input size is known. The rate counts finished ESI transport attempts during the
job, including failures, page retries, and page 1 verification fetches. Cache hits
and pre-send failures do not add attempts. Schema discovery and authentication
calls are excluded. ETA uses logical request completions, including cache hits,
not the number of page attempts.
`--quiet` suppresses progress and informational messages; errors and warnings
are still reported.

For X-Pages requests, a second bar shows completed pages out of the pages
discovered so far. Its total grows as page counts become known, including for
later requests, so its percentage can decrease. Completed collections remain
included. The bar also shows collections being verified, page retries, and
consistency restarts; retries and verification fetches do not add pages. A
restart or cache-conflict refetch replaces that collection's previous counts,
and cached responses do not add page counts.

Request-level failures are included in the output, and the command exits with
status 1 if any request failed. Ctrl-C cancels accepted work, writes available
completed and cancelled results, and exits with status 130.
