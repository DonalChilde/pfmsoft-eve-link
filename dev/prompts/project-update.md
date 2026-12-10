# Project Update

This rewrite is part of a coordinated rewrite pass over the pfmsoft family of apps.
It replaces eve-link's current implementation and public interfaces rather than
preserving the 0.x API.

The rewrite must preserve the useful behavior of eve-link while removing the
temporary boundaries and implementation choices introduced while the package was
being developed:

- no compatibility shims or public API compatibility requirements;
- `msgspec.Struct` and `msgspec` codecs for application models and JSON;
- `pydantic-settings` for settings only;
- retain settings-object propagation for both standalone and embedded use;
- an HTTP subsystem owned by eve-link, behind a protocol boundary;
- `diskcache-oxide` for local HTTP caching;
- page and rate-limit behavior derived from ESI schema metadata;
- public API code that owns all application behavior;
- a thin Typer CLI that only handles input, output, formatting, and process exit;
- the dev branch of `pfmsoft-eve-auth-manager`;
- copied eve-snippets helpers, with eve-snippets removed as a runtime dependency;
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
- Replacing pydantic-settings during this rewrite.
- Changing the active authentication product in place of the coordinated family
  rewrite.

## Current Capability Inventory

This inventory is the starting point for the rewrite; it does not imply that every
current interface will be retained.

### Public API

The current package exports [src/pfmsoft/eve_link/__init__.py](../../../src/pfmsoft/eve_link/__init__.py):

- `EsiLink` for async request execution;
- `SimpleRequests` for one-off or short-lived request execution;
- `EsiRequest`, `EsiRequestGroup`, `EsiResponse`, `EsiResponseGroup`,
  `FailedEsiResponse`, and `EsiSchema`;
- `EsiLinkSettings` and `get_settings`;
- `SchemaCacheManager`.

The CLI resolves an `EsiLinkSettings` object at startup and places it and nested
dependency settings in the Typer context. `SimpleRequests` accepts the settings object
and uses it to construct the request executor and schema cache manager.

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
[src/pfmsoft/eve_link/esi_link.py](../../../src/pfmsoft/eve_link/esi_link.py),
[src/pfmsoft/eve_link/esi_request/models.py](../../../src/pfmsoft/eve_link/esi_request/models.py),
[src/pfmsoft/eve_link/esi_request/runtime_builder.py](../../../src/pfmsoft/eve_link/esi_request/runtime_builder.py),
and [src/pfmsoft/eve_link/esi_request/validate.py](../../../src/pfmsoft/eve_link/esi_request/validate.py).

### CLI

The installed `eve-link` command is registered in
[pyproject.toml](../../../pyproject.toml). The current command groups are:

- `eve-link version`;
- `eve-link auth-manager ...`, supplied by pfmsoft-eve-auth-manager;
- request commands:
  - `eve-link run`;
  - `eve-link run-group`;
  - `eve-link validate`;
  - `eve-link samples`;
  - `eve-link uuid`;
- schema commands:
  - `eve-link schema cache list`;
  - `eve-link schema cache update`;
  - `eve-link schema cache clear`;
  - `eve-link schema cache doc`;
  - `eve-link schema util fetch`;
  - `eve-link schema util fetch-dates`;
  - `eve-link schema util fetch-changelog`;
  - `eve-link schema util generate-doc`;
  - `eve-link schema util generate-request-builders`.

Current CLI behavior includes JSON and stdin/stdout handling, `--to` and `--from`
file options, optional Rich or plain JSON output, schema file or compatibility-date
selection, indentation and overwrite controls, request UUID generation, sample
exports, validation-only execution, schema cache reports, and Markdown schema output.

### Current request and response shapes

The current single-request JSON is an `EsiRequest`. `operation_id` is required;
`request_id` is generated when omitted. Other fields include `name`, `description`,
path/query/header parameters, `request_body`, `auth_character_id`, and
`auth_credential_id`. For example:

```json
{
  "operation_id": "GetMarketsRegionIdHistory",
  "path_parameters": {"region_id": 10000002},
  "query_parameters": {"type_id": 34}
}
```

`run-group` instead accepts an `EsiRequestGroup` with optional `name` and
`description`, and a `requests` object keyed by UUID. The key must match the request's
`request_id` for response correlation:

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

The library returns `EsiResponse` or `FailedEsiResponse`, each containing the
original `esi_request`, an `esi_runtime_request`, and a backend response or failure.
An `EsiResponseGroup` contains separate `successful_responses` and `failed_responses`
objects keyed by request UUID, plus the group's name and description. The normal
single-request CLI output is only the successful response data; `--debug` emits the
full response. Group CLI output emits the full response group. See
[models.py](../../../src/pfmsoft/eve_link/esi_request/models.py) and
[run.py](../../../src/pfmsoft/eve_link/cli/request/run.py).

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
date fixed throughout a logical request, including its pages and retries.

An invalid date or unavailable explicit schema is a request error; do not silently
substitute the latest schema. Preserve the submitted field unchanged in the copied
request in the result, including whether it was omitted, `null`, or `"latest"`.

Each request has an optional user-supplied string field named `user_data`. It is opaque
user data: it can be a name, a UUID string, or a string containing JSON. Eve-link does
not parse it or use it for validation,
authentication, scheduling, deduplication, or cache keys. It need not be unique, is
not generated by eve-link, and is preserved unchanged when the request is included in
the result. Users should not put secrets in it because results may be printed or saved.

