# Project Update

This rewrite is part of a coordinated rewrite pass over the pfmsoft family of apps.
It replaces eve-link's current implementation and public interfaces rather than
preserving the 0.x API.

For documented ESI behavior and dated investigation findings, see the
[ESI behavior reference](../docs/esi-reference.md). This plan remains the
authority for approved rewrite decisions.

## Outstanding Decisions and Follow-ups

This register collects decisions and dependency follow-ups that remain open.
Detailed requirements below remain authoritative; items explicitly described as
deferred do not block the initial X-Pages implementation.

### Decisions to resolve

No unresolved decisions are currently identified.

### External follow-ups

- **eve-auth lifecycle safety — [eve-auth#21](https://github.com/DonalChilde/pfmsoft-eve-auth-manager/issues/21):**
  eve-auth 0.5.0 now provides settings resolution and initialization/reset helpers.
  Eve-link must still coordinate nested initialization and its stronger atomic
  no-clobber and conflict-safe reset requirements.

### Deferred by initial scope

- **Cross-process token refresh:** Explore serialization across processes sharing
  an eve-auth database in the future; it is not an initial rewrite requirement.
  Concurrent CLI or API processes using the same auth database may issue overlapping
  remote refresh requests and are not guaranteed safe from refresh races. This
  deferral does not change the separately specified cross-process HTTP cache and
  rate-limit coordination.
- **Settings scope across pfmsoft:** Eve-link can begin its rewrite without other
  family apps moving away from `pydantic-settings`. Whether to adopt that change
  family-wide remains a separate future decision; this does not change the separate
  eve-auth lifecycle integration requirements.
- **Shared TOML helper and backup naming:** Use the existing snippet's naming
  convention for eve-link now. Later, consider an issue for improving the common
  `toml_config.py` snippet and whether eve-auth should adopt its naming convention;
  [eve-auth#22](https://github.com/DonalChilde/pfmsoft-eve-auth-manager/issues/22)
  tracks the separate eve-auth naming question. Neither follow-up blocks eve-link.
- **Pagination beyond X-Pages:** X-Pages is the only implemented strategy. Accept
  cursor and `from_id` requests after adding their execution contracts, but bypass
  caching for those schemes until opaque continuation, invalidation, and snapshot
  behavior are better understood. The approved execution contract is recorded under
  [Future pagination strategies](#future-pagination-strategies); implementation
  remains deferred.
- **Disk-backed request spooling:** Keep bounded in-memory lookahead for the initial
  rewrite. Reconsider a bounded disk-backed spool only if future measurements show
  that delayed requests behind blocked buckets warrant its added complexity.

The rewrite must preserve the useful behavior of eve-link while removing the
temporary boundaries and implementation choices introduced while the package was
being developed:

- no compatibility shims or public API compatibility requirements;
- `msgspec.Struct` and `msgspec` codecs for application models and JSON;
- `python-dotenv` for application-directory environment configuration and `msgspec`
  for typed TOML settings;
- retain settings-object propagation for both standalone and embedded use;
- an HTTP subsystem owned by eve-link, behind a protocol boundary;
- `diskcache-oxide` for local HTTP caching;
- page and rate-limit behavior derived from ESI schema metadata;
- public API code that owns all application behavior;
- a thin Typer CLI that only handles input, output, formatting, and process exit;
- `pfmsoft-eve-auth-manager` 0.5.0 or newer;
- provenance-tracked, externally maintained helpers in eve-link's own `snippets`
  package, with `pfmsoft-eve-snippets` removed as a runtime dependency;
- support for both standalone CLI use and embedding in another Python application.

Use UTC for application-managed absolute timestamps, including stored state, response
metadata, and logs. Preserve raw HTTP headers where they are exposed. Durations are
elapsed intervals rather than timestamps. Assume the system clock is accurate and
consistent across processes and restarts.

## Objectives

1. Reduce the public surface to coherent, typed, documented concepts.
2. Make request construction, validation, execution, pagination, caching, and
   authentication available through the public API.
3. Make HTTP behavior replaceable through protocols while providing a production
   implementation for ESI.
4. Support high-concurrency cache-miss workloads without exceeding ESI rate
   limits or hiding rate-limit failures.
5. Use one serialization stack for request, response, cache, and schema-facing
   models.
6. Preserve pipeable CLI behavior and allow both normal JSON output and structured
   debugging/progress output.
7. Keep standalone and embedded operation equivalent by keeping process-facing
   behavior out of the core API.

## Non-Goals

- Maintaining 0.x imports or JSON shapes.
- Supporting every historical eve-link CLI option.
- Predicting or enforcing undocumented Monolith or endpoint-specific rate limits.
- Preserving `pfmsoft-api-request` as a runtime dependency.
- Preserving `pfmsoft-eve-snippets` as a runtime dependency.
- Changing the active authentication product in place of the coordinated family
  rewrite.

## Current Capability Inventory

This inventory is the starting point for the rewrite; it does not imply that every
current interface will be retained.

### Public API

The current package exports [src/pfmsoft/eve_link/__init__.py](../../../src/pfmsoft/eve_link/__init__.py):

- `EveLink` for async facade execution;
- rewrite `EsiRequest`, `EsiResult`, `EsiSuccess`, `EsiFailure`, and `EsiError`;
- `EveLinkJob` and `ProgressSnapshot`;
- `SchemaCacheManager`.

Current API behavior includes:

- validating a request against an operation in a dereferenced ESI schema;
- building the URL, method, headers, query parameters, cache key, and rate-limit key;
- optional character access-token lookup and attachment;
- single and batched async requests;
- schema-based validation of path, query, header, authorization, and JSON body values;
- request and response grouping;
- access-token redaction before serialization;
- simplified successful response serialization;
- cached GET execution and in-memory or disk-backed batch request handling;
- ESI compatibility-date schema caching;
- latest-schema lookup and schema update refresh.

The primary implementation and data-flow entry points are
[src/pfmsoft/eve_link/api.py](../../../src/pfmsoft/eve_link/api.py),
[src/pfmsoft/eve_link/models.py](../../../src/pfmsoft/eve_link/models.py),
[src/pfmsoft/eve_link/request_runtime.py](../../../src/pfmsoft/eve_link/request_runtime.py),
and [src/pfmsoft/eve_link/schema/request_parameters.py](../../../src/pfmsoft/eve_link/schema/request_parameters.py).

### CLI

The installed `eve-link` command is registered in
[pyproject.toml](../../../pyproject.toml). The current command groups are:

- `eve-link version`;
- `eve-link auth-manager ...`, supplied by pfmsoft-eve-auth-manager;
- request commands:
  - `eve-link run`;
  - `eve-link validate`;
  - `eve-link samples`;
- schema commands:
  - `eve-link schema list`;
  - `eve-link schema check`;
  - `eve-link schema refresh`;
  - `eve-link schema export`;
  - `eve-link schema doc`;
  - `eve-link schema changelog`.

Current CLI behavior includes JSON and stdin/stdout handling, `--to` and `--from`
file options, plain JSON output, compatibility-date and schema-file CLI options,
indentation and overwrite controls, sample exports, validation-only execution,
schema cache reports, and Markdown schema output. UUID generation and separate
legacy `run-group` and nested `schema cache`/`schema util` commands are removed.

### Rewrite CLI requirements

- Provide an optional top-level `--application-directory` to select the application directory
  before settings and logging are initialized. An explicit CLI value overrides the
  environment-backed default and propagates through eve-link and eve-auth settings.
- For `run` and `validate`, use `--from` and `--to` for input and output. An omitted
  `--from` defaults to stdin and an omitted `--to` defaults to stdout; `-` explicitly
  selects the corresponding standard stream.
- Detect JSON or JSONL input from a recognized file extension; allow an explicit
  `--input-format` to override detection and handle stdin or ambiguous filenames.
  Require `--input-format` for stdin or unrecognized file extensions; report a clear
  invocation error when it is omitted.
- For `run` and `validate`, let `--output-format` select JSON or JSONL independently
  of input. Without it, infer the format from a `.json` or `.jsonl` file destination
  and default stdout to JSON. Require `--output-format` for an unrecognized file
  extension. An explicit format overrides the destination extension.
- Support an `--indent` option for JSON output. JSONL must remain one complete
  compact record per line; indentation does not apply to JSONL.
- Retain human-friendly documentation generated from a dereferenced ESI schema.
  The current Markdown report is a reference for the capability, not a required
  exact layout. Support writing the documentation to stdout or a file.
- Support exporting one compatibility-date schema or all cached schemas, in either
  raw or dereferenced form, or both.
- Display the cached schema changelog and update it whenever schemas are refreshed.
  Initialize the schema cache on first use. If the changelog is missing after
  initialization, report that it is unavailable and suggest `eve-link schema refresh`.
- Provide configuration initialization and factory-reset commands. Configuration
  setup must be available before a first request; reset must not affect caches or
  other application state.

The planned command surface is:

```text
eve-link [--application-directory PATH] run ...
eve-link [--application-directory PATH] validate ...
eve-link [--application-directory PATH] samples ...
eve-link [--application-directory PATH] config init
eve-link [--application-directory PATH] config reset ...
eve-link [--application-directory PATH] schema list
eve-link [--application-directory PATH] schema check
eve-link [--application-directory PATH] schema refresh
eve-link [--application-directory PATH] schema export ...
eve-link [--application-directory PATH] schema doc ...
eve-link [--application-directory PATH] schema changelog
eve-link [--application-directory PATH] auth-manager ...
eve-link --version
```

`--version` reports eve-link's name and version and the names and versions of its
nested pfmsoft family applications, including eve-auth. It does not display settings
or secrets.

`run` replaces separate single and group execution commands, and `schema doc`
combines schema documentation workflows. A separate UUID generator is not needed.
Retain sample request generation. Defer generated Python request builders and a
separate schema-cache clearing command from the initial CLI.

The `eve-link samples` command must generate a useful range of rewrite request
examples rather than a few isolated payloads:

- a public single request;
- an authenticated single request showing credential and character authorization;
- a paginated X-Pages request, such as market prices or market history;
- a batch collection containing three market-history requests in one region;
- a JSON request object suitable for `eve-link run`;
- a JSON array suitable for batch `eve-link run`;
- JSONL containing one request object per line for pipeable/streamed `eve-link run`
  and `eve-link validate`;
- examples for omitted, `null`, and `"latest"` compatibility-date selectors;
- examples for path, query, header, and request-body parameters where an operation
  demonstrates each kind.

Do not require UUIDs or legacy request-group envelope wrappers for generated
examples. The request collection shape is a JSON array or JSONL stream; correlation
is by input index rather than a UUID-keyed request map.

Schema export uses the cached schemas, initializing the schema cache on first use:

```text
eve-link schema export [--date YYYY-MM-DD | --all]
                       [--format raw|dereferenced|both]
                       [--to DIRECTORY|-] [--indent N] [--overwrite]
```

Default to the latest cached date, raw format, and the current directory. Write one
JSON file per selected date and format, using generated names such as
`schema-2026-01-01-raw.json`. `--to -` writes to stdout only when the date and format
choices resolve to exactly one schema; otherwise fail before producing output.
Require `--overwrite` to replace existing output files.

### Current request and response shapes

The current single-request JSON is an `EsiRequest`. `operation_id` is required;
`request_id` is generated when omitted. Other fields include `name`, `description`,
path/query/header parameters, `request_body`, `auth_character_id`, and
`credential_name`. For example:

```json
{
  "operation_id": "GetMarketsRegionIdHistory",
  "path_parameters": {"region_id": 10000002},
  "query_parameters": {"type_id": 34}
}
```

`run-group` accepts a JSON array of rewrite requests or a legacy-compatible
`requests` map. EveLink.run correlates and returns every submitted request by
`input_index`:

```json
{
  "name": "Market history",
  "requests": {
    "86ee7395-2de1-4f15-ae0e-6dca9b7e9c5d": {
      "request_id": "86ee7395-2de1-4f15-ae0e-6dca9b7e9c5d",
      "operation_id": "GetMarketsRegionIdHistory",
      "path_parameters": {"region_id": 10000002},
      "query_parameters": {"type_id": 34}
    }
  }
}
```

The rewrite library returns correlated `EsiResult` records containing the submitted
request copy and a success, failure, valid, or invalid result. `EveLinkJob` exposes
streamed results, progress snapshots, cancellation, and closure. See
[models.py](../../../src/pfmsoft/eve_link/models.py) and
[api.py](../../../src/pfmsoft/eve_link/api.py).

### Planned request and response shapes

Use one request execution interface for one or many requests. Support JSON and JSONL
independently for input and output: JSON can contain a single request object or an
array of request objects, while JSONL contains one request object per line. This
avoids requiring the current UUID-keyed group object and permits hand-edited JSON
input with streaming JSONL output.

Each request can select its schema with an optional `compatibility_date` field.
Omitting the field, setting it to `null`, or setting it to `"latest"` selects the
latest available schema in the cached valid set; it does not promise that a newer
date has not appeared since the last check. A date string in `YYYY-MM-DD` form
selects that exact schema. Requests in a batch can select different schemas.
Validate and execute each request against its selected schema, send the resolved
compatibility date to ESI, and use that date in the HTTP cache key. Keep the resolved
date and actual schema snapshot fixed throughout a logical request, including its
pages and retries. Shared rate-limit constraints may still change conservatively as
new schema metadata becomes available.

For each execution or validation batch, resolve and pin the latest cached valid
date and its schema snapshot when the job starts, after any required first-use
schema initialization. Every request in that batch that omits `compatibility_date`,
uses `null`, or says `"latest"` uses that same date and snapshot, even if a refresh
publishes another set while the batch runs. Explicit-date requests still resolve
their own snapshots; each remains pinned for its own lifetime. Pinning does not
guarantee ESI will continue accepting a date; report a server rejection rather than
silently switching schemas.

On 2026-12-10, live requests sent with compatibility date `2026-11-19` returned
`X-Compatibility-Date: 2020-01-01` for market history and `2026-08-04` for
military campaigns. Do not assume that response header echoes the requested date
or reject a response solely because they differ. Keep the requested, resolved
schema date pinned for validation, retries, and cache keys. These observations do
not establish why ESI returned those values or guarantee future behavior.

An invalid date or unavailable explicit schema is a request error; do not silently
substitute the latest schema. Preserve the submitted field unchanged in the copied
request in the result, including whether it was omitted, `null`, or `"latest"`.

The same inspection found `/universe/regions` and `/universe/regions/{region_id}`
in the `2025-09-30` schema but not in `2026-11-19`. A request for those operations
must therefore select an advertised schema that contains them; `latest` must not
silently fall back to an older schema. This is a snapshot, not a guarantee that a
particular compatibility date remains available.

Each request has an optional user-supplied string field named `user_data`. It is opaque
user data: it can be a name, a UUID string, or a string containing JSON. Eve-link does
not parse it or use it for validation,
authentication, scheduling, deduplication, or cache keys. It need not be unique, is
not generated by eve-link, and is preserved unchanged when the request is included in
the result. Users should not put secrets in it because results may be printed or saved.

An authorized request identifies its character with an optional `authorization`
object containing both `credential_name` and `character_id`. Use the unique
eve-auth credential name rather than a credential ID in the public request. Both
fields are required when the object is supplied; eve-link obtains the token through
eve-auth rather than accepting a token in the request:

```json
{
  "authorization": {
    "credential_name": "my-app",
    "character_id": 123456789
  }
}
```

Require authorization for operations that require authentication, and reject it
for public operations. Public cache entries therefore do not include an identity;
protected entries distinguish the eve-auth credential ID resolved from the submitted
name and the character ID. The submitted request still retains the credential name.

Use `path_parameters`, `query_parameters`, `header_parameters`, and `request_body`
for operation parameters and the JSON request body. Reject unknown fields in the
request envelope and `authorization` object rather than silently ignoring them.
Validate parameter maps and request bodies against the selected ESI operation
schema, including referenced header parameters; do not impose the envelope's
unknown-field rule on the contents of a request body. Preserve unknown submitted
fields in invalid results, subject to the existing secret-redaction and duplicate-key
rules. Header names are case-insensitive; reject duplicate names that differ only by
case rather than silently selecting one.

Accept and validate JSON booleans and arrays in query parameters when the operation
schema allows them, in addition to scalar strings and numbers. Serialize query
parameters according to the selected operation's OpenAPI encoding metadata and
defaults; generate cache keys from the same effective query representation without
losing repeated values or meaningful value order. The `2026-11-19` ESI schema
declares array query parameters for five operations and boolean query parameters for
seven, including character search and industry jobs. This is a schema snapshot,
not an exhaustive list of future parameter types.

For the initial rewrite, an omitted or `null` `request_body` means no body; reject
either when the selected operation requires a body. This does not change how null
values inside a supplied JSON object or array are validated.

`compatibility_date` is the sole request-level schema selector; reject a manually
supplied `X-Compatibility-Date` header. Eve-link also owns `Authorization` and
conditional cache headers, which must not be supplied by callers. `User-Agent` is
also runtime-owned; embedding applications supply optional host identification
through the public API rather than a request header. For a rejected caller-supplied
`Authorization` header, redact its value in the submitted request copied into the
result and in diagnostics. Match the header name case-insensitively and redact every
case variant, including in otherwise invalid records. Preserve the input index and
other submitted fields.

When `Accept-Language` or `X-Tenant` is omitted, use the selected operation
schema's declared default, if present, rather than a hard-coded value. Include
their effective values in cache keys. The sampled `2026-11-19` ESI schema declares
`en` and `tranquility` respectively; these are schema defaults, not fixed rewrite
constants.

On 2026-12-10, inspection of every one of the 15 advertised compatibility-date
schemas found 21 or 22 request bodies per schema. After resolving top-level schema
references, all were required JSON arrays or objects; none allowed a top-level JSON
`null`. This is a snapshot of the advertised schemas, not a guarantee about future
ESI operations. It does not describe null values nested inside an object or array.

Illustrative single-request JSON:

```json
{
  "user_data": "tritanium-history",
  "compatibility_date": "latest",
  "operation_id": "GetMarketsRegionIdHistory",
  "path_parameters": {"region_id": 10000002},
  "query_parameters": {"type_id": 34}
}
```

Illustrative JSON batch input:

```json
[
  {
    "user_data": "tritanium-history",
    "compatibility_date": "latest",
    "operation_id": "GetMarketsRegionIdHistory",
    "path_parameters": {"region_id": 10000002},
    "query_parameters": {"type_id": 34}
  },
  {
    "user_data": "{\"item\":\"pyerite\",\"source\":\"example\"}",
    "compatibility_date": "2020-01-01",
    "operation_id": "GetMarketsRegionIdHistory",
    "path_parameters": {"region_id": 10000002},
    "query_parameters": {"type_id": 35}
  }
]
```

The equivalent JSONL input has one complete request object on each line:

```jsonl
{"user_data":"tritanium-history","compatibility_date":"latest","operation_id":"GetMarketsRegionIdHistory","path_parameters":{"region_id":10000002},"query_parameters":{"type_id":34}}
{"user_data":"{\"item\":\"pyerite\",\"source\":\"example\"}","compatibility_date":"2020-01-01","operation_id":"GetMarketsRegionIdHistory","path_parameters":{"region_id":10000002},"query_parameters":{"type_id":35}}
```

Return one result record per request, containing a copy of the submitted request, a
zero-based input index to distinguish duplicates, and either success data or an
error. For example:

```json
{
  "input_index": 0,
  "request": {
    "user_data": "tritanium-history",
    "compatibility_date": "latest",
    "operation_id": "GetMarketsRegionIdHistory",
    "path_parameters": {"region_id": 10000002},
    "query_parameters": {"type_id": 34}
  },
  "result": {
    "status": "success",
    "data": [],
    "http_status": 200,
    "received_at": "2026-01-01T12:00:00Z",
    "expires_at": "2026-01-01T13:00:00Z",
    "cache_status": "hit"
  }
}
```

An illustrative failure uses the same correlation fields and a structured error:

```json
{
  "input_index": 1,
  "request": {
    "user_data": "missing-operation",
    "operation_id": "UnknownOperation"
  },
  "result": {
    "status": "error",
    "error": {"code": "validation_error", "message": "Unknown operation"}
  }
}
```

Errors contain a `code`, a `message`, and an optional HTTP status when one is
available. For an ESI HTTP error with a valid JSON body, include its parsed value as
an optional `server_error` field on the error. Preserve arbitrary JSON structure,
including JSON `null`, after redacting known access tokens and caller-supplied
authorization values, including occurrences in keys or strings, and values of
case-insensitive `Authorization` fields. If redacting keys creates a collision, omit
`server_error` and include an explicit warning without the sensitive keys rather
than silently dropping data. Apply the same redaction to error messages and
diagnostics. Omit `server_error` when there is no body or it is not valid JSON; do
not expose the raw non-JSON body. Other arbitrary secrets supplied in request bodies
or opaque fields remain the caller's responsibility.

When a state-changing request may have been sent and its outcome is uncertain, add
`outcome_unknown: true` to its structured error without replacing the existing error
code. This includes cancellation, timeout, or connection loss without a definitive
outcome; an HTTP error does not by itself prove that no side effects occurred.
Omit the flag for work known not to have been sent. Preserve any received HTTP
status, including when a later local failure follows a successful server response.
Do not automatically retry potentially non-idempotent operations.

For malformed JSONL, emit an error record with its input index and
`request: null`, then continue processing other records. For malformed JSON input as
a whole document, report an invocation error and exit nonzero. If output has already
been streamed before malformed input is detected, previously emitted records cannot
be retracted; do not report the invocation as successful.

Reject a request record containing duplicate JSON object keys at any nesting level,
rather than selecting one value. Report it as an invalid record with its input index
and `request: null`, without echoing raw input or secret values. Continue with other
records in a valid JSON array or JSONL input. This exception to copying the submitted
request avoids silently losing duplicate fields when representing it as an object.
Apply it to both execution and validation input; ordinary whole-document syntax
failures retain the invocation-level behavior above.

Treat a blank or whitespace-only JSONL line as an invalid record: assign it an
input index, emit an error with `request: null`, and continue. A normal terminating
newline does not create an additional blank record.

If whole-document JSON parsing or an input source fails after requests have been
accepted, stop reading input, cancel unfinished accepted work using the job
cancellation rules, preserve completed results, and report an invocation-level
input error. Operations already sent cannot be undone. This differs from a
malformed individual JSONL record, which produces a per-record error and does not
stop subsequent input.

Validation uses the same correlation envelope: `input_index`, the submitted
`request`, and `result`. A valid request has `result: {"status": "valid"}`; an
invalid request has `result: {"status": "invalid", "errors": [...]}`, with structured
error codes and messages. Malformed JSONL produces an invalid record with
`request: null`, and subsequent records continue. Use the same single-object, array,
and JSONL output rules as `run`; any invalid request causes a nonzero CLI exit.
A cancelled validation has `result.status: "error"` and an error with code
`"cancelled"`, using the execution error shape; it is not an invalid request.

Either execution or validation results may include a top-level `warnings` list in
the normal result envelope. Each warning has a `code` and `message`; omit the
field when there are no warnings. Warnings must not contain tokens or secret header
values. The CLI also reports warnings on stderr, including in quiet mode.

The index is zero-based in input order, regardless of completion order. Copy the
submitted request rather than the normalized request, preserving its supplied fields
and `user_data` without adding defaults, except for redacted caller-supplied
`Authorization` header values. Do not include runtime tokens. A paginated request
produces one combined result, not a result per page.
Successful responses include `http_status`, `received_at`, `expires_at`, and
`cache_status` by default. A successful bodyless 204 has `data: null`; preserve
ordinary JSON values, including JSON `null` and empty arrays, unchanged. The HTTP
status distinguishes a 204 with no body from a 200 containing JSON `null`.

Report the effective successful response status rather than 304 for a revalidated
cache entry. For a paginated response, the status and both timestamps come from the
first page; a cache hit retains that page's recorded values. Use `null` for
unavailable metadata, such as a missing `expires_at`.
`cache_status` describes the overall result:

- `hit`: served entirely from a fresh cache entry.
- `miss`: fetched without a usable cache entry.
- `revalidated`: cached data confirmed unchanged and cache metadata updated.
- `refreshed`: a complete result was downloaded to replace a stale cached entry and
  the cache was updated.
- `not-cacheable`: the request or response is ineligible for caching under the
  applicable rules.

Do not cache 204 responses. `not-cacheable` does not represent a storage failure.

A bodyless success result has this shape:

```json
{
  "status": "success",
  "data": null,
  "http_status": 204,
  "received_at": "2026-01-01T12:00:00Z",
  "expires_at": null,
  "cache_status": "not-cacheable"
}
```

For X-Pages, the status describes the combined entry, not individual page records.
On a cache write failure, the affected request fails explicitly rather than reporting
success. Preserve `write-fail` as an error diagnostic for that case; do not use it as
a successful result's cache status. Storage failures are not cache misses.
JSONL output emits one compact result record per line as requests finish; output can
be out of order. Progress goes to stderr, not the JSON/JSONL response stream.

The `run --details` option enables detailed output; expose the same selection to
embedded callers through `EveLink.run`. This controls response metadata, independently
of diagnostic logging. Detailed output retains the same envelope and adds a
`details` object with:

- `elapsed`: end-to-end time for the logical request, measured from submission to
  completion of its result. It includes cache lookup, authentication, rate-limit
  waits, and pagination; a cache hit has its own current elapsed time.
- `http_elapsed`: the duration of an individual HTTP request/response cycle, from
  `httpx2.Response.elapsed` after the response is read or closed. It is unavailable
  when no HTTP response exists, such as a cache hit, and is `null` for paginated
  responses.
- For a non-paginated response, all available response headers, excluding any
  authentication tokens or secrets.
- For a paginated response, `page_count` instead of per-page headers or timings.
  Preserve the count with the combined cache entry so it is available on a cache hit.

Pages may execute concurrently, so their durations must not be summed and presented
as the overall elapsed time. Do not present a historical cached HTTP duration as
current cache-hit latency. Report retry counts and rate-limit waits in logs rather
than per-page response details.

An illustrative paginated `details` object is:

```json
{"elapsed": "PT1.2S", "http_elapsed": null, "page_count": 400}
```

`httpx2.Response.elapsed` returns `datetime.timedelta`, which `msgspec` can serialize
to an ISO 8601 duration string in JSON; for example, `"PT0.25S"` represents 250
milliseconds. Timing fields appear only in detailed output, not default metadata.
Detailed output must not expose tokens or secrets.

JSON output uses one result object for a JSON object input and an array of result
objects for batch input; JSONL input with JSON output produces an array.
JSONL output is always a sequence of result records, even for one request. A streamed
JSON array is incomplete if interrupted before its closing bracket. Use bounded
in-flight work and output backpressure for large batches rather than buffering all
responses. Continue processing requests that can finish even if others fail, and
return a nonzero CLI exit code if any request fails.

For `run` and `validate`, stream file output to a temporary sibling and atomically
publish it once the output has been finalized. Refuse an existing destination
without `--overwrite`, and check the destination before starting request execution.
Also enforce no-clobber atomically at publication, since another process may create
the destination after the initial check. With `--overwrite`, preserve the old file
until the replacement is ready. Report creation, write, and publication failures
explicitly. A successfully finalized file is published even when individual results
failed or graceful Ctrl-C produced cancellation records; retain the corresponding
nonzero exit status. If an invocation-level failure occurs after accepting work,
publish the completed and cancelled results if the output can be finalized.
Stdout remains a direct stream. Forced termination or an output failure can leave a
temporary file without publishing a destination.

On Unix, create temporary output files with owner-only permissions, no broader than
`0600`, and retain that restriction after publication, including with `--overwrite`.
Replacing an existing file therefore does not preserve broader destination
permissions. Report permission-setting failures rather than publishing a less
restricted file. On non-Unix systems, document that access follows platform and
directory controls; callers remain responsible for stdout redirection.

For file input and output, refuse a destination that is the input file even with
`--overwrite`, including existing paths referring to the same file through symbolic
or hard links. Check before starting execution and again before publication. Report
inspection failures explicitly; a non-cooperating process can still change paths
between a check and publication. Shell redirection of standard streams is outside
this path-based protection.

If output serialization or writing fails, including a broken stdout pipe, stop
reading input, cancel unfinished accepted work, and wait for cleanup without
requiring further result consumption. Report the output failure on stderr when
possible and exit nonzero. Requests already sent may have taken effect, and their
results cannot necessarily be delivered. Do not publish an incomplete temporary file
or replace an existing destination; a publication failure after finalization is
also reported explicitly.

### Resolved Baseline Gaps and Follow-ups

The rewrite has replaced the Pydantic, `pfmsoft-api-request`, and
`pfmsoft-eve-snippets` boundaries with typed eve-link models and protocol adapters.
It now owns request validation, pagination, response caching, schema handling,
scheduling, rate-limit admission, progress, and cancellation behind the public
facade. CLI modules retain terminal/file/output translation but delegate application
behavior through that facade. Cache keys and entries are deterministic and typed,
and authorization values are excluded or redacted from public results.

The remaining follow-ups are deliberately limited:

- Windows event-loop pipe cancellation remains unverified in this Linux environment;
- `from_id` wallet operations are not inferred as a pagination strategy unless their
  schema positively identifies one;
- unsupported OpenAPI dialect features remain fail-closed rather than partially
  accepted;
- synthetic benchmark timings are development baselines, not portable guarantees.

## Proposed Architecture

### 1. Public API as the application boundary

Add a small set of public services or facades that own:

- settings resolution;
- schema discovery and cache access;
- request construction and validation;
- authentication lookup;
- pagination expansion;
- cache lookup;
- HTTP execution;
- rate-limit enforcement;
- progress and completion reporting;
- response grouping and serialization.

The CLI and embedding applications must call the same public API. The CLI may translate
console options and stdin/stdout, but must not validate, paginate, schedule, retry,
transform, or execute requests itself.

Expose enough policy and result types for another application to:

- execute requests asynchronously;
- receive structured success and failure data;
- cancel or stop a batch;
- observe progress snapshots;
- replace HTTP/cache/authentication implementations;
- persist or serialize requests and responses.

#### Settings propagation: retained requirement

Keep the current settings-object style: resolve settings at the application boundary,
pass a typed settings object through public API construction, and use its values to
configure the services used by both the CLI and embedding applications. An embedding
application must be able to supply its own settings object without depending on Typer.
Replace eve-link's direct use of `pydantic-settings`: use `python-dotenv` for env-file
loading and `msgspec` to decode and validate the TOML configuration in the application
directory. Only the application directory is configured through environment variables;
other persistent user-configurable settings come from the TOML file. The CLI
`--application-directory` is an explicit application-directory override.

Expose scheduler concurrency and request starts per minute in TOML, defaulting to
10 and 600 respectively, as well as logging verbosity. HTTP cache retention remains
30 days; HTTP timeouts and retry limits are not user-configurable TOML settings.
The standalone CLI owns its logging setup; embedded library use must not reconfigure
the host application's logging.

The commented default configuration documents these values:

```toml
[scheduler]
max_in_flight = 10
starts_per_minute = 600

[logging]
level = "INFO"
```

Both scheduler limits must be positive integers. The logging level controls
standalone file logging; it must not suppress CLI warnings or errors. Accept
`DEBUG`, `INFO`, `WARNING`, `ERROR`, and `CRITICAL` case-insensitively. Omitted
fields use their typed defaults; reject unknown fields, wrong types, and invalid
values with clear errors.

Resolve the application directory in this order, highest precedence first: an
explicit CLI option or API argument, the process environment, `.env.dev`, `.env`,
and the platform default. The env-file paths are relative to the current working
directory, without searching parent directories. Read env files without modifying
`os.environ`; only `PFMSOFT_EVE_LINK_APPLICATION_DIRECTORY` configures eve-link
from the environment. Disable python-dotenv variable interpolation: after normal
env-file parsing, a value such as `${HOME}/eve-link` remains literal and does not
read `HOME` or other variables to construct the directory. The parent supplies the
nested app's directory explicitly.
Treat an explicitly empty or whitespace-only directory value as a configuration
error, not as the current directory or as an absent value eligible for fallback.
An unset source remains eligible for fallback. Validate raw values before converting
them to paths; a `Path` already normalized to `.` cannot reveal whether its caller
originally constructed it from an empty string.

Resolve a relative application directory against the current working directory when
settings are resolved, without requiring the target to exist or creating it. For
explicitly supplied settings, resolve any relative application directory when the
facade is constructed. Keep the resulting absolute path in the facade's settings
snapshot so a later working-directory change does not redirect its storage.

The configuration file is `<application_directory>/config.toml`. When configuration
is initialized and the file is absent, create a default file with explanatory
comments. Maintain the commented default as a project-owned template, with values
consistent with the validated settings defaults; do not overwrite an existing
configuration. Invalid or unreadable configuration and file-creation failures must
be reported explicitly. Initialize configuration automatically for the standalone
CLI and library callers using default configuration, but not when an embedding
application supplies settings explicitly. Initialization is separate from the
side-effect-free `get_settings()` operation below. A maintained TOML template also
avoids requiring a TOML encoder just to create the commented default file.

For missing configuration, write the complete template to a temporary sibling and
publish it atomically without replacing an existing file. If another process creates
the configuration first, leave it untouched and use and validate that file instead.
Report staging, publication, read, and validation failures explicitly. This keeps
concurrent initializers from observing a partially written default configuration.

Provide `eve-link config init` so users can create and locate the configuration files
after installation but before their first request. It reports the file paths and
does not download schemas or open databases. Each nested app owns its own
configuration and template: for example, eve-link supplies eve-auth's directory
under its own application directory, and eve-auth initializes and reads its own
`config.toml`. eve-auth 0.5.0 exposes side-effect-free `get_settings()` and explicit
`initialize_config()`/`initialize_app()` APIs. Eve-link must invoke eve-auth's own
initializer rather than writing eve-auth's configuration itself.

eve-auth 0.5.0 provides a useful lifecycle base, but eve-link's stronger guarantees
remain an integration responsibility: initialization must publish the complete
template atomically, and reset must coordinate concurrent processes and detect edits
made after backup. Track shared lifecycle safety improvements in
[eve-auth#21](https://github.com/DonalChilde/pfmsoft-eve-auth-manager/issues/21).
Eve-auth's backup naming is a separate follow-up tracked in
[eve-auth#22](https://github.com/DonalChilde/pfmsoft-eve-auth-manager/issues/22).

Provide a configuration-only factory reset in each app that restores only that app's
configuration from its default template. Require confirmation and save a backup
before replacing the file; report backup or reset failures explicitly and do not
replace the original if its backup fails. Use the `toml_config.py` snippet's naming
convention, for example `config.2026-12-10T14-30-00.000000+00-00.toml.bak`:
a UTC ISO timestamp with colons replaced by hyphens, between the original stem
and suffix. Never overwrite an existing backup, including on timestamp collisions.
A `--force` option skips confirmation for
noninteractive use but never skips the backup. Reset must leave caches, databases,
credentials, schemas, logs, nested app configuration, and other application state
untouched. It must remain usable when the configuration to be reset is malformed,
without first requiring that configuration to validate or initializing unrelated
services. Eve-auth's own reset belongs in its separate refactor.

Coordinate simultaneous eve-link resets of the same configuration across processes.
After making the backup, check that the source file still matches the backed-up
version before atomically replacing it with the complete default. If a change or
removal is detected, abort and report the conflict, retaining the backup; `--force`
does not bypass this check. Document that a non-cooperating external editor can
still change the file between the final check and replacement.

The CLI must continue to provide the auth-manager settings expected by the selected
auth-manager version. Replace the removed api-request dependency's nested settings
with eve-link-owned configuration as needed.

Adopt this initialization pattern for the pfmsoft family:

- Each app's `get_settings()` resolves and validates typed settings without creating
  files or directories. If its TOML file is absent, use the typed settings defaults
  in memory. Embedded applications can inspect and pass settings without initializing
  storage.
- Each app's service or context manager creates and opens the storage it owns when
  started; the standalone CLI separately creates its log directory when initializing
  logging. Storage initialization errors are reported explicitly.
- Eve-link passes nested eve-auth 0.5.0 settings through, while eve-auth owns initializing
  its storage. The current eve-auth `dev` branch separates settings resolution from
  directory creation, but still uses `pydantic-settings` for environment and dotenv
  resolution and declares no TOML-configurable settings. Other family apps do not
  need to move away from `pydantic-settings` before eve-link work begins. Any
  family-wide migration is a separate future decision; do not conflate it with the
  lifecycle API or its remaining integration requirements.
- Schema downloads happen on first schema-dependent use, not during settings
  resolution or installation.

`EveLink` accepts an `EveLinkSettings` object and uses one shared construction path
to assemble its owned services for CLI and embedded callers. Pass nested eve-auth
settings to the auth adapter, and pass each service the settings it needs. Preserve
protocol-based backend replacement; avoid duplicate settings-to-service mappings.

Capture an effective settings snapshot when constructing `EveLink`. Editing or
resetting configuration, changing environment variables, or mutating an explicitly
supplied settings object does not reconfigure that facade or its jobs. Construct a
new facade with newly resolved settings to apply such changes. This does not freeze
the schema snapshots selected by future jobs or the authentication state, which
continue to follow their separate lifecycle rules.

The CLI settings lookup must check both its context and the settings value instead of
using an unchecked cast. Report missing or invalid settings as a clear CLI
configuration error on stderr with a nonzero exit, without disturbing eve-auth's
separate context entry.

Do not log entire settings objects at startup. Log only explicitly selected
non-secret settings, and never rely on the current settings shape to prevent
credentials from leaking. Version output must not include settings.

#### Externally maintained snippets

Keep reusable externally maintained code in the application-owned
`eve_link/snippets/` package rather than importing a template project or adding
another runtime package dependency. Preserve each snippet's source URL, version,
and release date in its module metadata, and keep focused tests in
`tests/pfmsoft/eve_link/snippets/`. The current scaffold already includes
`toml_config.py` and `user_agent.py`; compare them with the template project's
[TOML configuration snippet](https://github.com/DonalChilde/pfmsoft-namespace-project-template/blob/dev/src/pfmsoft/example_project/snippets/toml_config.py)
and [User-Agent snippet](https://github.com/DonalChilde/pfmsoft-namespace-project-template/blob/dev/src/pfmsoft/example_project/snippets/user_agent.py)
and their [configuration tests](https://github.com/DonalChilde/pfmsoft-namespace-project-template/blob/dev/tests/pfmsoft/example_project/snippets/test_toml_config.py)
and [identity tests](https://github.com/DonalChilde/pfmsoft-namespace-project-template/blob/dev/tests/pfmsoft/example_project/snippets/test_user_agent.py)
when adopting or refreshing the code.

Use the TOML helper's separation of TOML loading from an application-supplied
validator, UTC filesystem-safe timestamps, exclusive backup creation, cleanup
after partial backup failure, and same-directory atomic replacement as reusable
patterns. Adapt rather than copy its lifecycle operations unchanged: its initial
creation writes directly to the destination and can expose partial content, and its
reset does not detect a concurrent edit after backup. Retain the stronger atomic
no-clobber initialization, backup-version check, and reset coordination
requirements above while using the snippet's backup naming convention.

Use the User-Agent helper's typed identity chain ordered from host application to
requesting library. Preserve the host as the primary identity when supplied, append
eve-link's own identity, and use eve-link as primary when no host details are
provided. Retain its HTTP-token and printable-ASCII validation and escaping of
contact delimiters. Extend the snippet's focused tests for eve-link's chain
composition and invalid host values.

### 2. Protocol-based HTTP boundary

Replace the `pfmsoft-api-request` integration with one protocol-oriented subsystem.
At minimum separate protocols for:

- the HTTP transport;
- cache storage;
- rate-limit state or limiter policy;
- authentication/token lookup;
- progress reporting.

Protocols should accept and return eve-link-owned types only, not backend packages'
request or response classes. Backends may adapt third-party HTTP libraries and cache
implementations internally.

Do not expose transport-specific exceptions through the public API. Normalize failures
into a typed eve-link error or response model so CLI and library consumers receive
consistent behavior.

The default HTTP implementation should be asynchronous, support concurrent in-flight
work, bound burst size, and use an explicit close/shutdown lifecycle.

Offload blocking storage and authentication adapter calls from the event loop to
worker threads, with bounded work submission and concurrency. Keep each synchronous
cache transaction entirely on one worker thread; never await inside it. A started
blocking call cannot be forcibly cancelled: coordinate its outcome with job
cancellation and cache publication, and wait for it during cleanup before closing
resources. Report its failures explicitly. A disk operation can take longer than
the cache lock timeout, so shutdown is not guaranteed to finish within that timeout.

Disable automatic redirects for ESI operations and schema or metadata fetches.
Report redirect responses, including 301, 302, 303, 307, and 308, as explicit
failures without following `Location` or retrying the redirect. Account for the
received response under any applicable rate-limit policy. This avoids untracked
additional requests and forwarding credentials to a redirect target. A 304 used for
cache revalidation is not a redirect and follows the separate revalidation policy.

Apply a fixed 60-second total deadline to each eve-link HTTP attempt, including
connection and response-body download. This applies separately to pages,
revalidations, retries, and schema or metadata fetches; it excludes scheduler queues,
rate-limit waits, and retry delays. Start the deadline immediately before the final
reservation write, after those waits, and persist the corresponding UTC deadline in
the reservation before sending. If no reservation is needed, start it before final
send preparation. Enforce elapsed time with a monotonic clock; network I/O has the
time remaining after the write and any final checks. If the deadline expires before
sending, do not send, release a definitely unsent reservation, and report an attempt
timeout under the existing retry rules. This preserves a restart-safe bound even when
the reservation write is slow. A timeout after a request may have been sent has an
uncertain outcome; retain the reservation and follow the existing retry policy.
If final admission finds insufficient capacity, abandon that deadline before
waiting and start a new one for the next admission attempt; this is not a network
request or retry. Eve-auth owns the timeout policy for requests it sends itself.

Every eve-link ESI request, including schema and metadata fetches, must identify
eve-link by name, version, and project URL in `User-Agent`. An embedding application
may add its own product and contact information through the public API; retain the
eve-link identity rather than replacing it. This follows
[ESI's User-Agent guidance](https://developers.eveonline.com/docs/services/esi/best-practices/#user-agents).
Validate supplied host information as a safe HTTP header value.

Eve-auth's `dev` branch implements this pattern in `user_agent.py` and issue
[eve-auth#17](https://github.com/DonalChilde/pfmsoft-eve-auth-manager/issues/17)
is closed. Its `HostIdentity` chain is ordered narrow-to-broad; the primary
application supplies product name, version, and contact, values are restricted to
printable ASCII, and comment delimiters in contact data are escaped. The builder
appends Eve Auth's own name, version, and project URL instead of replacing the host.
`EveAuthManager` propagates the composed value through its HTTP client, OAuth
metadata, JWKS, refresh, and revocation requests; `lookup_names()` accepts the same
host chain for ESI lookups. See the
[User-Agent builder at the inspected commit](https://github.com/DonalChilde/pfmsoft-eve-auth-manager/blob/83cc9be3a1e27c4446e0499545436a4ec17d2763/src/pfmsoft/eve_auth_manager/user_agent.py)
and [manager propagation](https://github.com/DonalChilde/pfmsoft-eve-auth-manager/blob/83cc9be3a1e27c4446e0499545436a4ec17d2763/src/pfmsoft/eve_auth_manager/sqlite/manager.py).

Follow the same composition model in eve-link: every eve-link ESI request includes
eve-link's identity, and a supplied embedding-application identity is retained as
the primary host identity rather than replacing eve-link. When passed to eve-auth,
provide the ordered host chain through its supported `host_identity` API; Eve Auth
appends its own identity. Validate the complete primary identity (product, version,
and contact) and reject unsafe header values. Without embedding-host details,
eve-link is the primary identity.

### 3. Disk cache

Use `diskcache-oxide` as the default HTTP response cache:

- open one local cache handle per process, share it across threads, and use the same
  compatible local cache to share entries across processes;
- use `durable=False` so reported storage failures are not converted into misses or
  dropped writes, subject to the backend-reported miss exception below;
- disable size-based eviction with `eviction_policy="none"`; expired entries still
  receive normal cleanup;
- use a small lock timeout on request-path operations;
- preserve the last successful response and ESI conditional headers;
- on a 304 Not Modified response, refresh the corresponding cached response's headers
  and freshness metadata while retaining its status and body;
- send `If-None-Match` and/or `If-Modified-Since` on revalidation only when the cached
  response contains their corresponding ESI HTTP headers;
- treat a 304 as a cache hit and successful response for public result types, never as
  an HTTP failure or a response with an empty body;
- if the 304 is malformed or lacks enough cache metadata to revalidate safely, fall back
  to a normal response fetch;
- report cache timeouts, decode failures, and other storage errors explicitly;
  do not treat them as misses or serve stale data as a success-shaped fallback;
- use `Cache` by default; consider `FanoutCache` only if a concurrency benchmark
  proves it benefits the expected load;
- keep rate-limit coordination in its own local state cache, separate from HTTP
  responses; do not add a queue cache unless needed;
- use local disk only; do not place the cache on NFS, SMB, object storage, or
  shared Kubernetes volumes.

Define the cached response as a `msgspec.Struct`, not a loosely typed dictionary or
dataclass. Include only the fields needed to reconstruct a response, including status,
headers, decoded JSON data, received time, and expiry metadata. Serialize the entry
with a `msgspec` codec for storage as a diskcache-oxide-supported value; do not assume
diskcache-oxide stores a `msgspec.Struct` directly. Transport metadata should remain
backend-neutral. Do not cache failed or invalid responses.

On 2026-12-10, the oldest and newest advertised ESI schemas (`2020-01-01` and
`2026-11-19`) declared only `application/json` for successful responses with a body.
Both also declared successful bodyless 204 responses for POST, PUT, and DELETE
operations. These are two schema snapshots, not a guarantee about all schema dates or
future responses. Treat a malformed or non-JSON body where the selected schema expects
JSON as an explicit response error, not a cacheable result. A valid bodyless success
is not an invalid JSON response.

Do not validate successful response bodies against the complete selected response
schema in the initial rewrite. Preserve decoded JSON, including fields and enum values
not present in the cached schema; ESI can add these without a new compatibility date.
Still check the structure required by the selected pagination strategy and fail
explicitly when it cannot produce a complete result. This does not change request
validation.

All detected local storage failures, including HTTP cache, schema files, rate-limit
state, authentication storage, and application-managed files, must fail explicitly
with an actionable error identifying the operation, location where applicable, and
cause. Report errors through the public API and CLI, not logs alone. An HTTP
response that cannot be written to an enabled cache does not make the affected
request successful. Continue independent work only when it does not depend on the
failed storage. Ordinary cache misses and expiry are not storage failures.

Diskcache-oxide's [storage documentation](https://mkennedy.codes/docs/diskcache-oxide/user-guide/storage-and-wal.html)
states that a missing or cut-short large-value file can be returned as a miss with
its row cleaned up. Accept that backend-reported miss as an exception to explicit
storage-failure reporting; do not assume `durable=False` or decode-error settings
make it distinguishable from an ordinary miss. Verify the selected library version's
behavior during integration. Errors that the backend actually reports, including
decode and I/O errors, must still be surfaced explicitly.

Do not offer a live HTTP response-cache bypass through the CLI or embedding API.
Use mocked transports for testing instead. ESI's
[caching guidance](https://developers.eveonline.com/docs/services/esi/best-practices/#caching)
warns against fetching a resource before its `Expires` time; an unrestricted
payload-cache bypass could violate that guidance. Backend replacement remains
available, but cache implementations used with live ESI must honor the same
freshness requirements.

After an unsafe request receives a 2xx or 3xx response, invalidate all stored
responses for its exact target URI, including the query, across cached identities and
other variants. Do this even if the response is otherwise reported as a failure,
such as a redirect or malformed success body. This follows the target-URI rule in
[RFC 9111](https://www.rfc-editor.org/rfc/rfc9111.html#section-4.4) but can cause
an early refetch before ESI's advertised expiry. Do not infer or invalidate other
URIs, including `Location` or `Content-Location` targets. Related data may therefore
remain cached, and this policy does not guarantee read-after-write consistency.
If the request may have been sent but no response is received, its outcome is
unknown and this response-triggered invalidation does not apply.

Coordinate invalidation and cache publication atomically across processes. A fetch
started before invalidation must not republish the invalidated representation after
the invalidation, even if the cache entry was absent when the fetch began; use a
target-URI generation or equivalent durable fence in addition to entry-version
checks. Preserve the fence while any older fetch could still publish. On conflict,
use the existing re-read and refresh policy. A cache hit already in progress may
race with invalidation. If invalidation fails, report the storage error explicitly
and indicate that the unsafe operation may already have succeeded; do not retry that
operation automatically.

Protect concurrent publication across processes with an atomic entry-version check.
Capture the version, or absence, of the entry used for a fetch or revalidation;
publish only if that state is unchanged. A 304 must never update a different cached
version from the one whose validators were sent. If another worker changed or
removed the entry, re-read it and use it if fresh, or revalidate or refresh the current
entry under its applicable policy within the existing retry budgets. Versions must
distinguish replacement entries even after expiry or deletion, so an old in-flight
response cannot match a new entry by accident. Perform the comparison and write
atomically, minimizing time in the cache transaction and preparing encoded data
beforehand; never hold a transaction across HTTP or an `await`. Large paginated
entries may still require disk I/O while the transaction is held, so benchmark
contention rather than assuming it is negligible. Report cache transaction failures
explicitly. This permits duplicate network requests; it does not coordinate same-key
fetches.

Before a queued cacheable GET or page attempt is sent, including after scheduler or
rate-limit waits, recheck the logical request's cache entry. If another worker has
published a fresh, usable complete entry, return it instead of sending that attempt;
perform the required local authorization check for protected entries. For paginated
requests, use the complete entry rather than mixing it with pages already fetched,
and cancel and clean up any outstanding page work under the cancellation rules.
Release any rate reservation for an attempt known not to have been sent; preserve
reservations for requests that may already have been sent. A cache check or a
released unsent attempt is not an ESI request start. Surface cache and reservation
storage failures explicitly. This recheck reduces avoidable duplicate requests but
does not provide same-key single-flight coordination: overlapping requests and
workers using different caches can still send duplicates.

Separate HTTP freshness from disk retention so stale non-paginated entries can remain
retrievable for conditional revalidation. `diskcache-oxide` hides entries after their storage TTL
expires, so do not use the HTTP freshness lifetime as the storage TTL. Store HTTP
freshness metadata in the entry and set disk retention to 30 days after a successful
cache write, resetting that period after a successful revalidation or replacement.
A cache hit alone does not extend retention. Eviction or retention expiry is a cache
miss, even if the entry's HTTP freshness would otherwise last longer. Do not retain
a separate expiry-only ledger: this keeps the design simpler but accepts the risk
of an early refetch when a still-fresh body has been evicted or its retention has
expired. ESI freshness cannot be enforced for an entry whose metadata is no longer
available.

Do not use the HTTP cache's size limit to evict live entries. Diskcache-oxide's
`eviction_policy="none"` allows the cache to exceed its nominal size limit, so this
is not a disk-space cap: storage can grow with the volume written within the
30-day retention period. Ensure the persisted cache policy is `none` even when
reopening an existing cache, and report configuration and storage failures
explicitly. Expired entries remain eligible for automatic cleanup.

When `Expires` is valid, use it for freshness even if `Cache-Control: max-age`
would expire earlier: keep serving the cached response until `Expires`, then check
for updates. This intentionally prioritizes ESI's expiry guidance over `max-age`
when they conflict; `no-cache` remains the explicit exception below. When `Expires`
is absent or invalid, use a valid `Cache-Control: max-age` to
determine freshness, accounting for HTTP response age rather than assuming the
response was generated when received. Report malformed freshness metadata and use
the valid alternative when available. If neither source supplies usable freshness,
retain a non-paginated response only when it has an ETag or Last-Modified validator;
revalidate it before every reuse.
If neither freshness nor a usable validator is available, treat the response as
`not-cacheable`. A matching 304 can still confirm a retained stale non-paginated body
without making it fresh for a later request. X-Pages collections instead use page 1's
freshness metadata and fetch the complete collection when stale; page 1 validators
alone cannot validate the combined data. Expose a derived expiry in `expires_at` when
freshness comes from `max-age`; otherwise use `null` when unavailable.

For single responses, honor `Cache-Control: no-store` by not retaining the response.
For an X-Pages collection, apply only page 1's `Cache-Control` directives to the
combined entry and ignore those of subsequent pages. This deliberately accepts that
the entry may contain data from a later page marked `no-store`, contrary to
[HTTP caching rules](https://www.rfc-editor.org/rfc/rfc9111.html#section-5.2.2.5).
A `no-cache` response must be revalidated before every reuse, even if `Expires` is
still in the future; if there is no validator, it cannot be reused from the cache.
An X-Pages collection with page 1 `no-cache` cannot use page 1 validators to
revalidate the entire collection and must be fetched in full before reuse.
This choice can cause a request before the ESI `Expires` time when the headers
conflict, and therefore carries the risk identified in ESI's caching guidance. If
effective headers after a 304 make an existing entry non-cacheable under these rules,
do not retain or reuse that entry for subsequent requests.

When a complete successful GET refresh produces a non-cacheable response, atomically
remove the old entry if its version still matches the one refreshed, then return it with
`cache_status: "not-cacheable"`. This includes a new 200 with `no-store` or
unsupported `Vary`, and a successful 204. Apply the X-Pages page 1 `Cache-Control`
rule above. If another worker changed the entry, do not delete that newer version;
use the existing version-conflict policy. Report cache transaction or removal
failures explicitly. An incomplete or failed paginated fetch remains a failure and
does not replace the complete old entry.

For non-paginated responses, the cache entry must retain ETag and Last-Modified values
when supplied by ESI so an expired entry can be revalidated with conditional HTTP
headers. A 304 response must merge only revalidation metadata into the existing entry;
the public result should return the complete prior body and preserve any response data
semantics expected by consumers.

For header merging, apply HTTP cache revalidation semantics: fields present in the 304
response replace fields with the same name in the cached 200 response, while fields
absent from 304 remain from the cached response. This should be case-insensitive, and
headers not permitted for cache updating (for example hop-by-hop fields) should not be
copied. Preserve the cached body and status, update response expiry and received
metadata, and retain new ETag or Last-Modified values supplied by 304; retain the old
values when the 304 does not supply them.

Cache keys should be strings, not UUIDs or arbitrary tuples. Derive each key from the
canonical request URL and add a minimal deterministic description of every request
dimension that affects the ESI response:

- HTTP method;
- canonicalized URL and query values;
- authorized identity slug only when required, derived from
  `CREDENTIAL_ID:CHARACTER_ID`, with the credential ID resolved from the submitted
  name through eve-auth;
- ESI compatibility date;
- language;
- tenant or other schema-defined response-affecting headers.

Do not include volatile values such as access tokens or ad hoc timestamps in the key.
Use a tagged/prefix-based key shape so cache inspection and invalidation remain
predictable. This supersedes the earlier credential-name-based identity: names are
unique among current credentials but can be reused after a credential is removed.

Honor response `Vary` when determining cache eligibility. If it contains `*` or
names a header whose effective value the key cannot safely represent, do not cache
the response. Return `not-cacheable` and include an `unsupported_vary` warning
identifying the unsupported header names or `*`, without exposing header values or
tokens. Consider all `Vary` header fields case-insensitively. Apply the same rule to
effective headers after 304 revalidation.

### 4. msgspec models

Move new public and internal JSON-facing models to `msgspec.Struct`, with explicit
field names and validation boundaries.

Create separate structures where state differs:

- an immutable request definition;
- a normalized runtime request;
- a successful response;
- a failed response;
- paged or grouped response results;
- progress snapshots;
- a cache entry;
- schema operation metadata;
- validation and execution errors.

Keep raw JSON parsing behind an explicit decode boundary. Prefer `convert`, strict
schema-defined validation, and `Decoded`/`ValidationError` handling over
Pydantic-internal magic. Serialization must never include runtime access tokens or
caller-supplied `Authorization` header values, including in invalid-record diagnostics.
Treat runtime authorization data as write-only state and replace or omit it before
response objects cross a public or disk boundary. Opaque caller data, including
`user_data` and request bodies, is not inspected for arbitrary secrets; callers are
responsible for what they place in fields returned in results.

Eve-link's own configuration uses `python-dotenv` and typed `msgspec` TOML decoding
instead of `pydantic-settings`. Dependencies may still use Pydantic until their own
refactors are complete.

### 5. ESI schema system

Replace the ad hoc mix of raw dictionaries, dereferenced dictionaries, and Pydantic
models with a typed schema index that is responsible for:

- compatibility-date discovery and refresh;
- cache entry discovery;
- latest-schema selection;
- operation lookup;
- path and base URL resolution;
- path, query, header, body, and authentication validation;
- pagination metadata extraction;
- caching metadata extraction;
- response metadata extraction;
- rate-limit metadata extraction.

The public schema API should support loading an exact compatibility date, loading the
latest cache entry, fetching updates, listing entries, clearing entries, and fetching
or storing schema artifacts.

Cache a schema for every currently valid compatibility date, not just the latest. When
a compatibility-date check discovers any change in the advertised set, including
removal without an addition, refresh the complete remaining valid set to pick up
backported rate-limit changes. Compare the advertised dates with the published set,
not merely the last observed dates, so an unsuccessful or pending refresh remains
eligible for a later attempt. Respect ESI cache headers and use conditional requests
where appropriate; if a refresh cannot yet be performed, report that it is pending
rather than claiming the set is current.
For a manual refresh, stage a complete replacement rather than clearing the working
cache first. Refresh the cached schema changelog whenever schemas are refreshed,
whether manually or after discovering a date-set change. Publish the replacement and
clear or retire the old schema set only after every required schema
and the changelog have refreshed successfully; on failure, retain the previous working
set and report the fetch or storage error explicitly. Once the new set is published,
new requests cannot select a removed date; requests already pinned to it retain their
snapshot and report any ESI rejection.

Treat an empty advertised compatibility-date set as a metadata failure rather than
publishing an empty schema set. Preserve any previously published set and report
that it may be stale; fail first-use initialization when no set exists. An empty
response does not count as a successful date check or update its timestamp.

Publish a refreshed set atomically so concurrent readers see either the complete old
set or the complete new set, never a mixture. Each input request retains the schema
snapshot it resolved for its entire lifetime; a refresh must not disrupt active
readers, pages, or retries. Prevent concurrent refreshes from overwriting a newer
published set with a candidate staged against an obsolete set. Retire old
artifacts only when readers no longer depend on them. Shared rate-limit state still
applies newly discovered conservative constraints as specified below.

On the first use of a schema-dependent workflow, including `run`, `validate`, schema
listing, documentation, export, and changelog display, automatically initialize an
absent schema cache by checking available dates and staging all valid schemas and the
changelog. Do not fetch schemas during installation. If a schema known to be valid is
missing, refresh the coherent set before using it. Report initialization or refresh
failures explicitly; never fall back to a different compatibility date. Validation
may fetch schema metadata for setup, but does not execute the submitted ESI operations.
Once initialized, these workflows do not check for new dates on every invocation.
Changelog display reports a missing changelog after initialization rather than
fetching it automatically.

Share one in-progress first-use initialization among concurrent schema-dependent
workflows on the same facade. Cancelling one waiter must not cancel initialization
still needed by another. Report an initialization failure to each affected workflow
and allow a later attempt. When the last waiter leaves, cancel initialization, stop
starting downloads, and clean up without publishing a partial set. Preserve applicable
reservations and wait for already-started blocking calls under the existing
cancellation rules. A new waiter arriving during cancellation waits for cleanup and
then starts a fresh attempt. Coordinate waiter changes and cancellation so a
remaining waiter is not accidentally abandoned. Separate facades or processes may
initialize concurrently; the existing atomic schema-set publication rules still
apply. This does not add single-flight coordination for ordinary ESI response-cache
misses.

Expose manual compatibility-date checking and schema refresh through both the public
API and CLI. A manual schema refresh must respect ESI freshness and conditional
request rules even when no new date was discovered.

Persist the time of the last successful compatibility-date check; failed checks must
not update it. When a CLI invocation finds that check is more than one week old, report
the age and suggest a manual check on stderr, without initiating a network request
solely to produce the warning. If no successful check is recorded, report that the
check has not yet been performed rather than claiming a specific age.

Raw ESI/OpenAPI JSON remains an input format. It should be normalized once into typed
eve-link structures rather than passed through CLI and request layers indefinitely.

### 6. Pagination

Implement one pagination strategy at a time behind a shared protocol.

For the rewrite baseline:

- implement ESI `X-Pages` pagination first;
- derive whether and how to page from the selected operation schema;
- determine the total page count from page 1's `X-Pages` response header;
- for routes using X-Pages, fail the logical request if any required page has a
  missing or invalid effective `X-Pages` value; do not assume one page. Other
  routes are not required to provide that header;
- accept an `X-Pages` count of zero only when page 1 succeeds with an empty array;
  preserve the zero count in the cache when otherwise eligible and report
  `page_count: 0` in detailed output. Page 1 must still satisfy the required header
  checks, including a valid `Last-Modified`. Reject zero with nonempty data and
  reject negative or malformed counts;
- construct all page requests deterministically;
- validate page query behavior before scheduling;
- keep page-number values out of user-provided query parameters;
- combine page data in ascending page-number order regardless of completion order,
  preserving each page's item order and duplicates; return the same ordering on a
  cache hit;
- require each page's decoded data to be an array for this combination; fail the
  logical request without publishing a partial aggregate if a page is not an array;
- return one successful logical response only when every required page succeeds and
  has a valid `Last-Modified` value consistent with the other pages;
- Treat missing pages or inconsistent `Last-Modified` values as a failed collection
  attempt, not a partial success. Retry eligible failures within the request's retry
  budget; if attempts are exhausted, fail the logical request with a useful error.
- Once the logical request is known to have failed, cancel its outstanding page
  requests and do not schedule remaining pages. Clean up cancelled tasks; unrelated
  logical requests in the batch should continue where possible.

Other ESI pagination strategies are live, but their implementation is deferred.
When operation metadata positively identifies an unsupported strategy, fail the
logical request explicitly rather than returning a partial collection as complete.
Do not treat ordinary non-paginated operations as unsupported. Identify the
relevant metadata for unsupported strategies during implementation; absence of
recognized metadata alone does not establish that an operation is unpaginated.

The ESI documentation describes [cursor-based](https://developers.eveonline.com/docs/services/esi/pagination/cursor-based/)
and [from-ID](https://developers.eveonline.com/docs/services/esi/pagination/from-id/)
strategies. A 2026-12-10 inspection of the `2026-11-19` OpenAPI schema found 12
operations declaring both `before` and `after`, and two declaring `from_id`:
character and corporation wallet transactions. These parameter names are useful
leads, not proof that names alone reliably identify every strategy; verify the
operation contract and schema metadata when implementing detection. This is one
schema snapshot, not an exhaustive or permanent endpoint list. Defer those wallet
transaction endpoints for the initial rewrite along with other from-ID pagination.

#### Pagination header investigation

The official [X-Pages documentation](https://developers.eveonline.com/docs/services/esi/pagination/x-pages/)
identifies the response's `X-Pages` header as the total page count and uses page 1 to
discover it. The [ESI caching guidance](https://developers.eveonline.com/docs/services/esi/best-practices/#caching)
recommends comparing `Last-Modified` across pages.

On 2026-12-10, a live inspection of the oldest and newest advertised schema dates
(`2020-01-01` and `2026-11-19`) found 40 and 38 operations, respectively, with an
explicit `page` query parameter. Every such operation declared `X-Pages`,
`Last-Modified`, and `ETag` in its 200 response; none declared `Expires`. These are
two schema snapshots, not a guarantee about all dates or runtime
responses. The repository's minimal schema test fixtures do not establish paginated
response-header behavior.

A live public market-orders request on the newer date returned `X-Pages: 420` and the
same `Last-Modified` on pages 1 and 2. Both responses also included `ETag` and
`Expires`, even though the sampled schema did not declare `Expires`. Runtime headers
remain authoritative for the actual response; schema declarations alone do not prove
that a header is present or absent.

ESI suggests avoiding collection downloads close to expiry. For the initial rewrite,
do not add a pre-download wait based on page 1's remaining freshness. Instead, detect
inconsistent pages and use the bounded collection-restart policy below. This accepts
the risk of wasted page requests or retry exhaustion when the dataset changes during
a download.

#### Caching X-Pages results

- Cache the complete combined result under one logical request key, excluding the
  internally generated `page` parameter. A fresh hit retrieves the complete result
  with one cache lookup and no network requests.
- Use only page 1's `Cache-Control` directives for the combined entry, including
  when later pages specify `no-store` or `no-cache`; the accepted standards exception
  is described above.
- Publish a combined entry only after all required pages succeed. A failed, cancelled,
  or incomplete fetch must not replace a complete cached entry or be cached as a
  complete result; return the failure according to the public result policy.
- Store the combined decoded data and page 1's metadata, including the page count,
  rather than page boundaries or other pages' validators. Use page 1's freshness
  metadata for the combined entry. When it is stale, download the whole collection
  without conditional page requests; do not infer that a 304 for page 1 validates
  the other pages. This supersedes the earlier per-page revalidation design.
- Do not impose an application-level size cap on a combined collection in the initial
  rewrite. Bounded scheduling and input buffering limit concurrent work, not the
  memory required for one complete decoded result or its serialization. Document that
  a sufficiently large result may exhaust memory, and an operating-system termination
  may prevent any normal error result. Benchmark representative large collections.
- Detect changes in page count from response metadata. If an `X-Pages` value is
  missing or invalid, fail the logical request and report the affected page. If
  valid counts or pagination metadata are inconsistent, discard the candidate update
  and refetch the collection rather than publishing a potentially incomplete result.
  A failed refresh must not make an incomplete result appear successful.
- Compare each page's `Last-Modified` with page 1's during the full download. The
  [ESI caching guidance](https://developers.eveonline.com/docs/services/esi/best-practices/#caching)
  says paginated pages should have the same `Last-Modified` value. A mismatch fails
  the collection attempt: cancel remaining pages, discard that attempt, and retry
  the complete collection within the request's retry budget. Never combine pages across
  mismatched attempts or publish a mismatched aggregate.
- For a mismatch restart, use the normal randomized backoff without waiting for page
  1's `Expires`, even if it is still in the future. Ignore later pages' `Expires`
  values. Pages are expected to share page 1's expiry, but that is not a verified
  guarantee. This deliberately accepts the risk of fetching before ESI's advertised
  expiry and conflicts with ESI's general caching guidance.
- Missing or invalid effective `Last-Modified` on any required page fails the
  logical request. Cancel outstanding pages, report the affected pages and reason,
  and do not publish or return a successful aggregate. Equal values are a useful check,
  not proof of snapshot consistency.
- Replace the combined entry as one cache value only after a complete refresh. As with
  the initial multi-page fetch, page responses may represent different moments in time;
  do not claim snapshot consistency unless ESI provides it.
- Include actionable information in failure messages: identify missing or failed pages
  and relevant failure causes or HTTP status when available; for `Last-Modified`
  mismatches, identify the affected pages and values. Never expose authentication
  tokens.

#### Future pagination strategies

##### Approved cursor and `from_id` execution behavior

X-Pages remains the only implemented and cached strategy. Positive cursor metadata
is currently rejected, and runtime request validation does not infer `from_id`
pagination from a parameter name. The following execution behavior is approved for
later implementation:

- Add an explicit request pagination policy with `single` and `all` modes. A
  strategy's natural default should preserve ESI's response unit: X-Pages continues
  to collect all known pages, while cursor and `from_id` operations default to
  `single`. Callers must explicitly request `all` before eve-link traverses an
  unknown-length collection.
- `single` returns one server response without treating the continuation value as a
  library-owned implementation detail. Cursor operations return the cursor envelope
  unchanged so callers can choose `before` or `after`; `from_id` operations return
  the one array response and the caller remains responsible for selecting its next
  boundary.
- `all` returns success only after complete traversal. It never returns or publishes
  a partial aggregate when a page fails, a continuation loops, or traversal exceeds
  a safety limit. Preserve the server's traversal order rather than silently sorting
  or deduplicating records.
- Bypass the HTTP response cache completely for cursor and `from_id` operations.
  Do not read, conditionally revalidate, write, refresh, or invalidate cache entries
  for either a `single` page or an `all` traversal. Every run goes to ESI and reports
  `cache_status: "not-cacheable"`.
- An `all` traversal fetches every page live. It must not reuse individual cached
  pages from earlier traversals or combine cached continuation state with live
  responses. The complete result exists only for that execution and is not retained
  as an aggregate cache entry.
- Do not add special cursor or `from_id` cache keys while caching is disabled. If
  future work enables caching, design key separation, token validity, expiry,
  snapshot boundaries, and invalidation as a new explicit decision rather than
  relying on the general request key.

###### Cursor-specific behavior

Cursor operations are positively identified by `x-pagination: cursor`. The schema
also identifies the `cursor` response object and the operation's collection field.
Require exactly one supported collection field and reject malformed or ambiguous
schemas during indexing instead of guessing.

For `single` mode, preserve the server's response object. For `all` mode, begin in
the direction selected by the caller:

- no `after` or `before`: begin at the operation's documented beginning and follow
  `cursor.after` forward;
- `after`: continue forward with each returned `cursor.after`;
- `before`: continue backward with each returned `cursor.before`;
- both `after` and `before`: reject the request as invalid.

Stop successfully only when the response no longer provides a continuation cursor
in the selected direction. Return an object with the same collection field
containing the combined items and omit the completed `cursor` continuation. Detect
repeated cursors as a traversal failure. Bound retries and total continuation count,
and cancel outstanding work without publishing partial data. Cursor traversal is
sequential because each request depends on the previous response token.

Cursor tokens may represent server-side positions or snapshots whose behavior is
not fully observable by eve-link. A successfully returned aggregate is therefore a
complete traversal observed by that run, not a proof that every page came from one
immutable server snapshot. This uncertainty is why cursor caching remains disabled.

###### `from_id`-specific behavior

The `from_id` name alone is not sufficient positive runtime metadata for arbitrary
OpenAPI operations. The initial `from_id` implementation should use an explicit
operation-contract registry (or future schema extension) identifying at least:

- the query parameter that supplies the boundary;
- the response record field that becomes the next boundary;
- the ordering direction;
- the termination rule; and
- whether duplicate or repeated boundary values are an error.

The initial registry may cover only the character and corporation wallet transaction
operations and map their `transaction_id` fields to the next `from_id`. Do not infer a
continuation field for every operation merely because it has a `from_id` query
parameter.

For `single` mode, return the server array unchanged. For `all` mode, request the
first page, select the endpoint-defined oldest/newest boundary according to the
direction contract, and send that boundary as `from_id` for the next page. Continue
until the endpoint produces an empty page or an explicit continuation condition says
traversal is complete. Reject non-progressing, repeated, malformed, or
direction-violating boundaries. A short nonempty page is not, by itself, proof of
completion unless the endpoint contract declares a page-size boundary.

Return the combined array only after the terminal condition. Preserve page and item
order, including the caller's initial `from_id` window, and do not silently merge
different endpoint histories. Because this strategy is endpoint-specific, any
collector logic and safety checks should be represented by explicit contract data
rather than hard-coded branches scattered through the request facade. Do not retain
the combined history in the HTTP cache.

###### Implementation and future caching requirements

Before implementing either strategy, add schema/report fixtures for the relevant
endpoint contracts, confirm the actual ESI continuation and termination behavior,
and define public result-shape details for `single` and `all`. Add tests for
repeated continuations, interrupted traversal, cancellation, and rate-limit
behavior. Verify that cursor and `from_id` requests never read or write the HTTP
cache, always report `not-cacheable`, and remain uncached with authenticated
responses as well as public responses.

Revisit caching only after ESI's continuation-token lifetime, request invalidation,
expiry, and snapshot behavior are sufficiently clear to support a safe design.
Such a change requires a separate approved cache contract and must define whether
it applies to individual pages, complete aggregates, or both. X-Pages remains the
only cached pagination strategy in the meantime.

### 7. Rate limiting

Derive rate-limit groups and relevant response metadata from operation schema metadata
when available.

Respect and expose standard ESI rate-limit headers and schema-defined limits. Preserve
sanitized JSON server error details and HTTP status, including 420/429 and
endpoint-specific errors, under the public error policy above. Do not attempt to
reproduce Monolith limits by guessing undocumented thresholds.

On 2026-12-10, the official
[ESI rate-limit documentation](https://developers.eveonline.com/docs/services/esi/rate-limiting/#monolith-rate-limits)
documented a market-history Monolith limit of 100 requests per minute per source IP,
shared with other applications. It warned that Monolith limits can change without
notice. The `2026-11-19` schema did not provide an `x-rate-limit` extension for that
operation. The user reports achieving 600 market-history fetches per minute; this
observation is not a guaranteed limit or a controlled benchmark.

The same documentation describes Monolith 520 responses with labels such as
`ConStopSpamming` and `MailStopSpamming`. Their outer JSON `error` field contains a
Python-like string; the documented `remainingTime` is in 100-nanosecond ticks and
may include a trailing `L`. Do not evaluate the field as code.

Treat documented Monolith figures as informative warnings, not authoritative fixed
quotas or automatic hard caps. Do not substitute the observed 600 per minute as a
new assumed limit. Continue to honor actual server responses and the existing 420/429
failure and cooldown policies.

Run independent requests asynchronously using configurable starting limits of 10
in-flight ESI requests and 600 ESI request starts per minute. Pace starts roughly
100 milliseconds apart rather than releasing a 600-request burst. These are local
scheduler defaults applied separately to each eve-link instance, not claims about
ESI's limits; schema-defined bucket constraints and cooldowns still apply. Count each
network request, including schema and metadata fetches, pages, revalidations, and
retries; fresh cache hits do not count. Schema and metadata fetches share these same
per-facade limits with ESI operations, including during first-use initialization. Do not
require schema-derived bucket metadata before fetching the schemas needed to obtain
it; continue to apply applicable known cooldowns and response-driven policy.

Schedule other eligible buckets while one waits, and check fresh cache entries before
network admission. Avoid holding cache transactions while waiting or sending.
Benchmark throughput, latency, throttling, and storage contention before tuning
concurrency or changing cache type. Do not coordinate these two local scheduler
limits between instances or processes: concurrent applications can exceed either
limit in aggregate, and users must coordinate their downloads when needed. Document
this for standalone and embedded use. Applications fetching different ESI segments
may use different buckets, but actual bucket identity depends on ESI's group and
identity rules, not on application names or assumptions about segments. Persistent
schema-derived bucket coordination remains shared by instances using the same
compatible state cache, subject to the format-change limitation below.

Process independent requests that can still finish when another request is limited or
fails. A blocked rate-limit bucket must not unnecessarily block unrelated buckets or
fresh cache hits, while genuinely shared limits must still be respected. Check the
cache before scheduling network work where possible. Retrying or resubmitting a batch
can reuse successful cached GET results without sending those hits to ESI; never cache
failed or incomplete paginated results as successes. Retry limits and delays are
specified in [Retry cases](#retry-cases).

Treat batch requests as independent: input order does not guarantee their execution,
network-send, or completion order, including for requests to the same URI. A later
GET may therefore run before an earlier state-changing request completes. Callers
that require an ordering dependency must submit the later request only after the
earlier one finishes; a CLI caller can use separate invocations. Sequencing alone
does not guarantee read-after-write consistency for related cached URIs or ESI data.

Use bounded lookahead for streamed input rather than a disk-backed input queue.
Schedule eligible work already read without waiting for an unrelated blocked bucket,
subject to output backpressure. If the bounded buffer fills with blocked requests,
later unread requests can be delayed even when their buckets are available. Do not
read an unbounded stream merely to discover eligible work farther ahead. Reconsider
bounded disk-backed spooling later only if measurements show this delay warrants it;
it is not part of the initial rewrite.

Consume synchronous input iterables on the event-loop thread and require their
iteration to be non-blocking. Document that a blocking synchronous iterator can stall
other work and cancellation; callers with I/O-bound input should provide a
cooperative async stream instead. The CLI must handle waiting for streamed input
without blocking the event loop, while retaining the existing bounded-input and
cancellation rules.

Caller-supplied iterables and their iterators remain caller-owned; the job does not
explicitly call `close()` or `aclose()` on them. Stop consumption and wait for any
in-progress read to finish or be cancelled before cleanup completes. Cancelling an
async read can itself cause the source to close or run cleanup, so later resumption
is not guaranteed. Callers must clean up their own sources; the CLI closes files and
other resources it opens itself.

When no bucket is known for a route, use the configured local scheduler and any
applicable known cooldowns; do not invent or configure a fallback bucket quota.
Continue to report 420/429 and apply the existing response-driven cooldown rules.
Learn a previously unknown bucket from valid response headers and share the
observation through the compatible rate-state cache for subsequent requests.
Requests sent before discovery may not be fully accounted for, so learning reduces
risk but does not guarantee avoidance of 429s. Report invalid or incomplete bucket
headers when they are present without inventing a limit; an unknown route with no
bucket headers is not itself an error.

The HTTP subsystem should support:

- per-group or per-identity limiters;
- configurable concurrency and paced request starts;
- response-header observation;
- delay and retry scheduling;
- no automatic infinite retry;
- explicit errors or result events for exhausted limits;
- progress reporting for completed and failed requests.

The public API should report the selected policy and limiter state, where practical,
without requiring CLI consumers to understand transport internals.

#### Persistent rate-limit state

Use a separate local `diskcache-oxide.Cache` for rate-limit state so CLI invocations
and embedded applications using the same compatible cache coordinate across
processes and restarts:

- Open it directly with `durable=False` and `eviction_policy="none"`, not through a
  registry that can return `NullCache`. Store state separately from the rebuildable
  HTTP response cache, with explicit expiry after the relevant window or cooldown.
- Atomically reserve capacity before sending and update usage and cooldowns from ESI
  responses. Use short transactions; never await or perform network requests while
  holding a transaction. Account for requests already in flight and prevent an older,
  out-of-order response from shortening a newer cooldown.
- Track the schema-defined floating-window rate-limit group and applicable identity,
  using ESI's documented bucket scope rather than assuming that the HTTP cache's
  credential ID and character ID are the rate-limit identity. Account conservatively
  for costs not known until responses arrive and for requests interrupted after sending.
- Store valid response-observed route-to-group and limit information in the shared
  state cache and apply it to subsequent requests, including when the selected schema
  does not specify a bucket. Associate observations with the request's operation and
  compatibility date, while coordinating usage by the actual group and applicable
  identity rather than splitting the bucket by date. Reconcile conflicts with schema
  or other observations conservatively and report them.
- When a route's schema and valid response observations identify different groups,
  warn and apply every conflicting group to subsequent network requests for that
  route. Reserve capacity atomically against each distinct applicable group before
  sending and account for the request conservatively in each. Keep the groups'
  ledgers distinct; do not apply one group's remaining-token observation to another.
  This may unnecessarily delay other routes sharing those groups. Requests sent
  before the conflict was discovered may not be fully accounted for.
- Retire a conflicting assignment for new requests only after a freshly published
  schema for that compatibility date and a valid response agree on the group. The
  confirming request must start after publication and use that published snapshot;
  an older in-flight response must not resolve the conflict. Apply this resolution
  only to the matching operation and snapshot, and retain conflicts still relevant
  to older pinned snapshots. Keep existing usage and reservations in each ledger
  until they naturally expire. ESI can change again after agreement, so subsequent
  conflicting observations must be handled and reported under the same rules.
- For unauthenticated requests, use one shared public identity per rate-limit group
  and compatible state cache instead of discovering the externally visible IP. This
  conservatively combines workers with different egress IPs using that cache. Workers
  using separate state caches remain uncoordinated even if they share an ESI source IP.
- Persist applicable 429 `Retry-After`, 420 error-limit resets, and the one-minute
  suspected Monolith route cooldown. Store restart-safe UTC deadlines, relying on the
  stated system-clock assumption.
- A 420 with a valid error-limit reset pauses new ESI sends across the compatible
  shared state cache until the reset, regardless of route, credential, or bucket.
  The affected request fails without retry; fresh cache hits and already-sent
  requests remain unaffected. Workers on different egress paths may be paused
  unnecessarily. Check the shared cooldown atomically with rate admission without
  holding a transaction while sending; an already-admitted request may race with
  a newly observed 420.
- On a state-store failure, explicitly report an actionable error and do not send
  network requests that depend on the unavailable state. A fresh HTTP cache hit can
  still be served if it does not depend on the failed store.
- Use local disk only. Coordination covers only processes sharing the same actual
  compatible cache; other machines, applications, or cache formats may consume the
  same ESI limits. ESI responses remain authoritative and local accounting must not
  claim global knowledge.

Accept and document diskcache-oxide's
[format-upgrade behavior](https://mkennedy.codes/docs/diskcache-oxide/user-guide/storage-and-wal.html):
a format change can open a separate versioned cache rather than migrate existing
entries. Concurrent processes using different formats may therefore have independent
ledgers even under the same requested directory; a sequential upgrade may begin with
an empty ledger and lose active reservations or cooldowns. No state migration or
cross-format coordination is required for the initial rewrite. This is a known
rate-limit risk, not proof that no earlier usage occurred. Never clean up an old
format while workers that use it are running.

For schema-defined or response-learned floating-window buckets, use a persistent
reservation ledger:

Store one record per rate-limit group and applicable identity, without separating it
by compatibility date. For unauthenticated traffic, the shared public identity may
combine multiple real ESI buckets. The record contains timestamped usage costs,
in-flight reservations with internal IDs and restart-safe timeout deadlines,
applicable limits, and relevant server observations. Store route and error-limit
cooldowns as separate records keyed by their actual scope. Use
diskcache-oxide-supported values and avoid storing access tokens.

Use short atomic transactions to check every applicable window and reserve capacity,
then reconcile the matching reservation after a response. Preserve records across
schema updates, extending their retention when a longer applicable window requires
it. Expiration must not remove a bucket record while it still contains relevant usage
or in-flight reservations. If a changed window extends beyond already expired history,
apply the retained history and server feedback as described below.

1. Before sending a network request, atomically reserve a conservative token cost in
   each distinct applicable bucket. If capacity is insufficient, wait until
   reservations expire or the request is cancelled; never hold a transaction while
   waiting or sending.
2. After receiving a response, reconcile the reservation with the reported cost and
   applicable ESI headers. The current ESI documentation specifies 2 tokens for 2xx,
   1 for 3xx, 5 for most 4xx excluding 429, and 0 for 5xx. Keep costs and window
   behavior grounded in current ESI documentation and schema metadata, not an
   assumed fixed rate.
3. On 420 or 429, fail the affected logical request and atomically record any
   applicable known cooldown for subsequent work. An older response must not shorten
   an existing cooldown.
   [x] Transport metadata parsing and EveLink.run() now persist available
   Retry-After/X-ErrorLimit-Reset cooldowns and report 420/429 failures.
4. If a request is interrupted after it may have been sent, conservatively retain its
   uncertain reservation until it expires. Do not assume ESI never received it.
5. Serve fresh HTTP cache hits without reserving tokens because they do not contact
   ESI.

Reserve 5% of each known bucket's maximum token capacity as unused headroom:
local reservations must not consume that margin. Account for integer token costs
conservatively, and report a configuration or policy error rather than waiting
forever if a request cannot fit within the usable capacity. This is a capacity margin,
not an additional time margin for uncertain reservations.

Use expiration and restart-safe UTC timestamps to preserve the applicable floating
window. No special recovery for system-clock adjustments is required.
Treat server headers as observations of server state: concurrent or external clients
can change the bucket. Apply these reconciliation rules:

- Parse `Retry-After` as either nonnegative delay seconds or an HTTP-date. A zero
  delay or a date already in the past is valid and means that observation's cooldown
  has elapsed; do not apply the missing-header fallback solely because no time
  remains. Never let it shorten a separate, still-active cooldown. ESI currently
  documents the seconds form; use the existing system-clock assumption for dates.
- Reconcile a known response cost with the reservation using ESI's reported cost.
- Retain each valid `X-Ratelimit-Remaining` as an admission cap for the reported
  bucket, so it constrains capacity whenever it is lower than the local estimate,
  even if local reservations expire later. Respect the existing 5% headroom and
  conservatively account for local in-flight and subsequent requests that may not be
  reflected in that observation; when uncertain, double-count rather than assume
  they were included. Retain the restriction for a full applicable bucket window
  after receiving the observation, using restart-safe timestamps. Do not extend an
  older restriction merely because another response arrives; evaluate still-active
  restrictions conservatively. This may delay work longer than necessary and cannot
  account for external requests made after the observation.
- On a timeout or interruption where a request may have been sent, retain the
  worst-case reservation until one full rate-limit window after the request timeout,
  plus 5 seconds. After a crash, use the stored timeout deadline as the starting point.
  This is conservative but cannot guarantee when ESI processed a delayed request.
- If headers are missing or invalid for a schema-known bucket, log the issue and retain
  conservative accounting rather than assuming capacity.
- For a suspected Monolith 429 without a usable cooldown, apply the one-minute
  affected-route fallback. Do not claim that missing headers prove the cause.
- If a 429 provides a valid `Retry-After` and one or more groups apply, atomically
  apply its cooldown to every applicable group for the affected identity, including
  a valid group newly learned from that response. This includes conflicting groups
  because the cause may be ambiguous; other routes sharing those buckets can be
  delayed. Other identities remain subject to their own bucket and independently
  known cooldowns. A Monolith limit may have a broader scope than these buckets,
  so this does not guarantee avoidance of further 429s.
- If a 429 provides a valid `Retry-After` but neither its response nor known
  metadata identifies a group, apply the reported cooldown to the affected route
  across workers sharing the state cache. Key this conservative route cooldown by
  HTTP method and schema path template, across path values, credentials, and
  compatibility dates; allow unrelated routes to proceed. The underlying unknown
  ESI bucket could include other routes, which may still receive 429 responses.
- If a 420 reset is missing or invalid, fail the affected request and explicitly
  report the missing or invalid reset. Do not guess a cooldown or create an
  indefinite shared block; allow subsequent requests to try, subject to any
  independently known cooldowns. This accepts the risk of repeated 420 responses.
- Never let an older observation increase available capacity or shorten a cooldown.

Test restart-safe timeout deadlines and benchmark realistic bucket sizes: updating a
single record rewrites its contents, so optimize the representation if measured
contention or storage costs make it necessary without weakening atomic coordination.

#### Compatibility-date investigation

Different ESI schema compatibility dates can describe different rate-limit metadata.
Maintain and refresh the complete valid schema set when advertised dates change, as
described in the schema system above. Do not assume that
different compatibility dates imply independent ESI buckets: requests may share the
same real bucket and must not receive separate token budgets merely because they use
different schemas.

Compare all currently supported schemas when refreshed. Record the schema
compatibility date and fetch time, then compare operation method/path and `operationId`,
rate-limit group, `max-tokens`, and `window-size`, including missing metadata. Compare
both common operations across dates and all definitions for the same group within and
across schemas. Surface discrepancies and reconcile them with actual response headers;
do not use an older, less restrictive specification to silently increase capacity.
Preserve existing usage records, reservations, and cooldowns across schema refreshes;
a new schema must not reset a shared bucket. Reuse retained records when applying a
changed limit or window, and keep them for any longer applicable window. Records may
expire naturally once no longer needed; previously expired records cannot be
reconstructed. For conflicting limits on the same bucket, enforce the more
conservative limit. If limits have different windows and are not directly comparable,
enforce each applicable constraint rather than comparing token counts alone. When
history is insufficient after a policy change, use the retained records and server
feedback rather than pausing solely to cover missing history. This accepts the risk
of a 429: expired records cannot be treated as proof that no earlier usage occurred.

Refreshing on new dates reduces stale-schema risk, but it does not prove limits cannot
change between discoveries. Continue to honor server observations and report conflicts.

Initial investigation on 2026-12-10:

- The local cache contained 14 compatibility-date schemas from `2020-01-01` through
  `2026-08-18`, fetched at different times. Their 194 common method/path operations
  had identical `x-rate-limit` metadata across those cached copies.
- The cached `freelance-job` group had a `900/15m` limit in schemas through
  `2026-08-04` and `12000/15m` in the `2026-08-18` schema. Since the files were
  fetched at different times, this alone does not establish a compatibility-date
  difference.
- A contemporaneous live comparison of all 15 advertised dates (`2020-01-01` through
  `2026-11-19`) found no `x-rate-limit` differences among the 169 method/path operations
  common to all schemas, and no differing `max-tokens`/`window-size` pairs among the
  46 group names across the schemas. The `freelance-job` group now reports `12000/15m`.
  This supports backporting in the observed snapshot but does not prove it for every
  operation present in only some schemas or for future updates.

#### Retry cases

- For 429 and 420, fail the affected logical request without retrying it. Preserve
  the error and respect `Retry-After` or the reported error-limit reset for subsequent
  network work in the applicable scope.
- For a suspected Monolith 429 without usable cooldown headers, apply a one-minute
  fallback cooldown to the affected route. Clearly log the response status, operation,
  missing or invalid headers, and cooldown.
- Recognize documented Monolith throttling labels in 520 responses before applying
  the generic 5xx retry policy. Fail the affected request without retry, report the
  throttling, and use a valid reported remaining time for subsequent work. Parse the
  error field as untrusted data, never as executable code; convert documented ticks
  without shortening the reported wait. Apply the cooldown to the affected HTTP
  method and schema path template for that character, across credential sets and
  compatibility dates sharing the state cache; other characters and routes can
  continue. If the character identity is unavailable, apply it to that route across
  characters. If no usable duration is reported, use a one-minute fallback and warn;
  honor any longer valid server-provided wait. Other 520 responses follow the
  general 5xx policy below.
- For GET timeouts, connection failures, and HTTP 500, 502, 503, or 504 responses,
  use bounded backoff; use jitter for transient server errors. Other 5xx statuses,
  including unrecognized 520 responses, fail without automatic retry. Classify the
  HTTP status independently of whether an error response body is valid JSON.
- Token refresh is the responsibility of eve-auth, not eve-link. When reacquiring
  after an applicable token rejection, request a forced refresh through eve-auth
  with `min_seconds=-1`.
- Treat HTTP 401 on an authenticated GET as an applicable token rejection, even if
  `WWW-Authenticate` is absent. Retry that HTTP request at most once for
  authentication, and only with a different access token. If reacquisition fails,
  the token is unchanged, or the retry fails, report the error. This retry also
  consumes the normal page/request and logical-request retry budgets. A 401 does not
  prove the token expired. Do not trigger authentication reacquisition or retry in
  response to a 403, a public request, or a non-GET operation.
- If a 304 cannot be paired with a usable cached body, retry once without conditional
  headers.
- Retry X-Pages `Last-Modified` mismatches by restarting the complete collection,
  subject to the budget and the explicit early-refetch exception above.
- Do not retry validation errors or missing permissions. Do not automatically retry
  potentially non-idempotent operations without a policy that accounts for ambiguous
  outcomes.
- Use a hybrid budget per input request: at most two retries per page (or per
  non-paginated request), two complete collection restarts, and 100 total retry
  events. Each input request has its own budget, even within a batch. Count each
  individual retry as one event and each complete collection restart as one event,
  even though a restart may make many HTTP calls. Initial requests do not consume
  retry events. Each collection restart resets the two-retry allowance for each
  page in the new attempt, but does not reset the request's 100-event budget or
  its collection-restart count. Enforce the total across concurrent page retries.
  When a logical request definitively fails, cancel its outstanding pages as
  described above.

Give each schema or metadata HTTP operation its own budget of at most two retries
under the same GET retry and delay rules, whether it is part of first-use
initialization, a check, or a refresh. An unusable 304 may trigger at most one
unconditional retry within that budget; 420 and 429 are not retried. These budgets
are separate from submitted requests' budgets. If a required artifact ultimately
fails, report the initialization or refresh failure and do not publish a partial
schema set.

Default retry delays:

- Timeouts, connection failures, and transient errors: randomize between 0.5 and
  1 second for the first retry and between 1 and 2 seconds for the second.
- X-Pages `Last-Modified` mismatches: randomize between 2 and 4 seconds before the
  first collection restart and between 4 and 8 seconds before the second.
- Unusable 304: retry immediately without conditional headers. An eligible retry
  after token reacquisition also requires no additional backoff.
- 420 and 429: do not retry the affected request; retain the applicable cooldown.

Honor any longer server-provided wait. A missing header alone does not prove a Monolith
limit; do not report the cause as certain. The fallback is a reactive delay, not an
inferred Monolith quota. Never retry indefinitely or guess undocumented limits.

#### Visibility for 420 and 429

Treat these responses as signals to investigate a possible development or rate-limit
design issue, not as ordinary retry events. Do not implement early warnings solely
because a documented remaining budget is low in the initial rewrite. Existing
rate-limit admission and response-driven cooldown rules still apply.

- Log the first 420 and the first 429 observed per job as warnings, with the status,
  operation, cache key or URL, attempt number, and server-provided wait and
  rate-limit headers when available. Aggregate later occurrences in the job summary
  rather than emitting the same detailed warning for every response.
- Capture `X-Ratelimit-Group`, `X-Ratelimit-Limit`, `X-Ratelimit-Remaining`,
  `X-Ratelimit-Used`, `Retry-After`, and, for the error-limit scheme,
  `X-ESI-Error-Limit-Remain` and `X-ESI-Error-Limit-Reset` when present. Headers
  may be absent, including for Monolith limits; do not infer a bucket or limit.
- Include counts by status, affected operations or known buckets, and cumulative
  rate-limit wait time in the job summary. Keep bucket observations separate and
  timestamp them; a concurrent response is not necessarily the latest server-side
  state. Aggregation does not suppress individual request errors or other required
  warnings, such as a missing or invalid cooldown.

### 8. Authentication

Keep authentication behind a protocol instead of importing auth-manager types deeply
into request and HTTP code.

At minimum define operations for:

- resolving an authorized character credential;
- resolving a submitted credential name to its eve-auth credential ID for cache
  identity;
- checking the current locally stored credential and character authorization before
  returning an authorized cache hit;
- obtaining a usable access token through eve-auth;
- reporting authentication configuration or authorization failures.

Integration with pfmsoft-eve-auth-manager should occur through adapters in eve-link.
Use the dev branch until the family rewrite is complete. Eve-auth owns token refresh;
eve-link must not implement it independently. Check the dev interface during
integration. Record any behavior needed from eve-auth but unavailable there separately
for its next refactor cycle, rather than assuming or implementing it in eve-link.

Before returning each fresh authorized cache hit, check through eve-auth that the
resolved credential and its character authorization still exist in local storage.
Report missing authorization or storage failures explicitly rather than serving the
entry. This local check must not require token refresh or an ESI request. It cannot
detect external revocation that eve-auth has not learned about, and concurrent
revocation may race with the check.

If the same client and character are revoked and later reauthorized, their resolved
credential ID and character ID can match an earlier authorization. Allow reuse of
still-fresh entries from that earlier authorization after the local check succeeds,
including when the scope grant has changed. Do not add an authorization-generation
cache dimension or invalidate entries solely because authorization was reestablished.
The local existence check does not verify current ESI permissions or external
revocation.

#### Eve-auth token reacquisition investigation

The eve-auth `dev` branch at
[83cc9be](https://github.com/DonalChilde/pfmsoft-eve-auth-manager/commit/83cc9be3a1e27c4446e0499545436a4ec17d2763)
exposes [`EveAuthManager.get_authorization_payload()`](https://github.com/DonalChilde/pfmsoft-eve-auth-manager/blob/83cc9be3a1e27c4446e0499545436a4ec17d2763/src/pfmsoft/eve_auth_manager/service.py#L284)
by credential ID or name and character ID. The API accepts strict `min_seconds`
values from `-1` through `1200`; `-1` forces token refresh even when the stored token
is fresh. Issues
[eve-auth#15](https://github.com/DonalChilde/pfmsoft-eve-auth-manager/issues/15)
and [eve-auth#16](https://github.com/DonalChilde/pfmsoft/eve-auth-manager/issues/16)
are closed.

The SQLite manager serializes refreshes per database path, credential, and character
within one process. It re-reads the stored authorization after acquiring that lock
and returns a token another caller has already replaced; a conditional database
update prevents a stale response from overwriting newer stored token state. The
branch includes a concurrent forced-refresh test. This lock is process-local:
separate processes can still make overlapping remote refresh requests, although
the conditional update prevents a stale database overwrite. Cross-process refresh
serialization is deferred, not a requirement for the initial rewrite; document the
risk for overlapping CLI and API processes using the same auth database. Eve-link
must use the managed API and must not reimplement eve-auth's token validation or
storage workflow.

When an authorized identity first needs an ESI network request in a batch, request a
token from eve-auth with `min_seconds=600` and keep its expiry in memory. A fresh
authorized cache hit does not trigger token acquisition. Before each network request,
including pages and retries, check the expiry; reacquire through eve-auth when less
than one minute remains. Perform this check after any rate-limit or retry wait so a
long queue cannot leave the request using an expired token. This avoids an auth-manager
lookup for every page while allowing long-running batches to refresh when needed.

Keep the current token and expiry together in per-identity in-memory state, with a
refresh lock per identity and eve-link instance. When concurrent requests need a
token, one asks eve-auth while the others wait and recheck the resulting state.
Each already-started HTTP request keeps its own token snapshot; a replacement applies
to subsequent sends and does not by itself invalidate successful responses or cached
data for the same identity.

On an applicable authentication rejection, reuse a different token already obtained
from eve-auth for that identity if one is available; otherwise reacquire through
eve-auth with `min_seconds=-1` and apply the GET retry policy above. This in-memory
coordination does not coordinate separate eve-link instances. Never log or serialize
token values.

Authorized cache keys must use the resolved credential ID and character ID without
containing the access token. Runtime response objects must purge or omit access tokens
before public serialization and caching.

### 9. Progress reporting

Expose the latest in-memory progress snapshot for a batch rather than a stream of
individual page, cache, or wait events. Include total logical requests when known,
completed logical requests, failed requests, cancelled requests, and elapsed time.
Completed counts all finished requests, including failures and cancellations. Count
execution errors other than cancellation and invalid validation results as failures;
count cancelled requests separately, not as failures. Both counts are subsets of
completed. Unread input is not completed. For streaming input with an unknown total,
do not report a misleading percentage.

Include a job state: `running`, `completed`, `cancelled`, or `failed`. `completed`
means input processing finished normally, even if individual requests failed;
`failed` indicates an invocation-level failure. The CLI still exits nonzero when
individual requests fail. A cancelled job can have fewer completed requests than a
known total. If cancellation overlaps an invocation-level failure, including a
failure during cleanup, the final job state is `failed` and the structured job
error remains available. Still produce cancellation records for accepted unfinished
requests where possible; cancellation must not hide the failure.

The CLI and embedded applications use the same public progress interface. For
example, a web server embedding eve-link can read snapshots while displaying an update
progress bar. A slow or absent progress consumer may miss intermediate states but
must not block execution or cause an unbounded queue to accumulate. Result streams
still apply bounded output backpressure. The final snapshot remains available after
completion. Progress state is local to the running instance;
cross-process or persistent monitoring is not required for this initial design.
Detailed request outcomes and diagnostics remain available through results and logs.
Allow cancellation from embedding code and quiet and verbose CLI modes. CLI progress
uses Rich to render snapshots on stderr, never into JSON/JSONL response output. Show
an indeterminate progress display while the total is unknown; `--quiet` suppresses
progress but not results or errors. Rich rendering belongs to the CLI, not the
embedded API. Expand progress details later if real use exposes a need.

Centralize CLI output policy in a small messenger or equivalent shared helper:

- Write serialized JSON/JSONL results to stdout when stdout is the selected output
  destination, including when it is a terminal or a pipe. Do not apply terminal
  styling, wrapping, or progress rendering to the data stream.
- Use a Rich stderr console for errors, warnings, informational messages, and
  progress. Detect whether stderr is a terminal independently of stdout; show the
  live progress bar only on a terminal and omit it for redirected stderr. Errors and
  warnings remain visible when stderr is redirected.
- `--quiet` suppresses progress and informational messages, not results, warnings,
  or errors. Do not set `Console(quiet=True)` on a console also used for errors.
- Construct Rich `Progress` with the stderr console and both
  `redirect_stdout=False` and `redirect_stderr=False`, so its default redirection
  cannot intercept structured stdout or alter stderr. Send CLI messages through the
  same stderr console while the progress display is active.

### 10. Performance logging

Provide general performance visibility through logging, without requiring detailed
response output or a metrics service. Use monotonic timing for durations and clearly
identify units. Distinguish end-to-end batch time from individual HTTP elapsed time.

- **INFO:** log one summary per invocation or batch, including elapsed time, logical
  request and page counts, successes and failures, cache outcomes, requests per second,
  and total rate-limit wait. Specify whether wait is cumulative across concurrent
  requests so it is not mistaken for wall-clock time.
- **DEBUG:** log individual request and page timings, HTTP status, cache key when
  available, retries, and rate-limit waits.
- **WARNING:** log throttling that causes delays.
- **ERROR:** log requests or batches that ultimately fail.

For cacheable GET requests, consider logging the string cache key instead of a separate
URL when a request identifier is useful, since the key contains the URL and request
dimensions. URLs, query parameters, credential names, and character identifiers may
be logged for this application; the authentication token is sensitive and must never
appear in logs. Exclude or redact authorization headers and tokens, and ensure the
cache key itself never includes a token. Do not log request bodies or `user_data` by
default.

Keep high-volume per-request or per-page records at DEBUG and favor batch summaries
for large workloads. Storage failures should be visible in logs and explicitly
reported to the caller. Library code should emit through named loggers without configuring the
embedding application's root logger; standalone CLI logging configuration remains at
the application boundary. Retain rotating log files for standalone operation.

## ESI Service Reference

Use the maintained ESI service documentation as the external reference:

- [EVE ESI overview](https://developers.eveonline.com/docs/services/esi/overview/)
- [EVE Developers](https://developers.eveonline.com/)

ESI response behavior and schema metadata should remain the authority for endpoint
contracts. Browser or external research should not replace tests against serialized
schema fixtures.

## Existing CLI and API Compatibility Decisions

Record decisions explicitly rather than inheriting historical names:

- `run` and `validate` accept the same single and batch input forms.
- Keep execution and validation result envelopes consistent with the shapes above.
- Detailed output includes runtime metadata without tokens or secret headers.
- `run` and `validate` default to stdin and stdout for pipeable workflows.
- Generated request builders and a separate schema-cache clearing command are
  deferred from the initial CLI.
- Use nested noun/verb command groups, for example `eve-link schema refresh` and
  `eve-link config reset`, rather than flat or abbreviated command names.

## Public API Shape

Use these public names:

- `EveLink`: public facade.
- `EveLinkSettings`: application settings.
- `EsiRequest`: submitted request.
- `EsiResult`: correlated result record, including input index, submitted request
  when available, and success or failure.
- `EsiSuccess` and `EsiFailure`: result variants.
- `EsiError`: error code, message, optional HTTP status, optional sanitized JSON
  server error details, and an optional unknown-outcome flag.
- `EveLinkJobError`: typed exception for an invocation-level job failure.
- `ProgressSnapshot`: current batch progress.
- `EveLinkJob`: execution or validation handle.
- `EsiSchema`: schema model.

Use one execution method for a single request or a collection/async stream of
requests. `EveLink.run(...)` returns an `EveLinkJob` exposing an async stream of
result records, the latest progress snapshot, and cancellation. A single request also
produces one result record; CLI JSON output preserves the previously specified
single-object and batch shapes.

`EveLink.validate(...)` accepts the same input forms and returns a handle streaming
per-request validation results, without executing the submitted ESI operations.
It may fetch missing schema metadata as described above.

Bind each facade to one event loop on its first asynchronous use. Its jobs, schema
operations, and closure run on that loop; concurrent jobs on that loop are supported.
Reject use from a different event loop explicitly. Direct cross-thread access is not
supported; hosts can marshal work to the owning loop or create a separate facade for
another loop. Compatible local caches can still coordinate separate facades.

Start each job when `run()` or `validate()` creates it, without waiting for result
iteration. Work can proceed, including sending state-changing requests, before the
caller reads results. Bounded input and output buffering still apply, so a job may
pause under result backpressure. Callers must cancel or close jobs they no longer
want; schema initialization and batch snapshot pinning follow the rules above.

Allow only one active result-stream consumer per job. Reject a concurrent consumer
explicitly rather than splitting or broadcasting results. Each result is delivered
once; after the first iterator is closed, a later consumer can resume undelivered
results without replaying earlier ones. Closing an iterator does not close the job.
Progress snapshots remain independently readable.

For an invocation-level failure, retain a structured `EsiError` on the job and set
its state to `failed`. Yield the available completed and cancelled request results
first, then raise `EveLinkJobError` carrying that structured error when result
iteration reaches the failure. The error remains inspectable on the job without
draining its stream. Do not invent an input index or per-request result for the
invocation error. Individual request failures remain result records and do not raise
this exception. Normalize backend-specific exceptions, and apply the existing secret
redaction rules to the exposed error.

Cancellation of either job stops reading new input and starting work. Preserve
completed results and produce a cancelled failure for each accepted request that
has not finished; unread input has no result. A request is accepted once the job
reads it and assigns its input index. Do not consume the rest of an input stream
merely to cancel it. Clean up in-flight tasks, retain applicable reservations when
a network request may have been sent, and do not cache incomplete paginated results.
If a state-changing request was already sent, report that its outcome may be unknown
and do not retry it automatically. Respect bounded work and output backpressure;
job cleanup must not require the caller to keep consuming the result stream.

Cancelled results use the shared error shape with code `cancelled`, including for
validation; do not report an unvalidated request as invalid merely because it was
cancelled. Undelivered results remain available while the cancelled job is open;
closing the job discards them. Provide explicit async closure and an async context
manager. Closing an active job cancels it and waits for cleanup without closing the
shared `EveLink` facade or unrelated jobs. Breaking out of result iteration alone
does not implicitly close the job.

Provide explicit async closure and an async context manager for `EveLink` as well.
When facade closure begins, reject new jobs, cancel its active jobs, and wait for
their cleanup before closing facade-owned resources. Cleanup must not require result
consumption. Facade closure does not discard undelivered results from jobs that
remain open; callers can still drain or explicitly close those jobs. Closing one
facade must not cancel jobs owned by another facade.

Backend instances supplied by an embedding caller remain caller-owned. Facade
closure waits for that facade's work using them to finish, but does not close those
instances; the caller is responsible for their lifecycle. Close resources created
by the facade without cascading closure into caller-owned backends.

On Ctrl-C, the CLI requests job cancellation, writes completed and cancelled
results that remain available, and exits with status 130. Report any overlapping
invocation-level or cleanup failure as well. Finish a started JSON array when the
output remains writable; JSONL continues to use one complete record per line.
Forced termination or a broken output pipe may still leave incomplete output.

Schema operations are grouped under `EveLink.schema` and follow the CLI names:

```text
EveLink.schema.list(...)
EveLink.schema.check(...)
EveLink.schema.refresh(...)
EveLink.schema.export(...)
EveLink.schema.doc(...)
EveLink.schema.changelog(...)
```

Additional schema-loading, internal model, and protocol names should fit the pfmsoft
family conventions and be chosen before implementation.

## Implementation Checkpoint - 2026-12-20

Verified implemented and tested:

- rewrite `EveLink`, `EveLinkJob`, `EveLink.validate(...)`, settings snapshots,
  protocol-based HTTP/cache/auth, pagination, and schema operations;
- compatibility-date selection and explicit cached/live schema initialization;
- selected schema snapshots are reused within a selection instance; each job pins
  its latest snapshot before reading input, while explicit dates resolve per request;
- concurrent first-use initialization on one facade shares a task, with waiter-aware
  cancellation and retry after failure; complete schema/changelog sets are staged
  and published under a shared lock with stale-refresh fencing;
- diskcache-oxide HTTP/rate-limit adapters and transactional versioned cache
  publication; the HTTP adapter supports durable target-generation fences and
  atomic indexed invalidation; the facade uses these with compatible caches and
  retries GETs after publication conflicts; CLI `run` opens the persistent response
  cache for public and credential-partitioned authenticated GETs;
- facade cache hits require verifiable freshness; no-store responses are not
  retained, and fenced backends revalidate stale single responses with validators
  while paginated responses refresh in full; unrepresentable freshness values
  are logged and bypass caching;
- `Vary: *` and unsupported or malformed field names prevent caching and produce
  an `unsupported_vary` warning without copying malformed header contents;
- max-age freshness requires one complete valid delta-seconds directive; malformed
  and conflicting directives cannot create fresh cache entries;
- schema-declared X-Pages requests use the pagination backend; ordinary requests
  bypass it, and missing pagination backends produce explicit failures;
- persistent 420/429 cooldowns, response-header parsing, per-job diagnostics,
  bounded retry budgets, and Monolith-route fallback;
- reservation storage failures are reported without resending received requests;
  malformed 420/429 bodies retain cooldown headers and do not bypass cooldowns;
- recognized `ConStopSpamming` and `MailStopSpamming` 520 responses are parsed
  without evaluation, fail without generic 5xx retries, and persist the reported
  Monolith cooldown; paginated 520 responses remain available to the coordinator;
- HTTP transport enforces the remaining persisted reservation deadline across
  pacing and network I/O; definitely unsent reservations are released and possibly
  sent reservations remain retained;
- cache, rate-limit, and authentication worker calls finish before cancellation
  cleanup completes, including repeated cancellation; failures are reported without
  exposing backend exception text. Batch and stream submission is bounded by the
  configured scheduler, and reservations cancelled before send are released;
- JSON/JSONL parsing components, sample generation, direct schema commands,
  configuration init/reset, and rewrite result envelopes;
- facade run and validation jobs accept decoded records, preserving safe submitted
  objects and reporting record errors without stopping subsequent requests;
- sized, synchronous, and async `run` inputs execute within the scheduler's
  configured concurrency bound and publish completed results out of order. Async
  stream lookahead is bounded by that same limit, and later source failures wait
  for already-accepted requests so their completed results remain publishable;
- CLI run and validate use strict JSON/JSONL decoding, preserve single versus batch
  JSON output shape, and continue after invalid JSONL records; both commands stream
  selected or extension-identified JSON and JSONL input and require an explicit
  input format for stdin or ambiguous filenames;
- CLI run and validate stream completed results to stdout or privately staged files,
  cancel jobs on output errors, and publish finalized files atomically; on Ctrl-C,
  they drain accepted results, finalize writable output, and exit 130;
- streamed execution updates terminal-only progress from public job snapshots as
  results arrive; both commands report result warnings and failure summaries on
  stderr even in quiet mode;
- job snapshots count accepted work immediately and completed results before output
  delivery, tracking failed and cancelled results separately within completed;
  snapshots also distinguish running, completed, cancelled, and failed jobs, with
  cleanup errors taking precedence over cancellation, and report elapsed time that
  stops advancing after termination; totals are available for single and sized inputs
  and remain unknown for streamed or unsized input until it is exhausted;
- output format is inferred from `.json` or `.jsonl` destinations, defaults to JSON
  for stdout, and requires an explicit option for unrecognized filenames;
- streamed jobs publish completed results after a later input failure;
  POSIX pipe reads can be cancelled without closing caller-owned stdin; other
  platforms' event-loop pipe support and cancellation remain unverified;
- authentication adapters for streamed execution initialize when first required;
- CLI `validate` calls the public facade using cached or explicitly supplied schemas;
- CLI `run` sends HTTP requests using the selected schema, obtains authorized
  tokens from nested eve-auth settings, and collects declared X-Pages responses;
  persistent cooldowns apply to ordinary and paginated requests; eligible public
  responses use a persistent HTTP cache with credential/character partitions, while
  shared rate admission accounts for each page, retry, and consistency recheck;
- valid 420 error-limit resets apply a shared global cooldown; persistent
  reservations check this and the route cooldown atomically; the built-in X-Pages
  collector reserves each page, retry, and consistency recheck, while uncoordinated
  custom paginators retain one reservation per collection;
- X-Pages consistency restarts use the same randomized backoff as ordinary retries.
  Later pages fetch in bounded concurrent batches, preserve ascending aggregate
  order, and cancel outstanding tasks immediately after a page failure or metadata
  mismatch;
- network sends share one facade's configured in-flight semaphore and paced start
  interval, including schema and metadata fetches. A cancelled reservation is
  released if pacing ends before the send; schema sends also use shared rate
  state and persist received 420/429/Monolith cooldowns;
- schema operation indexes retain declared rate-limit groups, capacities, and raw
  window specifications and reject structurally invalid declared metadata;
  unresolved request-body object or schema references fail indexing rather than
  disabling body validation;
  documented minute/hour windows can be interpreted on demand and schema-selected
  public and authenticated groups enforce persistent floating-window capacity with
  five-percent headroom. The facade reserves the worst-case five-token cost and
  reconciles the
  documented status-class cost or valid reported token use after each received
  response. Server-reported remaining capacity and response-learned groups are
  retained across requests. A remaining-token observation applies only to the
  response-declared group, and multi-group reconciliation commits atomically;
  known 429 cooldowns apply to both route and learned group scopes;
- CLI transports identify eve-link by name, version, and project URL; embedded
  transports can use `build_eve_link_user_agent` to prepend a validated host chain;
- recursive server-error redaction and runtime header/body request construction.
- authenticated backend exception details are withheld, while JSON server errors
  are returned after recursively redacting known token values; missing tokens are
  rejected before transport execution;
- copied request envelopes redact caller-supplied authorization headers, including
  malformed header maps, in both validation and execution results;
- cancelled sent mutations report an unknown outcome; reservations for attempts
  that might have been sent are retained until their deadline;
- transport failures after a potentially sent mutation report an unknown outcome
  and preserve any HTTP status received before response processing failed;

Verified package state:

- direct `pfmsoft-api-request`, `pfmsoft-eve-snippets`, and
  `pydantic-settings` dependencies are removed;
- maintained tests and wheel builds pass at this checkpoint;
- legacy `run-group`, `uuid`, and nested `schema cache`/`schema util` command
  registrations are removed.

Remaining follow-up verification:

- Windows event-loop pipe cancellation has not been exercised in this Linux
  environment; POSIX cancellation and broken-pipe behavior are covered.
- `x-pagination: cursor` and `x-pagination: from-id` are rejected explicitly. Schema
  documentation reports the two observed wallet operations as `from_id` because
  they expose that query parameter, but runtime validation does not infer a
  pagination contract from the name. Both strategies remain deferred under the
  approved no-cache execution design above.
- Request-body validation intentionally rejects unsupported OpenAPI constraints
  instead of claiming complete dialect support.
- Synthetic one-page, many-page, and cache-miss benchmark fixtures exist; their
  timings are workload baselines, not portable performance guarantees.

### Public API and CLI implementation comparison

This status block distinguishes implemented behavior from planned architecture. It
is authoritative for later rewrite work until a phase updates the implementation.

#### Public API

- **Implemented:** `EveLink`, `EveLinkSettings`, `EsiRequest`, `EsiResult`,
  `EsiSuccess`, `EsiFailure`, `EsiError`, `EsiValid`, `EsiInvalid`,
  `EveLinkJobError`, `ProgressSnapshot`, `EveLinkJob`, HTTP/cache/auth/pagination
  protocols, schema selection/pinning, and settings snapshots.
- **Implemented:** `EveLink.run(...)` accepts single requests, collections, and async
  streams. It pins schema selection, schedules bounded work, retains completed and
  cancelled results, and cleans up or retains reservations according to whether a
  request could have been sent.
- **Implemented:** `EveLink.validate(...)` accepts single, collection, and async-stream
  inputs and returns `EsiValid`/`EsiInvalid` validation results without transport,
  cache, or authentication execution.
- **Implemented:** `EveLink.schema.list(...)`, `EveLink.schema.check(...)`,
  `EveLink.schema.refresh(...)`, `EveLink.schema.clear(...)`, and
  `EveLink.schema.export(...)` exist. Export distinguishes the original raw
  document, dereferenced form, or both, including `--all` file workflows.
- **Implemented:** `EveLink.schema.doc(...)` and
  `EveLink.schema.changelog(...)` read the coherent schema/changelog publication
  and serialize results through the CLI output layer.
- **Mismatch to remove or supersede:** `EsiSchema` is still exported for legacy
  schema cache/reporting code. It is not the rewrite public request/result model
  and should not be documented as `EveLink.schema` functionality.
- **Lifecycle:** progress state uses a closed `Literal` state set rather than a
  runtime enum. Event-loop binding, bounded result buffering, stream resumption,
  cancellation retention, Ctrl-C cleanup, and one-active-result-consumer rejection
  are implemented and tested.

#### CLI

- **Implemented:** direct `eve-link run`, `eve-link validate`, `eve-link samples`,
  `eve-link config init/reset`, direct `eve-link schema list/check/refresh/doc/
  export/changelog`, and `eve-link version` without settings output.
- **Implemented:** `run` uses a live HTTP transport and cached or explicitly
  supplied schemas, including X-Pages collection, nested auth, persistent
  cooldowns, authenticated/public response-cache partitions, schema fetch
  coordination, and shared rate admission.
  `validate` uses the public facade and the same schema-selection mechanism.
- **Implemented:** both commands accept stdin/stdout, JSON arrays and
  JSONL, format overrides, and file destinations with owner-only atomic publication
  and input-alias protection. They use strict incremental input decoding and
  stream completed results to stdout or privately staged files. `run` and `validate`
  catch `KeyboardInterrupt`, drain accepted cleanup, and integrate OS-signal exit
  behavior.
- **Implemented:** `schema` commands replace the removed nested
  `eve-link schema cache` and `eve-link schema util` groups. `schema export`
  supports one date or `--all`, raw/dereferenced/both formats, and refuses
  multi-file stdout export.
- **Removed:** `eve-link run-group`, `eve-link uuid`, `eve-link rewrite`,
  `eve-link schema cache`, and `eve-link schema util`.

## Diskcache-Oxide Planning Details

The HTTP cache should follow the diskcache-oxide usage model:

- open one cache handle per process and share it across threads;
- use `Cache` unless real multi-process benchmark evidence requires `FanoutCache`;
- set `durable=False` and configure decode-error handling to raise; never silently
  replace an unavailable cache with a `NullCache`;
- set a request-path timeout near 1 second;
- track HTTP freshness separately from a bounded disk retention `expire`, so stale
  non-paginated entries remain available for 304 revalidation;
- use `msgspec.Struct` serialization or a registered exact type, never pickle arbitrary
  application objects in the shared cache;
- keep no cache state in a network filesystem;
- keep cache administration, clear operations, and WAL checkpoints outside concurrent
  request paths;
- propagate `Timeout`, `TransactionBusy`, decode, format/layout, and write failures
  as actionable storage errors through the cache protocol;
- test cache hits, misses, expiry, concurrent workers, and explicit cache storage
  failures.

## Migration and Module Plan

The implementation can initially follow this module split:

- `eve_link/api.py` - public facades and application workflows;
- `eve_link/models.py` - public msgspec request, response, and progress types;
- `eve_link/configuration.py` - env-file and TOML settings resolution;
- `eve_link/snippets/` - provenance-tracked reusable configuration and identity
  helpers, with application-specific validation and error translation at callers;
- `eve_link/schema/` - schema loading, indexing, fetching, validation metadata;
- `eve_link/request/` - request normalization and operation/runtime conversion;
- `eve_link/pagination/` - pagination protocols and X-Pages implementation;
- `eve_link/rate_limit/` - schema-derived policy and limiter adapters;
- `eve_link/http/` - transport protocol, HTTP backend, cache protocol, disk cache;
- `eve_link/auth/` - authentication protocol and eve-auth-manager adapter;
- `eve_link/progress.py` - progress snapshot contracts;
- `eve_link/serialization.py` - shared msgspec encoders and decoders;
- `eve_link/errors.py` - public normalized errors;
- `eve_link/cli/` - Typer argument parsing and rendering only.

Some existing modules can be rewritten in place. Modules that retain platform,
transport, or CLI dependencies may be deleted or collapsed once the public API and
tests are established.

## Incremental Rewrite Plan

Implementation now uses side-effect-free settings resolution, explicit atomic
configuration initialization, coordinated backed-up reset, and eve-auth 0.5.0
initialization. The request/result models, strict JSON and JSONL streams, schema
selection, operation index, runtime request builder, cache protocols, transport,
authentication, pagination, rate-limit ledger, facade jobs, and CLI adapters are all
implemented behind the public API.

The schema index retains an immutable pinned document, resolves supported local
reference chains, records operation and parameter metadata, identifies X-Pages and
explicit `x-pagination` strategies, rejects unresolved request-body references, and
retains schema rate-limit metadata. The validator is intentionally fail-closed for
the supported OpenAPI 3.0 and 3.1 base-dialect subset: primitive types, arrays,
objects, enums, bounds, local references, required request bodies, and caller maps.
Unsupported constraints are rejected instead of partially validated.

The standalone CLI and library use the rewrite settings and models. `run`,
`validate`, direct schema operations, samples, configuration, and eve-auth commands
are registered on the public rewrite surface; legacy command groups are removed.
The remaining scope is limited to the documented platform/deferred follow-ups rather
than incomplete rewrite infrastructure.

### Phase 0: Baseline and decisions

- [x] Confirm the clean-rewrite scope: this plan replaces 0.x interfaces rather than
  preserving compatibility.
- [x] Specify eve-link's settings improvements and defaults; migration by other
  family apps is not a prerequisite for starting the rewrite.
- [x] Document retained and removed CLI/API capabilities.
- [x] Specify public request, result, progress, and error names and use one `run`
  interface for single and batch execution.
- [x] Establish the JSON and debug-output secrets policy; the rules are specified
  throughout the request, result, and logging sections.
- [x] Capture current behavior and known bugs in maintained tests.
- [x] Create benchmark fixtures for one-page, many-page, and cache-miss workloads.

### Phase 1: Core models and schema

- [x] Add msgspec request, response, error, progress, and cache-entry models.
- [x] Add initial EveLink facade, job, progress, error, and HTTP/cache/auth protocol
  boundaries with a fake-transport single-request slice.
- [x] Add initial diskcache-oxide cache and httpx2 transport adapters.
- [x] Replace eve-link's direct Pydantic models and pydantic-settings usage with
  msgspec, stdlib JSON, and rewrite settings resolution.
- [x] Add python-dotenv application-directory resolution and typed msgspec TOML
  settings, with explicit validation and documented precedence.
- [x] Reuse and adapt the provenance-tracked TOML configuration snippet for loading,
  backup, initialization, replacement, and reset; preserve the stronger atomic
  no-clobber initialization and conflict-safe reset requirements.
- [x] Expose the approved scheduler limits and logging verbosity in TOML while
  retaining the agreed fixed cache-retention and retry policies.
- [x] Provide the commented default `config.toml` template and initialize it when
  missing for the CLI and library default-configuration path, without overwriting
  an existing file or initializing when a caller supplies settings explicitly.
- [x] Provide configuration-only setup and factory reset; coordinate nested
  configuration through the owning app after its corresponding refactor.
- [x] Complete integration only after an eve-auth version provides its own
  side-effect-free settings resolution and configuration initialization.
- [x] Require confirmation and a non-destructive backup before resetting only the
  current app's configuration; support `--force` without skipping the backup.
- [x] Implement strict JSON decode and encode boundaries.
- [x] Add recursive server-error JSON redaction for authorization-like keys,
  preserve JSON null/nested objects, and return None for non-JSON values.
- [x] Add requestBody required/omitted/null and base array/primitive/object
  validation to the rewrite parameter validator.
- [x] Rebuild typed schema operation indexes.
- [x] Add schema parameter validation and runtime URL/query construction to EveLink.run()
  when a selected OperationIndex is supplied.
- [x] Extend runtime construction to carry schema-validated caller headers and
  JSON request bodies, with runtime-managed headers excluded from caller header maps.
- [x] Define schema-derived pagination and rate-limit metadata.
- [x] Add compatibility-date and latest-schema public operations.
- [x] Resolve each request's schema selector and retain its resolved date for the
  logical request, including pages, retries, and cache keys.
- [x] Add exact/latest compatibility-date resolution and per-facade pinned
  operation-index reuse.
- [x] Cache every valid schema and refresh the entire valid set when advertised dates
  change, respecting ESI caching and reporting incomplete refreshes.
- [x] Add initial protocol-based schema provider for cached initialization, live
  compatibility-date refresh, and missing-date schema downloads.
- [x] Expose manual date checks and schema refreshes, and report stale or missing
  successful date checks in the CLI.
- [x] Test valid and invalid request JSON, unknown fields, and missing operation metadata.

### Phase 2: HTTP and cache

- [x] Define HTTP, cache, auth, and progress protocols.
- [x] Implement the async HTTP transport.
- [x] Add initial httpx2 transport adapter with redirects disabled and a 60-second
  timeout.
- [x] Enforce the fixed per-attempt total HTTP deadline and persist corresponding
  restart-safe reservation deadlines.
- [x] Identify eve-link in ESI User-Agent headers, with optional embedding-host
  information and consistent schema-fetch identification.
- [x] Reuse the provenance-tracked User-Agent identity-chain snippet, retaining
  validated host identity and appending eve-link's identity for every ESI request.
- [x] Record the matching User-Agent mechanism and nested host propagation for the
  next eve-auth refactor.
- [x] Implement diskcache-oxide cache storage and string cache keys.
- [x] Add initial diskcache-oxide cache adapter with no size eviction, bounded
  lock timeout, 30-day default entry expiry, and explicit storage exceptions.
- [x] Disable HTTP cache size-based eviction, including when reopening an existing
  cache, while retaining 30-day expiry and surfacing storage failures.
- [x] Add cache response `msgspec.Struct` serialization.
- [x] Add cache hit/miss, expiry, and explicit timeout and storage-failure tests.
- [x] Guard concurrent cache publication with atomic version checks, including 304
  revalidation, expiry or deletion, and replacements from another process.
- [x] Add versioned cached HTTP entries and compare-and-set/delete publication
  primitives for stale-worker detection.
- [x] Add real cross-process stale-publication coverage and exact-target URI
  invalidation with a retained generation fence.
- [x] Add initial HTTP 304 revalidation wrapper for ETag/Last-Modified, typed cache
  entries, refreshed retention metadata, and no-store/non-cacheable removal.
- [x] Add 304 revalidation tests for ETag, Last-Modified, combined conditional headers,
  refreshed expiry metadata, and malformed or unusable 304 responses.
- [x] Benchmark cache-miss and concurrent page execution.
- [x] Add a cacheability policy for ESI GET operations.

### Phase 3: Execution workflows

- [x] Implement the public `run` interface for single and batch execution.
- [x] Implement X-Pages pagination. Future unsupported strategies are rejected only
  after a positive metadata contract is defined; query parameter names alone remain
  insufficient evidence.
- [x] Cache complete X-Pages results as one logical entry with page 1 metadata, and
  test fresh hits, full stale refresh, page-count changes, failures, and cancellation.
- [x] Add initial X-Pages collector and preserve combined page-count metadata in
  HTTP/cache response types.
- [x] Add bounded X-Pages restarts for page-count and Last-Modified mismatch,
  explicit restart-limit failures, and unusable-304 unconditional one-retry.
- [x] Integrate an optional pagination backend and complete logical cache entries
  into EveLink.run(), with per-request pagination and cache error normalization.
- [x] Test `Last-Modified` agreement, mismatches, missing or invalid values, and
  mismatches during full collection refresh.
- [x] Integrate schema-derived rate-limit policy.
- [x] Add a persistent diskcache-oxide rate-limit ledger with typed reservations,
  UTC deadlines, cooldown storage, cross-process writes, and explicit failures.
- [x] Integrate reservation/cooldown checks into EveLink.run() network-send paths,
  with release after completed send attempts and normalized rate-limit failures.
- [x] Aggregate 420/429 counts in EveLinkJob progress snapshots and expose
  cooldown wait totals for per-job diagnostics.
- [x] Attach the first 420/429 warning to the affected EsiResult and keep later
  occurrences in job progress counts only.
- [x] Enforce no-retry behavior for 420/429 and a one-minute route fallback for
  unidentified 429 responses without usable Retry-After.
- [x] Implement and test persistent, atomic local rate-limit state shared across
  CLI and API invocations using the same compatible cache, including cooldowns and
  explicit storage errors.
- [x] Implement bounded GET retries for eligible 5xx/timeouts: at most two retries
  with 0.5–1s and 1–2s randomized backoff. 420/429 never retry.
- [x] Integrate eve-auth-manager dev adapter.
- [x] Add eve-auth 0.5.0 protocol adapter for async token lookup and normalized
  authentication failures.
- [x] Record any missing eve-auth behavior separately for its next refactor cycle.
- [x] Implement cancellation and progress snapshots.
- [x] Add EveLinkJob cancellation, accepted/completed/cancelled progress snapshots,
  concurrent-consumer rejection, and close/discard behavior.
- [x] Add performance and cache-failure logging with safe request identifiers.
- [x] Normalize HTTP and backend failures into public result types.
- [x] Remove application behavior from CLI modules.

### Phase 4: CLI and utilities

- [x] Rewrite CLI command definitions as API adapters.
- [x] Replace legacy `eve-link run` execution with EveLink.run(); preserve
  stdin/stdout/file and overwrite options and rewrite result envelopes.
- [x] Replace `eve-link validate` execution with EveLink/rewritemodel validation.
  Legacy `run-group` and UUID-keyed group execution are removed.
- [x] Add an isolated rewrite run adapter with JSON/JSONL stdout and stderr
  progress/error policy.
- [x] Remove the duplicate `eve-link rewrite` CLI group.
- [x] Implement the approved direct command names:
  `run`, `validate`, `samples`, `config`, `schema`, and `auth-manager`.
- [x] Preserve useful stdin/stdout, file, plain, and quiet behavior.
- [x] Add the application-directory override, input-format detection, JSON
  indentation, schema export, cached changelog, and dereferenced-schema
  documentation output.
- [x] Report eve-link and nested pfmsoft app versions without displaying settings;
  limit startup settings logs to explicitly selected non-secret values.
- [x] Centralize CLI output policy and render Rich progress only on terminal stderr.
- [x] Rebuild schema cache commands on public cache API.
- [x] Replace schema cache list, clear, update, and doc CLI dependencies on
  eve-snippets with stdlib/SchemaProvider/SchemaCacheManager implementations.
- [x] Rebuild validation, samples, and schema documentation utilities.
- [x] Replace schema fetch, changelog, compatibility-date, docs, and request-builder
  utility eve-snippets dependencies with stdlib/protocol implementations where
  applicable.
- [x] Replace UUID and samples utilities with stdlib-only rewrite implementations.
- [x] Expand `eve-link samples` with public/authenticated singles, X-Pages market
  examples, three-request market-history batch JSON, JSONL, and omitted/null/latest
  compatibility-date examples.
- [x] Add CLI tests for exit codes and output destinations.

### Phase 5: Documentation and release

- [x] Replace maintained docs with final public API and CLI examples.
- [x] Document cache keys, cache lifetime, pagination, and rate-limit behavior.
- [x] Document authentication setup with the dev auth-manager branch.
- [x] Add standalone and embedding examples.
- [x] Remove `pfmsoft-api-request` and `pfmsoft-eve-snippets` dependencies.
- [x] Remove `pfmsoft-eve-snippets` as a direct project dependency and remove
  eve-link's direct source imports.
- [x] Update the changelog and project overview.
- [x] Run full tests, lint, format, packaging, and documentation builds. The final
  repository-wide suite, Ruff checks, format check, package build, and docs build
  all pass.

## Test Strategy

Maintain tests for behavior at these boundaries:

- msgspec decode/encode and unknown-field handling;
- single and batch JSON/JSONL combinations, opaque and duplicate `user_data` values,
  input/result correlation, streaming and out-of-order completion;
- independently scheduled batch requests, including a later GET completing while an
  earlier same-target state-changing request is still in flight;
- atomic `run` and `validate` file output, including refusal to clobber without
  `--overwrite`, a destination created during execution, preservation of an existing
  file until publication, partial request failures, graceful cancellation, and
  explicit write or publication failures;
- on Unix, staged and published result files have no group or other permissions,
  including when replacing a previously broader destination; permission failures
  prevent publication;
- file input and output referring to the same file are refused even with
  `--overwrite`, including symbolic and hard-link aliases and a destination changed
  to the input file before publication;
- output serialization or write failure, including a broken pipe, stops input and
  cancels unfinished work without publishing an incomplete file or waiting for
  further result consumption; already-sent operations may have unknown outcomes;
- the single public execution method with individual, iterable, and async-stream
  inputs, streamed results, progress snapshots, and cancellation;
- execution and validation jobs start without result iteration; cover an execution
  sending a state-changing request before consumption, bounded output backpressure,
  and cancellation or closure without consuming results;
- concurrent result consumers are rejected; closing an iterator permits a later
  consumer to resume undelivered results without replay or job closure;
- validation with the same input forms and streamed per-request results, without
  executing submitted ESI operations, including first-use schema initialization,
  mixed valid and invalid batches, malformed JSONL recovery, output shapes, and
  nonzero CLI exit for invalid requests;
- submitted request copies, null unavailable metadata, partial batch failures, and
  independent rate-limit buckets alongside cache hits;
- structured errors, malformed JSONL records followed by valid input, and malformed
  whole-document JSON with nonzero exit;
- JSON ESI error details, including JSON null and nested data, are available in
  `server_error` after known-token and authorization-field redaction; non-JSON
  response bodies are not exposed, redacted-key collisions produce a warning, and
  status classification remains independent of body parsing;
- duplicate JSON keys at the top level, in nested bodies, and in authorization
  headers produce an invalid record with no raw input or secrets; other records in
  valid JSON arrays and JSONL continue for execution and validation;
- optional normal-output warnings for execution and validation, omission when empty,
  secret-free details, and CLI warning output on stderr in quiet mode;
- JSON document or input-source failure after accepted work, including preservation
  of completed results, cancellation of unfinished work, and an invocation-level
  error;
- invocation-level job failures expose a structured error without draining the stream
  and raise a typed job exception after completed and cancelled results; the CLI
  finalizes publishable output and exits nonzero, while individual request failures
  remain result records;
- blank and whitespace-only JSONL records, a normal final newline, and subsequent
  valid records for both execution and validation;
- schema operation lookup and per-request compatibility-date selection, including
  omitted, null, latest, valid and unavailable dates, mixed-schema batches, stable
  pagination and retries, response compatibility dates differing from the requested
  date, and cache isolation by resolved date;
- request validation with every schema parameter location;
- unknown request-envelope and authorization fields produce validation failures
  while remaining in the submitted request copy; request-body fields follow the
  selected ESI schema instead;
- schema-defined boolean and array query parameters, their OpenAPI serialization,
  and matching deterministic cache keys that retain repeated values and their order;
- omitted and null request bodies, required body errors, and schema validation of
  supplied JSON arrays and objects;
- case-insensitive schema-validated request headers, including referenced parameters,
  conflicting duplicate names, rejection of runtime-managed headers, and redaction of
  all supplied `Authorization` case variants from results and diagnostics, including
  otherwise invalid records;
- default and host-augmented ESI User-Agent headers for requests and schema fetches,
  including rejection of invalid host header values;
- redirect responses for ESI operations and schema or metadata fetches fail without
  sending a follow-up request, including authenticated and cross-origin cases;
  applicable rate accounting and 304 revalidation remain intact;
- nested host identification passed to the refactored eve-auth API when supported,
  without replacing eve-auth's own identity;
- selected-schema language and tenant defaults, explicit overrides, and cache-key
  separation by effective header values;
- authorization requirement and token purge;
- nested authorization identity with both credential name and character ID, missing
  fields, rejection on public operations, requirement on protected operations, and
  token exclusion from submitted requests and results;
- fresh authorized cache hits require a locally present credential and character;
  cover removed authorization, authentication storage failure, and hits that need
  neither token refresh nor an ESI request;
- a still-fresh authorized entry can be reused after revocation and reauthorization
  of the same client and character, even if the scope grant changed;
- settings propagation through CLI and embedded API, including auth-manager settings;
- one shared settings-to-service construction path for CLI and embedded use, including
  nested auth settings and replaceable protocol backends;
- facade-lifetime settings snapshots across configuration edits, resets, environment
  changes, and mutations of supplied settings; newly constructed facades use newly
  resolved values without freezing schema refresh or authentication state;
- checked CLI settings lookup for missing context, missing or invalid settings, and
  preservation of eve-auth's context entry;
- settings resolution without directory creation, explicit service and standalone
  logging initialization, and actionable storage initialization failures;
- application-directory precedence across the explicit argument, process environment,
  current-directory env files, and platform default; no process-environment mutation;
- env-file variable references remain literal rather than interpolating values from
  the process environment or another env-file entry;
- explicitly empty or whitespace-only application-directory values in each source
  fail without falling back or initializing files in the current directory;
- relative application directories are resolved once to an absolute path, including
  for explicitly supplied settings, and remain stable if the working directory
  later changes;
- valid and invalid TOML scheduler limits and logging verbosity, omitted and unknown
  fields, case-insensitive logging levels, and no host logging reconfiguration in
  embedded use;
- version output for eve-link and nested pfmsoft apps without settings or secrets,
  and startup logging that excludes non-allowlisted settings;
- commented default configuration creation for the CLI and library default path,
  no creation for explicit embedded settings, agreement with validated defaults,
  preservation of an existing file, and explicit configuration read, validation,
  and creation failures;
- concurrent configuration initialization atomically publishes a complete template
  without overwriting the winner; an existing competing file is read and validated,
  including when it is invalid;
- configuration setup before first use and confirmed, backed-up factory reset of
  malformed or edited configuration without modifying nested app configuration,
  caches, credentials, schemas, or other state; backup failure prevents replacement,
  backup names follow the snippet's UTC timestamp convention, timestamp collisions
  do not overwrite backups, and `--force` skips confirmation but not backup;
- simultaneous resets coordinate, and a detected edit or removal after backup aborts
  replacement and retains the backup, including with `--force`;
- integration with the refactored eve-auth configuration lifecycle, including
  parent-selected nested paths and initialization by eve-auth itself;
- runtime URL construction and deterministic string cache keys, including distinct
  credential IDs when a name is reused for a different client and distinct character
  IDs under the same credential;
- configurable in-flight and paced request-start limits, including page requests,
  retries, cache hits, independent instances, and shared schema-defined bucket
  restrictions where the state directory is shared;
- schema and metadata fetches share the facade's concurrency and start-rate limits
  with ESI operations, including first-use initialization without a loaded schema;
- bounded streaming lookahead schedules already-read eligible work around blocked
  buckets, but does not consume unbounded input to reach later eligible requests;
- a waiting async input source does not block already-accepted work, and CLI streamed
  input waits without blocking the event loop; synchronous iterables follow the
  documented non-blocking contract;
- caller-owned input iterators are not explicitly closed by the job; cancellation
  settles in-progress reads, and CLI-opened input resources are closed;
- routes with no known bucket use scheduler limits and applicable known cooldowns
  without an invented fallback quota;
- valid response headers teach an unknown route's bucket to workers sharing the state
  cache; cover incomplete headers, schema conflicts, concurrent discovery, and the
  possibility of unaccounted requests sent before discovery;
- a route with conflicting schema and response group names reserves against each
  distinct group atomically, accounts for its requests conservatively in both,
  warns about the conflict, and keeps per-group observations separate;
- retire a conflicting group only after a fresh schema and a subsequent response
  using that snapshot agree, including older in-flight responses, pinned older
  snapshots, preserved reservations, and renewed conflicts;
- decoded JSON cache entries, including JSON null and combined paginated data,
  round trips, cache hits, and non-paginated 304 revalidation;
- competing cache writes and revalidations, including an old 304 arriving after a
  replacement, entry expiry or deletion while a fetch is in flight, version reuse
  prevention, and explicit transaction failures;
- cache rechecks after network admission waits, including another worker publishing
  a fresh complete paginated entry, local authorization checks, cleanup of
  outstanding pages, release of definitely unsent reservations, and permitted
  overlapping fetches;
- contention benchmarks for atomic publication of large paginated cache entries;
- bounded page scheduling and a representative large combined-result memory and
  serialization benchmark, without treating bounded scheduling as a bound on the
  size of an individual result;
- independent HTTP freshness and 30-day disk retention, including retention renewal
  after revalidation, expiry after unused retention, hits that do not extend it, and
  an ordinary miss after eviction or retention expiry even if freshness was longer;
- absent or malformed `Expires`, age-adjusted `max-age`, validator-only revalidation,
  missing freshness and validators, and derived or unavailable `expires_at`;
- valid `Expires` taking precedence when `max-age` would expire earlier, except
  for `no-cache`;
- `no-store` and `no-cache`, including a future `Expires`, absent validators, and
  304 responses that make a previously stored entry non-cacheable;
- a complete non-cacheable refresh removes only the old matching cache version and
  returns `not-cacheable`; cover `no-store`, unsupported `Vary`, 204, competing
  replacement, transaction failures, and the X-Pages page 1 policy;
- unsafe 2xx and 3xx responses invalidate all same-target URI cache variants, including
  for malformed success bodies and failed redirects; cover unrelated URIs, unknown
  outcomes, explicit invalidation failures, and a pre-invalidation fetch attempting
  publication after invalidation, including when its entry was initially absent;
- X-Pages cache-control decisions based on page 1 even when later pages specify
  `no-store` or `no-cache`;
- supported and unsupported `Vary`, multiple case-insensitive fields, `Vary: *`,
  effective 304 headers, `not-cacheable` status, and warning details without header
  values or tokens;
- no size-based HTTP-cache eviction, including after reopening an existing cache,
  while expired entries remain eligible for cleanup;
- selected diskcache-oxide version's behavior for a missing or cut-short large-value
  file, distinguishing backend-reported misses from explicitly surfaced errors;
- malformed or non-JSON responses where JSON is expected fail without being cached;
  valid bodyless 204 responses are not treated as malformed JSON;
- successful JSON containing fields or enum values absent from the cached response
  schema is preserved; a non-array X-Pages body fails without a partial result or
  cache publication;
- X-Pages discovery, scheduling, partial failure, and result grouping; missing or
  invalid page counts, cached page counts on hits, full stale refresh, and routes
  without X-Pages;
- zero X-Pages with an empty page-1 array succeeds and retains a zero page count on
  a cache hit; zero with nonempty data, negative counts, and invalid required page-1
  headers fail;
- X-Pages responses completing out of order are combined in page-number order,
  preserving within-page order and duplicates both initially and on a cache hit;
- explicitly unsupported identified pagination strategies without reporting partial
  results as complete, while ordinary non-paginated operations continue to work;
- useful failure messages after retry exhaustion, and no successful or cached
  aggregate from missing or inconsistent pages;
- X-Pages downloads started near page 1 expiry without a special pre-download wait,
  including a mismatch that triggers the bounded collection-restart policy;
- mismatch restarts after the configured backoff even if page 1 has not expired,
  ignoring other pages' expiry values;
- X-Pages mismatch retries restart the full collection without mixing attempts;
- per-page and collection-restart caps and the 100-event per-request budget,
  including page allowance resets on restart, independent batch requests,
  concurrent retries, and collections with more than 100 pages;
- retry delay ranges and longer server-provided waits, without real sleeps;
- `Retry-After` delay seconds and HTTP-dates, including zero and past dates without
  a fallback, malformed values, and preservation of longer active cooldowns;
- schema and metadata operations retry eligible GET failures at most twice per
  operation, including an unusable 304 within that budget; 420 and 429 fail without
  retry and required-artifact failure leaves the prior schema set intact;
- GET retries for 500, 502, 503, and 504, including non-JSON error bodies; no
  automatic retry for other 5xx statuses or potentially non-idempotent operations;
- 420 and 429 fail the affected request without retry, honor cooldowns for
  subsequent work, and do not block fresh cache hits or network requests outside
  their applicable cooldown scope;
- the first 420 and first 429 per job produce diagnostic warnings; repeated
  occurrences are counted in the summary with affected operations or known buckets
  and cumulative wait, without suppressing individual errors or required cooldown
  warnings;
- recognized Monolith 520 throttling fails without retry and uses a valid reported
  duration, including documented labels, tick conversion, and untrusted or malformed
  error fields; its cooldown covers the same route and character across credentials
  and dates, while other routes and characters continue. Cover the one-minute
  fallback and warning for an unavailable duration and the route-wide fallback for
  an unavailable character. Other 520 responses follow the generic 5xx policy;
- a 429 with valid `Retry-After` pauses all applicable conflicting groups for the
  affected identity across shared-cache workers, including a group learned from the
  response; independently scoped identities remain eligible;
- an otherwise unidentified 429 with a valid `Retry-After` pauses only its
  method and route template across shared-cache workers, while other routes proceed;
- a valid 420 reset pauses new ESI sends across workers sharing the state cache,
  including different routes and credentials, while preserving cache hits and
  already-sent requests;
- a 420 without a valid reset fails the affected request with an explicit error
  but does not create a guessed or indefinite cooldown; subsequent requests still
  respect independently known cooldowns;
- persistent rate-limit reservations and cooldowns across processes and restarts
  using the same compatible cache, including UTC deadlines, concurrent updates,
  expired state, and storage failure; benchmark realistic bucket sizes and update
  contention;
- lower valid server-reported remaining capacity restricts admission for the
  applicable window, including headroom, uncertain in-flight and subsequent work,
  out-of-order observations, expiration, and shared-state restart;
- unauthenticated requests in the same rate-limit group share one conservative
  bucket across workers using the same compatible state cache, even with different
  egress IPs; separate caches do not coordinate;
- schema compatibility-date comparisons and shared-bucket handling when rate-limit
  metadata is missing, changes, or conflicts;
- auth token acquisition with a 600-second minimum, reacquisition below one minute,
  rejection-triggered reacquisition with `min_seconds=-1` including unchanged-token
  cases, per-identity coordination and reuse of a concurrently replaced token, one
  authenticated GET retry on 401 only with a different token, including a missing
  `WWW-Authenticate` header, no authentication retry for 403 or public requests,
  retry budget exhaustion, long-running batches, expiry checks around waits, and
  explicit propagation of refresh errors;
- discovery of added or removed compatibility dates, full-set refresh, unchanged
  schemas, incomplete refreshes, subsequent retry of a pending date-set change,
  staged manual replacement, changelog failures, retention of the prior set on
  failure, and preservation of existing bucket state;
- an empty advertised date set fails initialization or refresh without publishing an
  empty set or advancing the successful-check timestamp; an existing set is retained
  with an explicit stale-data report;
- removed dates are unavailable to new requests after publication, while requests
  already pinned to a removed date retain their snapshot and report ESI rejection;
- atomic schema-set publication and concurrent refreshes, with active requests
  retaining their original schema snapshots across pages and retries while shared
  rate-limit constraints update conservatively;
- batch-wide latest-date and schema-snapshot pinning during refresh, including
  streaming inputs, both execution and validation, and explicit-date requests;
- first-use schema initialization for run, validation, schema listing, documentation,
  export, and changelog display; no installation-time fetch; missing known-valid
  schemas; explicit initialization errors; and no repeated automatic date checks on
  initialized workflows;
- concurrent first-use workflows on one facade share initialization; cancelling one
  waiter leaves another unaffected, failures reach affected workflows, and a later
  attempt can retry;
- the last initialization waiter leaving cancels remaining downloads and prevents
  partial publication; a new waiter during cleanup starts a fresh attempt after it
  finishes, with in-flight reservations and blocking work handled safely;
- manual schema checks and refreshes; CLI date-check warnings just below, at, and
  above one week, plus missing and failed checks;
- conservative handling of conflicting bucket limits and windows, reuse and extended
  retention of existing records after a window change, and continued operation using
  retained records and server feedback when earlier history has expired;
- reservation and reconciliation of response-dependent token costs, uncertain
  interrupted requests, missing or invalid headers, out-of-order observations, and cache
  hits without reservations;
- 60-second total HTTP attempt deadlines, including slow response bodies and
  restart-safe reservation deadlines, excluding scheduler and retry waits; a slow
  final reservation write consumes the attempt deadline and an expired attempt is
  not sent;
- the 5% bucket capacity margin, including integer boundaries and requests that
  cannot fit within usable capacity;
- cancellation of outstanding pages after an X-Pages failure without cancelling
  independent requests in the batch;
- cancellation of execution and validation jobs with completed, pending, in-flight,
  and unread inputs; unknown state-changing outcomes, retained rate reservations,
  bounded buffering, cleanup when the result consumer stops reading, async context
  exit, and independence of other jobs sharing the facade;
- uncertain state-changing outcomes have a structured flag on cancellation, timeout,
  connection loss, and uncertain HTTP failures; definitely unsent requests omit it,
  and received status is retained when later local processing fails;
- invocation-level or cleanup failure during cancellation leaves the job failed with
  its error visible while preserving available cancellation records; Ctrl-C reports
  the failure and still exits 130;
- facade closure cancels and cleans up active jobs before closing owned resources,
  rejects new jobs, preserves undelivered results in open jobs, and does not affect
  jobs on another facade;
- concurrent jobs share their facade's event loop; attempts to use that facade from
  another loop fail explicitly, while separate facades can use compatible caches;
- caller-supplied backend instances remain open after facade closure and can be
  shared with another facade; facade-created resources are closed after its work
  finishes;
- CLI interruption with completed and cancelled results, a closed writable JSON
  array, valid JSONL records, and exit status 130;
- default `http_status`, including 204 versus JSON null, and first-page status,
  `received_at`, and `expires_at` on paginated results, cache hits, and revalidation;
- default `cache_status` for hits, misses, revalidation, refreshes, and non-cacheable
  responses including 204; cache write failures are
  explicit errors;
- detailed elapsed-time serialization and timing semantics for single, paginated, and
  cache-hit results; CLI and API detail selection independently of logging; paginated
  page counts, including cache hits; and single-response header output without secrets;
- performance log counts and timing, storage errors, and token redaction;
- standard and unexpected ESI HTTP status handling;
- conservative fallback and warning for suspected Monolith limits without usable
  cooldown headers;
- cache hit/miss/expiry/concurrency/outage behavior;
- transport protocol replacement with fake backends;
- blocked synchronous storage or authentication work does not stall the event loop;
  offloaded work is bounded, transactions stay on one thread, and cancellation waits
  for started calls and reports their failures without publishing cancelled partial
  collections;
- progress snapshots, unknown totals, slow or absent consumers, final snapshot
  availability, job state versus individual failures, unread input on cancellation,
  embedded progress consumption, Rich stderr isolation, quiet mode, and cancellation;
- progress counts distinguish cancelled requests from execution failures and invalid
  validations, while including all finished requests in completed;
- JSON/JSONL stdout remains valid and unstyled with terminal stderr and active Rich
  progress, including piped stdout; redirected stderr has no live bar, and quiet
  mode does not suppress errors or warnings;
- CLI stdin/stdout/file behavior and exit codes;
- omitted `--from` and `--to` use stdin and stdout respectively; explicit `-`
  selects the same streams, including the stdin input-format requirement;
- application-directory overrides, input extension detection and explicit format
  overrides, required input formats for stdin and unknown extensions, independent
  output-format overrides and destination-extension inference, JSON stdout by
  default, required output formats for unknown extensions, JSON indentation, compact
  JSONL, single/all raw/dereferenced/both schema export, generated filenames, stdout
  restricted to exactly one schema, cached and missing schema changelogs after
  initialization, schema changelog refresh, and schema documentation output;
- auth-manager adapter behavior;
- sample request and schema report generation.

Mock external HTTP, authentication, disk cache, and network behavior in maintained
tests. Use local fixtures for ESI schema metadata and response headers. Live tests
should be opt-in and must not be part of the default test suite.

## Acceptance Criteria

The rewrite is complete when:

- all application workflows execute through public API code;
- no maintained CLI module contains validation, pagination, authentication, scheduling,
  or request transformation logic;
- public models use msgspec; eve-link settings use python-dotenv and typed TOML
  decoding rather than a direct pydantic-settings dependency;
- CLI and library default-configuration initialization creates a commented default
  `config.toml` when missing without overwriting existing configuration; explicitly
  supplied settings do not trigger creation, and settings resolution remains
  side-effect free;
- configuration setup is available before first use, and each app's factory reset
  requires confirmation and saves a backup before restoring only its configuration,
  without modifying caches or other application state;
- HTTP response caching uses diskcache-oxide and typed cached responses;
- detected local storage failures are explicitly reported with actionable errors,
  including cache read/write, schema, rate-limit, and authentication storage
  failures; accept backend-reported misses for missing or cut-short large-value
  files as documented above;
- stale non-paginated cache entries can be revalidated with ETag and Last-Modified,
  and valid 304 responses return the prior body rather than an empty or failed
  response; stale X-Pages entries require a complete download;
- cache keys are deterministic strings and never contain access tokens;
- X-Pages pagination is schema-selected and covered by tests;
- missing or invalid effective `X-Pages` values fail requests for routes using that
  pagination strategy, without affecting routes that do not use it;
- one fresh X-Pages cache hit returns the full combined result without HTTP requests;
  incomplete refreshes never replace a complete cached result;
- default successful response metadata includes `http_status` and `cache_status`;
- successful 204 responses return `data: null` and are not cached;
- detailed response metadata includes elapsed time in a documented JSON-friendly
  format;
- request and batch performance are visible in logs without leaking sensitive data;
- missing, invalid, or mismatched X-Pages `Last-Modified` values do not produce a
  successful or newly cached complete result;
- rate-limit behavior is derived from schema/response metadata and server errors are
  preserved;
- local rate-limit state and cooldowns survive invocations and coordinate processes
  sharing the same compatible cache, subject to the documented format-change risk;
- every valid compatibility-date schema is cached and an advertised date-set change
  triggers refresh of the complete valid set;
- each request can select the latest available schema or an exact compatibility date,
  including independently within a batch;
- users can manually check dates and refresh schemas; the CLI reports when the last
  successful date check is more than one week old;
- public progress and cancellation are available to embedded applications;
- standalone and embedded execution use the same request workflows;
- standalone and embedded callers can configure those workflows through a typed
  settings object;
- one execution interface handles single and batch requests; JSON and JSONL are
  independently selectable for CLI input and output;
- results preserve submitted requests and input indexes; independent requests continue
  when others fail or are rate-limited, and partial CLI failure exits nonzero;
- optional `user_data` is preserved without affecting execution or cache keys;
- eve-link no longer declares `pfmsoft-api-request` or `pfmsoft-eve-snippets` as runtime
  dependencies;
- the CLI can run without exposing access tokens in normal or debug output;
- maintained documentation reflects the actual public API and CLI;
- tests, Ruff, formatting, packaging, and documentation builds pass.

## First Implementation Slice

The first implementation slice should establish the architectural boundaries before
request-builder or full CLI migration:

1. Add final public names and settings decisions.
2. Introduce msgspec models for one request and one response.
3. Introduce HTTP, cache, and auth protocols.
4. Add diskcache-oxide storage for one typed cached response.
5. Implement one public single-request workflow against one public fixture.
6. Implement X-Pages for that workflow.
7. Add progress snapshots and one fake transport for tests.
8. Wrap the agreed rewrite `eve-link run` interface around that workflow.

Do not move generated request builders or every CLI utility until the core execution
workflow and protocol boundaries are proven.