Illustrative single-request JSON (other parameter, body, and authorization field
names remain to be finalized):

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
available. For malformed JSONL, emit an error record with its input index and
`request: null`, then continue processing other records. For malformed JSON input as
a whole document, report an invocation error and exit nonzero. If output has already
been streamed before malformed input is detected, previously emitted records cannot
be retracted; do not report the invocation as successful.

The index is zero-based in input order, regardless of completion order. Copy the
submitted request rather than the normalized request, preserving its supplied fields
and `user_data` without adding defaults. Do not include runtime tokens. A paginated
request produces one combined result, not a result per page.
Successful responses include `http_status`, `received_at`, `expires_at`, and
`cache_status` by default. A successful bodyless 204 has `data: null`; preserve
ordinary JSON values, including JSON `null` and empty arrays, unchanged. The HTTP
status distinguishes a 204 with no body from a 200 containing JSON `null`.

Report the effective successful response status rather than 304 for a revalidated
cache entry. For a paginated response, the status and both timestamps come from the
first page, including its updated metadata after revalidation; a cache hit retains
that page's recorded values. Use `null` for unavailable metadata, such as a missing
`expires_at`.
`cache_status` describes the overall result:

- `hit`: served entirely from a fresh cache entry.
- `miss`: fetched without a usable cache entry.
- `revalidated`: cached data confirmed unchanged and cache metadata updated.
- `refreshed`: cached data changed; a complete result was downloaded and the cache
  updated.
- `bypass`: caching was intentionally disabled.
- `not-cacheable`: caching is enabled, but the request or response is ineligible for
  caching under the applicable rules.

Do not cache 204 responses. If caching is intentionally disabled, report `bypass`
rather than `not-cacheable`. Neither status represents a storage failure.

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
a successful result's cache status. Storage failures are not `bypass` or cache misses.
JSONL output emits one compact result record per line as requests finish; output can
be out of order. Progress goes to stderr, not the JSON/JSONL response stream.

Detailed output retains the same envelope and adds a `details` object with:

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

### Known Gaps

The following areas are incomplete or unsafe in the current implementation and should
be addressed as part of the rewrite, as budget allows:

- the HTTP/cache implementation is coupled to `pfmsoft-api-request`;
- request and response models mix Pydantic-oriented serialization with application
  dataclasses;
- several runtime and CLI paths depend on `pfmsoft-eve-snippets`;
- pagination behavior is centralized but not yet sufficiently model-driven for future
  ESI pagination schemes;
- rate-limit handling relies on generic configuration rather than complete
  schema-derived behavior;
- the CLI currently contains meaningful control flow and output behavior that should
  move to the public API;
- response/debug output can expose sensitive authorization state and needs an explicit
  security boundary;
- cache key and cached response types need a stable, typed, string-keyed design;
- progress reporting and cancellation behavior are limited;
- `market history` and other cache-miss workloads need burst-oriented scheduling;
- the documented state of caching and rate limiting is incomplete.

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
Keep `pydantic-settings` for environment and `.env` loading; changes to field names
or the object shape may be made as part of the breaking rewrite.

The CLI must continue to provide the auth-manager settings expected by the selected
auth-manager version. Replace the removed api-request dependency's nested settings
with eve-link-owned configuration as needed.

**Opportunities for review, not approved changes:**

- `get_settings()` currently creates directories while resolving settings. Consider
  separating resolution from filesystem initialization so embedded callers can
  inspect configuration without side effects.
- `SimpleRequests.esi_link_factory()` and `EsiLink.from_settings()` both extract
  constructor arguments from the same settings. Consider consolidating this mapping
  to avoid divergence.
- The CLI context helper uses an unchecked cast for its settings lookup. Consider a
  checked lookup with a clear error for a missing or incorrect context value, while
  preserving the auth-manager's context requirements.
- Only `application_directory` is currently exposed through the local
  `pydantic-settings` model; rate limits and derived paths are set elsewhere. Review
  which values should be configurable and document precedence and validation.
- The CLI logs `asdict(settings)` at startup and displays settings in `version`.
  Review both paths for sensitive values as auth and settings evolve; redact secrets
  rather than relying on the current object shape.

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

### 3. Disk cache

Use `diskcache-oxide` as the default HTTP response cache:

- open one local cache handle per process, share it across threads, and use the same
  local cache directory to share entries across processes;
- use `durable=False` so storage failures are not silently converted into misses or
  dropped writes;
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

All local storage failures, including HTTP cache, schema files, rate-limit state,
authentication storage, and application-managed files, must fail explicitly with an
actionable error identifying the operation, location where applicable, and cause.
Report errors through the public API and CLI, not logs alone. An HTTP response that
cannot be written to an enabled cache does not make the affected request successful.
Continue independent work only when it does not depend on the failed storage.
Ordinary cache misses, expiry, and intentional cache bypass are not storage failures.

Separate HTTP freshness from disk retention: a stale entry must remain retrievable
for conditional revalidation. `diskcache-oxide` hides entries after their storage TTL
expires, so do not use the HTTP freshness lifetime as the storage TTL. Store freshness
metadata in the entry and use a longer, bounded retention period; eviction or a
retention expiry is a cache miss. The retention duration remains a design decision.

The cache entry must retain ETag and Last-Modified values when supplied by ESI so an
expired entry can be revalidated with conditional HTTP headers. A 304 response must
merge only revalidation metadata into the existing entry; the public result should
return the complete prior body and preserve any response data semantics expected by
consumers.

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
  `CREDENTIALS_NAME:CHARACTER_ID` because eve-auth enforces unique credential names;
- ESI compatibility date;
- language;
- tenant or other schema-defined response-affecting headers.

Do not include volatile values such as access tokens or ad hoc timestamps in the key.
Use a tagged/prefix-based key shape so cache inspection and invalidation remain
predictable.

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
Pydantic-internal magic. Serialization must never include access tokens. Treat
authorization data as write-only runtime state and replace or omit it before response
objects cross a public or disk boundary.

Pydantic remains limited to pydantic-settings configuration during this rewrite.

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
a new compatibility date is discovered, fetch its schema and refresh the cached
schemas for all other valid dates to pick up backported rate-limit changes. Respect
ESI cache headers and use conditional requests where appropriate; if a refresh cannot
yet be performed, report that it is pending rather than claiming the set is current.
Publish a coherent refreshed set only after every required schema has been refreshed
successfully. Report fetch or storage failures explicitly.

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
- construct all page requests deterministically;
- validate page query behavior before scheduling;
- keep page-number values out of user-provided query parameters;
- return one successful logical response only when every required page succeeds and
  has a valid `Last-Modified` value consistent with the other pages;
- Treat missing pages or inconsistent `Last-Modified` values as a failed collection
  attempt, not a partial success. Retry eligible failures within the job's retry
  budget; if attempts are exhausted, fail the logical request with a useful error.
- Once the logical request is known to have failed, cancel its outstanding page
  requests and do not schedule remaining pages. Clean up cancelled tasks; unrelated
  logical requests in the batch should continue where possible.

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

#### Caching X-Pages results

- Cache the complete combined result under one logical request key, excluding the
  internally generated `page` parameter. A fresh hit retrieves the complete result
  with one cache lookup and no network requests.
- Publish a combined entry only after all required pages succeed. A failed, cancelled,
  or incomplete fetch must not replace a complete cached entry or be cached as a
  complete result; return the failure according to the public result policy.
- Preserve page order and enough per-page data and metadata inside the combined entry
  to revalidate safely, including decoded page data, page boundaries, validators,
  freshness information, and page-count metadata where available. Do not treat one
  page's ETag as a validator for the whole collection.
- Consider the combined entry fresh only while every required page is fresh. On
  revalidation, apply a 304 only to the matching page, retaining that page's body and
  merging its headers. If a page's cached data is not confirmed unchanged, fetch the
  complete collection and replace the combined entry only after success. If a stale
  page has no validator, fetch it normally to determine whether a complete refresh is
  required. The public `expires_at` comes from page 1 and does not guarantee every
  other page remains fresh until then.
- Detect changes in page count from applicable response metadata. A 304 may retain a
  valid cached `X-Pages` value when the header is absent from the 304 itself. If an
  effective `X-Pages` value is missing or invalid, fail the logical request and report
  the affected page. If valid counts or pagination metadata are inconsistent, discard
  the candidate update and refetch the collection rather than publishing a potentially
  incomplete result. A failed revalidation is reported; it must not make an
  incomplete result appear successful.
- Compare each page's effective `Last-Modified` with page 1's, including cached headers
  merged with 304 headers during revalidation. The
  [ESI caching guidance](https://developers.eveonline.com/docs/services/esi/best-practices/#caching)
  says paginated pages should have the same `Last-Modified` value. A mismatch fails
  the collection attempt: cancel remaining pages, discard that attempt, and retry
  the complete collection within the job's retry budget. Never combine pages across
  mismatched attempts or publish a mismatched aggregate.
- Missing or invalid effective `Last-Modified` on any required page fails the
  logical request. Cancel outstanding pages, report the affected pages and reason,
  and do not publish or return a successful aggregate. A 304 may retain a valid cached
  value when the header is absent from the 304 itself. Equal values are a useful
  check, not proof of snapshot consistency.
- Replace the combined entry as one cache value only after a complete refresh. As with
  the initial multi-page fetch, page responses may represent different moments in time;
  do not claim snapshot consistency unless ESI provides it.
- Include actionable information in failure messages: identify missing or failed pages
  and relevant failure causes or HTTP status when available; for `Last-Modified`
  mismatches, identify the affected pages and values. Never expose authentication
  tokens.

#### Other pagination strategies: proposal, not yet decided

Choose caching behavior separately for each strategy after examining its schema and
ESI contract. Where the API explicitly requests a complete collection, an aggregate
entry may offer the same one-hit experience if traversal terminates and the result can
be safely cached. For cursor-based, streaming, or explicitly page-oriented access,
per-page caching may be more appropriate: preserve the cursor or continuation token
and its validity, and do not assume cached pages form a consistent snapshot.

Before approving each strategy, decide whether results are complete or partial, how
query parameters and continuation state affect keys, which validators and expiry apply,
and how to handle changed pages or interrupted traversal. If those properties are not
known, do not cache a complete aggregate. X-Pages is the only required initial
implementation; other strategies remain open for design.

The pagination protocol should allow future strategies, including endpoint-specific
schemes or response-body cursor schemes, to be selected by operation metadata. Do not
hard-code a single current endpoint into pagination code.

### 7. Rate limiting

Derive rate-limit groups and relevant response metadata from operation schema metadata
when available.

Respect and expose standard ESI rate-limit headers and schema-defined limits. Preserve
server error responses, including 420/429 and endpoint-specific errors. Do not attempt
to reproduce Monolith limits by guessing undocumented thresholds.

On 2026-12-10, the official
[ESI rate-limit documentation](https://developers.eveonline.com/docs/services/esi/rate-limiting/#monolith-rate-limits)
documented a market-history Monolith limit of 100 requests per minute per source IP,
shared with other applications. It warned that Monolith limits can change without
notice. The `2026-11-19` schema did not provide an `x-rate-limit` extension for that
operation. The user reports achieving 600 market-history fetches per minute; this
observation is not a guaranteed limit or a controlled benchmark.

Treat documented Monolith figures as informative warnings, not authoritative fixed
quotas or automatic hard caps. Do not substitute the observed 600 per minute as a
new assumed limit. Continue to honor actual server responses and the existing 420/429
failure and cooldown policies.

Run independent requests asynchronously using configurable starting limits of 10
in-flight ESI requests and 600 ESI request starts per minute. Pace starts roughly
100 milliseconds apart rather than releasing a 600-request burst. These are local
scheduler defaults applied separately to each eve-link instance, not claims about
ESI's limits; schema-defined bucket constraints and cooldowns still apply. Count each
network request, including pages, revalidations, and retries; fresh cache hits do not
count.

Schedule other eligible buckets while one waits, and check fresh cache entries before
network admission. Avoid holding cache transactions while waiting or sending.
Benchmark throughput, latency, throttling, and storage contention before tuning
concurrency or changing cache type. Do not coordinate these two local scheduler
limits between instances or processes: concurrent applications can exceed either
limit in aggregate, and users must coordinate their downloads when needed. Document
this for standalone and embedded use. Applications fetching different ESI segments
may use different buckets, but actual bucket identity depends on ESI's group and
identity rules, not on application names or assumptions about segments. Persistent
schema-derived bucket coordination remains shared by instances using the same state
directory, as specified below.

Process independent requests that can still finish when another request is limited or
fails. A blocked rate-limit bucket must not unnecessarily block unrelated buckets or
fresh cache hits, while genuinely shared limits must still be respected. Check the
cache before scheduling network work where possible. Retrying or resubmitting a batch
can reuse successful cached GET results without sending those hits to ESI; never cache
failed or incomplete paginated results as successes. Retry limits and delay policy
remain separate decisions.

The HTTP subsystem should support:

- per-group or per-identity limiters;
- an initial conservative default only as a configurable fallback;
- concurrency and burst configuration;
- response-header observation;
- delay and retry scheduling;
- no automatic infinite retry;
- explicit errors or result events for exhausted limits;
- progress reporting for completed and failed requests.

The public API should report the selected policy and limiter state, where practical,
without requiring CLI consumers to understand transport internals.

#### Persistent rate-limit state

Use a separate local `diskcache-oxide.Cache` for rate-limit state so CLI invocations
and embedded applications using the same state directory coordinate across processes
and restarts:

- Open it directly with `durable=False` and `eviction_policy="none"`, not through a
  registry that can return `NullCache`. Store state separately from the rebuildable
  HTTP response cache, with explicit expiry after the relevant window or cooldown.
- Atomically reserve capacity before sending and update usage and cooldowns from ESI
  responses. Use short transactions; never await or perform network requests while
  holding a transaction. Account for requests already in flight and prevent an older,
  out-of-order response from shortening a newer cooldown.
- Track the schema-defined floating-window rate-limit group and applicable identity,
  using ESI's documented bucket scope rather than assuming that the HTTP cache's
  credential-name key is the rate-limit identity. Account conservatively for costs
  not known until responses arrive and for requests interrupted after sending.
- Persist applicable 429 `Retry-After`, 420 error-limit resets, and the one-minute
  suspected Monolith route cooldown. Store restart-safe UTC deadlines, relying on the
  stated system-clock assumption.
- On a state-store failure, explicitly report an actionable error and do not send
  network requests that depend on the unavailable state. A fresh HTTP cache hit can
  still be served if it does not depend on the failed store.
- Use local disk only. Coordination covers only processes sharing this state directory;
  other machines or applications may consume the same ESI limits. ESI responses remain
  authoritative and local accounting must not claim global knowledge.

For schema-defined floating-window buckets, use a persistent reservation ledger:

Store one record per real ESI bucket, keyed by its rate-limit group and applicable
ESI identity, without separating it by compatibility date. The record contains
timestamped usage costs, in-flight reservations with internal IDs and restart-safe
timeout deadlines, applicable limits, and relevant server observations. Store route
and error-limit cooldowns as separate records keyed by their actual scope. Use
diskcache-oxide-supported values and avoid storing access tokens.

Use short atomic transactions to check every applicable window and reserve capacity,
then reconcile the matching reservation after a response. Preserve records across
schema updates, extending their retention when a longer applicable window requires
it. Expiration must not remove a bucket record while it still contains relevant usage
or in-flight reservations. If a changed window extends beyond already expired history,
apply the retained history and server feedback as described below.

1. Before sending a network request, atomically reserve a conservative token cost in
   the applicable bucket. If capacity is insufficient, wait until reservations expire
   or the request is cancelled; never hold a transaction while waiting or sending.
2. After receiving a response, reconcile the reservation with the reported cost and
   applicable ESI headers. The current ESI documentation specifies 2 tokens for 2xx,
   1 for 3xx, 5 for most 4xx excluding 429, and 0 for 5xx. Keep costs and window
   behavior grounded in current ESI documentation and schema metadata, not an
   assumed fixed rate.
3. On 420 or 429, fail the affected job and atomically record the applicable cooldown
   for subsequent work. An older response must not shorten an existing cooldown.
4. If a request is interrupted after it may have been sent, conservatively retain its
   uncertain reservation until it expires. Do not assume ESI never received it.
5. Serve fresh HTTP cache hits without reserving tokens because they do not contact
   ESI.

Reserve 5% of each schema-defined bucket's maximum token capacity as unused headroom:
local reservations must not consume that margin. Account for integer token costs
conservatively, and report a configuration or policy error rather than waiting
forever if a request cannot fit within the usable capacity. This is a capacity margin,
not an additional time margin for uncertain reservations.

Use expiration and restart-safe UTC timestamps to preserve the applicable floating
window. No special recovery for system-clock adjustments is required.
Treat server headers as observations of server state: concurrent or external clients
can change the bucket. Apply these reconciliation rules:

- Reconcile a known response cost with the reservation using ESI's reported cost.
- On a timeout or interruption where a request may have been sent, retain the
  worst-case reservation until one full rate-limit window after the request timeout,
  plus 5 seconds. After a crash, use the stored timeout deadline as the starting point.
  This is conservative but cannot guarantee when ESI processed a delayed request.
- If headers are missing or invalid for a schema-known bucket, log the issue and retain
  conservative accounting rather than assuming capacity.
- For a suspected Monolith 429 without a usable cooldown, apply the one-minute
  affected-route fallback. Do not claim that missing headers prove the cause.
- If a 420 reset is missing or invalid, fail affected network work and report the
  missing information rather than guessing a cooldown.
- Never let an older observation increase available capacity or shorten a cooldown.

Test restart-safe timeout deadlines and benchmark realistic bucket sizes: updating a
single record rewrites its contents, so optimize the representation if measured
contention or storage costs make it necessary without weakening atomic coordination.

#### Compatibility-date investigation

Different ESI schema compatibility dates can describe different rate-limit metadata.
Maintain and refresh the complete valid schema set when a new compatibility date is
discovered, as described in the schema system above. Do not assume that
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
- For a suspected Monolith limit without usable cooldown headers, apply a one-minute
  fallback cooldown to the affected route. Clearly log the response status, operation,
  missing or invalid headers, and cooldown.
- For GET timeouts, connection failures, and selected transient 5xx responses, use
  bounded backoff; use jitter for transient server errors.
- Token refresh is the responsibility of eve-auth, not eve-link. When reacquiring
  after an applicable token rejection, request `min_seconds=1200` for now. The next
  eve-auth refactor is expected to support forced refresh with `min_seconds=-1`; do
  not assume the current implementation supports that sentinel.
- After an applicable token rejection on a GET, retry that HTTP request at most once
  for authentication, and only if eve-auth returns a different access token.
  If reacquisition fails, the token is unchanged, or the retry fails, report the error.
  This retry also consumes the normal page/request and logical-job retry budgets.
  Do not treat every authorization failure as an expired token or automatically retry
  non-idempotent operations.
- If a 304 cannot be paired with a usable cached body, retry once without conditional
  headers.
- Retry X-Pages `Last-Modified` mismatches by restarting the complete collection,
  subject to the budget and the ESI cache policy.
- Do not retry validation errors or missing permissions. Do not automatically retry
  potentially non-idempotent operations without a policy that accounts for ambiguous
  outcomes.
- Use a hybrid budget per logical job: at most two retries per page (or per
  non-paginated request), two complete collection restarts, and 100 total retry
  events. Count each individual retry as one event and each complete collection
  restart as one event, even though a restart may make many HTTP calls. Initial
  requests do not consume retry events. Enforce the total across concurrent page
  retries. When a job definitively fails, cancel its outstanding pages as described
  above.

Default retry delays:

- Timeouts, connection failures, and transient errors: randomize between 0.5 and
  1 second for the first retry and between 1 and 2 seconds for the second.
- X-Pages `Last-Modified` mismatches: randomize between 2 and 4 seconds before the
  first collection restart and between 4 and 8 seconds before the second.
- Unusable 304: retry immediately without conditional headers. An eligible retry
  after token reacquisition also requires no additional backoff.
- 420 and 429: do not retry the job; retain the applicable cooldown.

Honor any longer server-provided wait. A missing header alone does not prove a Monolith
limit; do not report the cause as certain. The fallback is a reactive delay, not an
inferred Monolith quota. Never retry indefinitely or guess undocumented limits.

#### Proposed visibility for 420 and 429

Treat these responses as signals to investigate rate-limit design, not as ordinary
retry events:

- Log a warning with the status, operation, cache key or URL, attempt number, and
  server-provided wait and rate-limit headers when available.
- Capture `X-Ratelimit-Group`, `X-Ratelimit-Limit`, `X-Ratelimit-Remaining`,
  `X-Ratelimit-Used`, `Retry-After`, and, for the error-limit scheme,
  `X-ESI-Error-Limit-Remain` and `X-ESI-Error-Limit-Reset` when present. Headers
  may be absent, including for Monolith limits; do not infer a bucket or limit.
- Include 420/429 counts, affected operations or buckets, and cumulative wait time
  in the batch summary. Keep bucket observations separate and timestamp them; a
  concurrent response is not necessarily the latest server-side state.
- Consider an early warning when a documented remaining budget is low. Thresholds
  and suppression or aggregation of repeated warnings need review.

### 8. Authentication

Keep authentication behind a protocol instead of importing auth-manager types deeply
into request and HTTP code.

At minimum define operations for:

- resolving an authorized character credential;
- obtaining a usable access token through eve-auth;
- reporting authentication configuration or authorization failures.

Integration with pfmsoft-eve-auth-manager should occur through adapters in eve-link.
Use the dev branch until the family rewrite is complete. Eve-auth owns token refresh;
eve-link must not implement it independently. Check the dev interface during
integration. Record any behavior needed from eve-auth but unavailable there separately
for its next refactor cycle, rather than assuming or implementing it in eve-link.

#### Eve-auth token reacquisition investigation

The eve-auth dev branch at commit `c3504ab6278bd6310a16ac692064ab596cde15e0`
exposes [`EveAuthManager.get_authorization_payload()`](https://github.com/DonalChilde/pfmsoft-eve-auth-manager/blob/c3504ab6278bd6310a16ac692064ab596cde15e0/src/pfmsoft/eve_auth_manager/service.py#L264)
by credential ID or name and character ID. It calls
[`refresh_character()`](https://github.com/DonalChilde/pfmsoft-eve-auth-manager/blob/c3504ab6278bd6310a16ac692064ab596cde15e0/src/pfmsoft/eve_auth_manager/sqlite/manager.py#L490),
whose default minimum remaining token lifetime is 300 seconds. The SQLite manager
refreshes and stores the token when its stored remaining lifetime is below that
threshold; otherwise it returns the existing token unchanged. Its
[tests](https://github.com/DonalChilde/pfmsoft-eve-auth-manager/blob/c3504ab6278bd6310a16ac692064ab596cde15e0/tests/pfmsoft/eve_auth_manager/test_sqlite_manager.py#L567)
cover both expired and locally fresh tokens.

For planning, tokens returned using the default `min_seconds` can be expected to have
at least 300 seconds of remaining life. For now, request `min_seconds=1200` when
reacquiring after an applicable rejection; this is expected to trigger a refresh in
most cases but is not a guarantee, because the current check uses
`expires_in < min_seconds`. A token with 1200 seconds or more remaining can be
returned unchanged. The current expiry check
does not implement a force-refresh sentinel; `min_seconds=-1` must not be used as a
forced refresh until eve-auth explicitly supports it. The lower-level refresh helper
does not itself provide the managed validation and storage workflow; eve-link must
not reimplement that workflow.

**Eve-auth next refactor cycle:** `min_seconds=-1` is expected to force refresh in the
managed API. Consider concurrent callers and a token that another caller has already
replaced, without logging token values. Not every authorization failure indicates an
expired token.

For each authorized identity in a batch, initially request a token from eve-auth with
`min_seconds=600` and keep its expiry in memory. Before each network request,
including pages and retries, check the expiry; reacquire through eve-auth when less
than one minute remains. Perform this check after any rate-limit or retry wait so a
long queue cannot leave the request using an expired token. This avoids an auth-manager
lookup for every page while allowing long-running batches to refresh when needed.

**Concurrent token replacement proposal, not yet decided:** keep the current token
and expiry together in per-identity in-memory state. Coordinate reacquisition for
concurrent requests so they can share the new token; each already-started HTTP request
keeps its own token snapshot. A replacement applies to subsequent sends and does not
by itself invalidate successful responses or cached data for the same identity.
On an applicable authentication rejection, reacquire through eve-auth and apply the
GET retry policy above. Never log or serialize token values.

Authorized cache keys must distinguish credentials and characters without containing
the access token. Runtime response objects must purge or omit access tokens before
public serialization and caching.

### 9. Progress reporting

Expose the latest in-memory progress snapshot for a batch rather than a stream of
individual page, cache, or wait events. Include total logical requests when known,
completed logical requests, failed requests, and elapsed time. Completed counts all
finished requests, including failures; failures are a subset of completed requests.
For streaming input with an unknown total, do not report a misleading percentage.

The CLI and embedded applications use the same public progress interface. For
example, a web server embedding eve-link can read snapshots while displaying an update
progress bar. A slow or absent consumer may miss intermediate states but must not
block execution or cause an unbounded queue to accumulate. The final snapshot remains
available after completion. Progress state is local to the running instance;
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

- One execution interface accepts single and batch requests; decide its command name
  and whether validation uses the same input forms.
- What success and failure results appear in JSON output?
- Does debug output include runtime metadata but never secrets?
- Is stdin/stdout the primary pipe contract?
- Are generated request builders a maintained product surface or tooling only?
- Are ESI schema Markdown reports and schema utilities expected to remain?
- Should CLI command names be nested by noun/verb or simplified?

## Proposed Public API Shape

The public facade will be named `EveLink`. The other names below are candidates for
planning and require review before implementation:

```text
EveLink
EveLinkSettings
EsiRequest
EsiResponse
EsiSchema
EsiSchemaCache
HttpTransportProtocol
HttpCacheProtocol
AuthProviderProtocol
RateLimitProtocol
ProgressReporterProtocol
PaginationStrategyProtocol
```

Possible public operations:

```text
resolve_schema(...)
validate_request(...)
execute_request(...)
execute_batch(...)
fetch_schema_updates(...)
list_schema_entries(...)
clear_schema_entries(...)
```

The remaining names should fit the pfmsoft family conventions and be chosen before
implementation.

## Diskcache-Oxide Planning Details

The HTTP cache should follow the diskcache-oxide usage model:

- open one cache handle per process and share it across threads;
- use `Cache` unless real multi-process benchmark evidence requires `FanoutCache`;
- set `durable=False` and configure decode-error handling to raise; never silently
  replace an unavailable cache with a `NullCache`;
- set a request-path timeout near 1 second;
- track HTTP freshness separately from a bounded disk retention `expire`, so stale
  entries remain available for 304 revalidation;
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
- `eve_link/settings.py` - pydantic-settings and runtime path resolution;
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

### Phase 0: Baseline and decisions

- [ ] Approve the clean-rewrite scope and public naming direction.
- [ ] Review the settings improvement opportunities and decide which to adopt.
- [ ] Document retained and removed CLI/API capabilities.
- [ ] Choose request, response, result, progress, and error names.
- [ ] Decide group versus batch terminology.
- [ ] Establish JSON and debug-output secrets policy.
- [ ] Capture current behavior and known bugs in maintained tests.
- [ ] Create benchmark fixtures for one-page, many-page, and cache-miss workloads.

### Phase 1: Core models and schema

- [ ] Add msgspec request, response, error, progress, and cache-entry models.
- [ ] Replace Pydantic data model usage except pydantic-settings.
- [ ] Implement strict JSON decode and encode boundaries.
- [ ] Rebuild typed schema operation indexes.
- [ ] Define schema-derived pagination and rate-limit metadata.
- [ ] Add compatibility-date and latest-schema public operations.
- [ ] Resolve each request's schema selector and retain its resolved date for the
  logical request, including pages, retries, and cache keys.
- [ ] Cache every valid schema and refresh the entire valid set when a new date is
  discovered, respecting ESI caching and reporting incomplete refreshes.
- [ ] Expose manual date checks and schema refreshes, and report stale or missing
  successful date checks in the CLI.
- [ ] Test valid and invalid request JSON, unknown fields, and missing operation metadata.

### Phase 2: HTTP and cache

- [ ] Define HTTP, cache, auth, and progress protocols.
- [ ] Implement the async HTTP transport.
- [ ] Implement diskcache-oxide cache storage and string cache keys.
- [ ] Add cache response `msgspec.Struct` serialization.
- [ ] Add cache hit/miss, expiry, and explicit timeout and storage-failure tests.
- [ ] Add 304 revalidation tests for ETag, Last-Modified, combined conditional headers,
  refreshed expiry metadata, and malformed or unusable 304 responses.
- [ ] Benchmark cache-miss and concurrent page execution.
- [ ] Add a cacheability policy for ESI GET operations.

### Phase 3: Execution workflows

- [ ] Implement public single-request execution.
- [ ] Implement public batch/group execution.
- [ ] Implement X-Pages pagination.
- [ ] Cache complete X-Pages results as one logical entry, including per-page
  revalidation metadata, and test fresh hits, 304/200 refresh, page-count changes,
  failures, and cancellation.
- [ ] Test `Last-Modified` agreement, mismatches, missing or invalid values, and
  mismatches after 304 revalidation.
- [ ] Integrate schema-derived rate-limit policy.
- [ ] Implement and test persistent, atomic local rate-limit state shared across
  CLI and API invocations, including cooldowns and explicit storage errors.
- [ ] Integrate eve-auth-manager dev adapter.
- [ ] Record any missing eve-auth behavior separately for its next refactor cycle.
- [ ] Implement cancellation and progress snapshots.
- [ ] Add performance and cache-failure logging with safe request identifiers.
- [ ] Normalize HTTP and backend failures into public result types.
- [ ] Remove application behavior from CLI modules.

### Phase 4: CLI and utilities

- [ ] Rewrite CLI command definitions as API adapters.
- [ ] Decide and implement final nested command names.
- [ ] Preserve useful stdin/stdout, file, plain, and quiet behavior.
- [ ] Centralize CLI output policy and render Rich progress only on terminal stderr.
- [ ] Rebuild schema cache commands on public cache API.
- [ ] Rebuild validation, samples, UUID, docs, and request-builder utilities.
- [ ] Add CLI tests for exit codes and output destinations.

### Phase 5: Documentation and release

- [ ] Replace maintained docs with final public API and CLI examples.
- [ ] Document cache keys, cache lifetime, pagination, and rate-limit behavior.
- [ ] Document authentication setup with the dev auth-manager branch.
- [ ] Add standalone and embedding examples.
- [ ] Remove `pfmsoft-api-request` and `pfmsoft-eve-snippets` dependencies.
- [ ] Update the changelog and project overview.
- [ ] Run full tests, lint, format, packaging, and documentation builds.

## Test Strategy

Maintain tests for behavior at these boundaries:

- msgspec decode/encode and unknown-field handling;
- single and batch JSON/JSONL combinations, opaque and duplicate `user_data` values,
  input/result correlation, streaming and out-of-order completion;
- submitted request copies, null unavailable metadata, partial batch failures, and
  independent rate-limit buckets alongside cache hits;
- structured errors, malformed JSONL records followed by valid input, and malformed
  whole-document JSON with nonzero exit;
- schema operation lookup and per-request compatibility-date selection, including
  omitted, null, latest, valid and unavailable dates, mixed-schema batches, stable
  pagination and retries, and cache isolation by resolved date;
- request validation with every schema parameter location;
- authorization requirement and token purge;
- settings propagation through CLI and embedded API, including auth-manager settings;
- runtime URL construction and deterministic string cache keys;
- configurable in-flight and paced request-start limits, including page requests,
  retries, cache hits, independent instances, and shared schema-defined bucket
  restrictions where the state directory is shared;
- decoded JSON cache entries, including JSON null and paginated page boundaries,
  round trips, cache hits, and 304 revalidation without changing response data;
- malformed or non-JSON responses where JSON is expected fail without being cached;
  valid bodyless 204 responses are not treated as malformed JSON;
- X-Pages discovery, scheduling, partial failure, and result grouping; missing or
  invalid page counts, cached counts retained after 304, and routes without X-Pages;
- useful failure messages after retry exhaustion, and no successful or cached
  aggregate from missing or inconsistent pages;
- X-Pages mismatch retries restart the full collection without mixing attempts;
- per-page and collection-restart caps and the shared 100-event budget, including
  concurrent retries and collections with more than 100 pages;
- retry delay ranges and longer server-provided waits, without real sleeps;
- 420 and 429 fail the affected job without retry, honor cooldowns for subsequent
  work, and do not unnecessarily block unrelated jobs or fresh cache hits;
- persistent rate-limit reservations and cooldowns across processes and restarts,
  including UTC deadlines, concurrent updates, expired state, and storage failure;
  benchmark realistic bucket sizes and update contention;
- schema compatibility-date comparisons and shared-bucket handling when rate-limit
  metadata is missing, changes, or conflicts;
- auth token acquisition with a 600-second minimum, reacquisition below one minute,
  rejection-triggered reacquisition with `min_seconds=1200` including unchanged-token
  cases, one GET retry only with a different token, retry budget exhaustion,
  long-running batches, expiry checks around waits, and explicit propagation of
  refresh errors;
- discovery of a new compatibility date, full-set refresh, unchanged schemas,
  incomplete refreshes, and preservation of existing bucket state;
- manual schema checks and refreshes; CLI date-check warnings just below, at, and
  above one week, plus missing and failed checks;
- conservative handling of conflicting bucket limits and windows, reuse and extended
  retention of existing records after a window change, and continued operation using
  retained records and server feedback when earlier history has expired;
- reservation and reconciliation of response-dependent token costs, uncertain
  interrupted requests, missing or invalid headers, out-of-order observations, and cache
  hits without reservations;
- the 5% bucket capacity margin, including integer boundaries and requests that
  cannot fit within usable capacity;
- cancellation of outstanding pages after an X-Pages failure without cancelling
  independent requests in the batch;
- default `http_status`, including 204 versus JSON null, and first-page status,
  `received_at`, and `expires_at` on paginated results, cache hits, and revalidation;
- default `cache_status` for hits, misses, revalidation, refreshes, and intentional
  bypasses, plus non-cacheable responses including 204; cache write failures are
  explicit errors;
- detailed elapsed-time serialization and timing semantics for single, paginated, and
  cache-hit results; paginated page counts, including cache hits; and single-response
  header output without secrets;
- performance log counts and timing, storage errors, and token redaction;
- standard and unexpected ESI HTTP status handling;
- conservative fallback and warning for suspected Monolith limits without usable
  cooldown headers;
- cache hit/miss/expiry/concurrency/outage behavior;
- transport protocol replacement with fake backends;
- progress snapshots, unknown totals, slow or absent consumers, final snapshot
  availability, embedded progress consumption, Rich stderr isolation, quiet mode,
  and cancellation;
- JSON/JSONL stdout remains valid and unstyled with terminal stderr and active Rich
  progress, including piped stdout; redirected stderr has no live bar, and quiet
  mode does not suppress errors or warnings;
- CLI stdin/stdout/file behavior and exit codes;
- auth-manager adapter behavior;
- request-builder and schema report generation.

Mock external HTTP, authentication, disk cache, and network behavior in maintained
tests. Use local fixtures for ESI schema metadata and response headers. Live tests
should be opt-in and must not be part of the default test suite.

## Acceptance Criteria

The rewrite is complete when:

- all application workflows execute through public API code;
- no maintained CLI module contains validation, pagination, authentication, scheduling,
  or request transformation logic;
- public models use msgspec and pydantic-settings is isolated to settings;
- HTTP response caching uses diskcache-oxide and typed cached responses;
- local storage failures are explicitly reported with actionable errors, including
  cache read/write, schema, rate-limit, and authentication storage failures;
- stale cache entries can be revalidated with ETag and Last-Modified, and valid 304
  responses return the prior body rather than an empty or failed response;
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
  sharing the state directory;
- every valid compatibility-date schema is cached and a newly discovered date triggers
  refresh of the complete valid set;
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
8. Wrap the existing `eve-link run` shape around that workflow.

Do not move generated request builders or every CLI utility until the core execution
workflow and protocol boundaries are proven.

## Open Questions

- Which old CLI commands should be kept as stable final commands?
