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
    "operation_id": "GetMarketsRegionIdHistory",
    "path_parameters": {"region_id": 10000002},
    "query_parameters": {"type_id": 34}
  },
  {
    "user_data": "{\"item\":\"pyerite\",\"source\":\"example\"}",
    "operation_id": "GetMarketsRegionIdHistory",
    "path_parameters": {"region_id": 10000002},
    "query_parameters": {"type_id": 35}
  }
]
```

The equivalent JSONL input has one complete request object on each line:

```jsonl
{"user_data":"tritanium-history","operation_id":"GetMarketsRegionIdHistory","path_parameters":{"region_id":10000002},"query_parameters":{"type_id":34}}
{"user_data":"{\"item\":\"pyerite\",\"source\":\"example\"}","operation_id":"GetMarketsRegionIdHistory","path_parameters":{"region_id":10000002},"query_parameters":{"type_id":35}}
```

**Proposed result envelope**, subject to approval: return one result record per
request, containing the submitted request, an input index to distinguish duplicates,
and either success data or an error. For example:

```json
{
  "input_index": 0,
  "request": {
    "user_data": "tritanium-history",
    "operation_id": "GetMarketsRegionIdHistory",
    "path_parameters": {"region_id": 10000002},
    "query_parameters": {"type_id": 34}
  },
  "result": {
    "status": "success",
    "data": [],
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

The recommended index is zero-based in input order, regardless of completion order.
The request copy should preserve `user_data` and must not contain runtime
tokens. Decide whether it is the submitted or normalized request before finalizing
the contract. A paginated request produces one combined result, not a result per page.
Successful responses include `received_at`, `expires_at`, and `cache_status` by
default. For a paginated response, both timestamps come from the first page, including
its updated metadata after revalidation; a cache hit retains that page's recorded
values. `expires_at` can be absent or null if no expiry is available; its representation
remains to be finalized. `cache_status` describes how the overall result was obtained;
its exact values, including how to represent mixed paginated refreshes and unavailable
or disabled caching, remain to be finalized.
JSONL output emits one compact result record per line as requests finish; output can
be out of order. Progress goes to stderr, not the JSON/JSONL response stream.

Proposed JSON output uses one result object for a JSON object input and an array of
result objects for batch input; JSONL input with JSON output produces an array.
JSONL output is always a sequence of result records, even for one request. A streamed
JSON array is incomplete if interrupted before its closing bracket. Use bounded
in-flight work and output backpressure for large batches rather than buffering all
responses. The malformed-input, partial-failure, and exit-code policies remain to be
finalized.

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
- subscribe to progress events;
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

- open a local cache once and share it across threads and processes;
- use `durable=True` for rebuildable HTTP response data;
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
- treat recoverable cache timeouts and decode failures as cache misses, with logging;
  do not serve stale data without an explicit policy;
- use `FanoutCache` only if a concurrency benchmark proves it benefits the expected
  load;
- keep no separate queue or coordination cache unless the implementation needs it;
- use local disk only; do not place the cache on NFS, SMB, object storage, or
  shared Kubernetes volumes.

Define the cached response as a `msgspec.Struct`, not a loosely typed dictionary or
dataclass. Include only the fields needed to reconstruct a response, including status,
headers, body bytes or an encoded representation, received time, and expiry metadata.
Transport metadata should remain backend-neutral.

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
- progress events;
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

Raw ESI/OpenAPI JSON remains an input format. It should be normalized once into typed
eve-link structures rather than passed through CLI and request layers indefinitely.

### 6. Pagination

Implement one pagination strategy at a time behind a shared protocol.

For the rewrite baseline:

- implement ESI `X-Pages` pagination first;
- derive whether and how to page from the selected operation schema;
- calculate pages from response headers when the first page indicates them;
- construct all page requests deterministically;
- validate page query behavior before scheduling;
- keep page-number values out of user-provided query parameters;
- combine partial, successful, and failed page results into one typed batch result;
- continue or stop according to an explicit public policy.

#### Caching X-Pages results

- Cache the complete combined result under one logical request key, excluding the
  internally generated `page` parameter. A fresh hit retrieves the complete result
  with one cache lookup and no network requests.
- Publish a combined entry only after all required pages succeed. A failed, cancelled,
  or incomplete fetch must not replace a complete cached entry or be cached as a
  complete result; return the failure according to the public result policy.
- Preserve page order and enough per-page data and metadata inside the combined entry
  to revalidate safely, including page boundaries, validators, freshness information,
  and page-count metadata where available. Do not treat one page's ETag as a validator
  for the whole collection.
- Consider the combined entry fresh only while every required page is fresh. On
  revalidation, apply a 304 only to the matching page, retaining that page's body and
  merging its headers; replace a page with its new body and metadata on a successful
  200. If a stale page has no validator, fetch it normally. The public `expires_at`
  comes from page 1 and does not guarantee every other page remains fresh until then.
- Detect changes in page count from applicable response metadata. If the count or
  pagination metadata is inconsistent, discard the candidate update and refetch the
  collection rather than publishing a potentially incomplete result. A failed
  revalidation is reported; it must not make an incomplete result appear successful.
- Compare each page's effective `Last-Modified` with page 1's, including cached headers
  merged with 304 headers during revalidation. Differing values have been observed to
  signal a mismatched X-Pages result, although the current ESI documentation does not
  appear to specify this guarantee. Do not publish a mismatched aggregate: refetch
  with bounded retries and report a failure if consistency cannot be achieved.
- Treat missing or invalid `Last-Modified` as an unresolved consistency signal, not
  evidence of a match. Decide the fallback policy before implementation; test both
  cases. Equal values are a useful check, not proof of snapshot consistency.
- Replace the combined entry as one cache value only after a complete refresh. As with
  the initial multi-page fetch, page responses may represent different moments in time;
  do not claim snapshot consistency unless ESI provides it.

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
to reproduce observed Monolith or market-history limits by guessing undocumented
thresholds.

The HTTP subsystem should support:

- per-group or per-identity limiters;
- an initial conservative default only as a configurable fallback;
- concurrency and burst configuration;
- response-header observation;
- delay and retry scheduling;
- no automatic infinite retry;
- explicit errors or result events for exhausted limits;
- progress reporting for waiting, started, complete, and failed requests.

The public API should report the selected policy and limiter state, where practical,
without requiring CLI consumers to understand transport internals.

### 8. Authentication

Keep authentication behind a protocol instead of importing auth-manager types deeply
into request and HTTP code.

At minimum define operations for:

- resolving an authorized character credential;
- refreshing or obtaining an access token;
- reporting authentication configuration or authorization failures.

Integration with pfmsoft-eve-auth-manager should occur through adapters in eve-link.
Use the dev branch until the family rewrite is complete.

Authorized cache keys must distinguish credentials and characters without containing
the access token. Runtime response objects must purge or omit access tokens before
public serialization and caching.

### 9. Progress reporting

Provide public progress events and callbacks for:

- request batch start;
- schema validation;
- cache hit or miss;
- page discovery;
- page scheduled, started, completed, failed, or skipped;
- rate-limit wait;
- authentication wait;
- batch completion.

Allow:

- sync and async callbacks or an async event stream;
- cancellation from embedding code;
- quiet and verbose CLI modes;
- machine-readable progress output without mixing it into response JSON;
- stderr progress in CLI pipe scenarios.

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
- Finalize the proposed result envelope, including
  how to handle malformed input that cannot be represented as a request.
- What success, failure, and progress events appear in JSON output?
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
- set `durable=True` for rebuildable cached HTTP responses;
- set a request-path timeout near 1 second;
- track HTTP freshness separately from a bounded disk retention `expire`, so stale
  entries remain available for 304 revalidation;
- use `msgspec.Struct` serialization or a registered exact type, never pickle arbitrary
  application objects in the shared cache;
- keep no cache state in a network filesystem;
- keep cache administration, clear operations, and WAL checkpoints outside concurrent
  request paths;
- catch or configure `Timeout`, `TransactionBusy`, decode, and format/layout errors
  according to the cache protocol;
- test cache hits, misses, expiry, concurrent workers, stale fallback, and cache
  outage behavior.

## Migration and Module Plan

The implementation can initially follow this module split:

- `eve_link/api.py` - public facades and application workflows;
- `eve_link/models.py` - public msgspec request, response, and event types;
- `eve_link/settings.py` - pydantic-settings and runtime path resolution;
- `eve_link/schema/` - schema loading, indexing, fetching, validation metadata;
- `eve_link/request/` - request normalization and operation/runtime conversion;
- `eve_link/pagination/` - pagination protocols and X-Pages implementation;
- `eve_link/rate_limit/` - schema-derived policy and limiter adapters;
- `eve_link/http/` - transport protocol, HTTP backend, cache protocol, disk cache;
- `eve_link/auth/` - authentication protocol and eve-auth-manager adapter;
- `eve_link/progress.py` - event and callback contracts;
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

- [ ] Add msgspec request, response, error, event, and cache-entry models.
- [ ] Replace Pydantic data model usage except pydantic-settings.
- [ ] Implement strict JSON decode and encode boundaries.
- [ ] Rebuild typed schema operation indexes.
- [ ] Define schema-derived pagination and rate-limit metadata.
- [ ] Add compatibility-date and latest-schema public operations.
- [ ] Test valid and invalid request JSON, unknown fields, and missing operation metadata.

### Phase 2: HTTP and cache

- [ ] Define HTTP, cache, auth, and progress protocols.
- [ ] Implement the async HTTP transport.
- [ ] Implement diskcache-oxide cache storage and string cache keys.
- [ ] Add cache response `msgspec.Struct` serialization.
- [ ] Add cache hit/miss, expiry, timeout, and outage tests.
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
- [ ] Integrate eve-auth-manager dev adapter.
- [ ] Implement cancellation and progress events.
- [ ] Normalize HTTP and backend failures into public result types.
- [ ] Remove application behavior from CLI modules.

### Phase 4: CLI and utilities

- [ ] Rewrite CLI command definitions as API adapters.
- [ ] Decide and implement final nested command names.
- [ ] Preserve useful stdin/stdout, file, plain, and quiet behavior.
- [ ] Add machine-readable progress or keep it on stderr.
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
- schema operation lookup and compatibility-date selection;
- request validation with every schema parameter location;
- authorization requirement and token purge;
- settings propagation through CLI and embedded API, including auth-manager settings;
- runtime URL construction and deterministic string cache keys;
- X-Pages discovery, scheduling, partial failure, and result grouping;
- first-page `received_at` and `expires_at` on paginated results, including cache hits
  and revalidation when pages have different timestamps;
- default `cache_status` for cache hits, network fetches, revalidation, and mixed
  paginated outcomes;
- standard and unexpected ESI HTTP status handling;
- cache hit/miss/expiry/concurrency/outage behavior;
- transport protocol replacement with fake backends;
- progress event ordering and cancellation;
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
- stale cache entries can be revalidated with ETag and Last-Modified, and valid 304
  responses return the prior body rather than an empty or failed response;
- cache keys are deterministic strings and never contain access tokens;
- X-Pages pagination is schema-selected and covered by tests;
- one fresh X-Pages cache hit returns the full combined result without HTTP requests;
  incomplete refreshes never replace a complete cached result;
- default successful response metadata includes `cache_status`;
- mismatched X-Pages `Last-Modified` values do not produce a cached complete result;
- rate-limit behavior is derived from schema/response metadata and server errors are
  preserved;
- public progress and cancellation are available to embedded applications;
- standalone and embedded execution use the same request workflows;
- standalone and embedded callers can configure those workflows through a typed
  settings object;
- one execution interface handles single and batch requests; JSON and JSONL are
  independently selectable for CLI input and output;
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
7. Add progress events and one fake transport for tests.
8. Wrap the existing `eve-link run` shape around that workflow.

Do not move generated request builders or every CLI utility until the core execution
workflow and protocol boundaries are proven.

## Open Questions

- Should result records copy the submitted or normalized request?
- What are the `cache_status` values for hits, fetches, revalidation, mixed paginated
  refreshes, and unavailable or disabled caching?
- Should the proposed input-index and result-envelope shapes be adopted, and how should
  malformed JSON/JSONL and partial failures be reported?
- Should successful and failed pages be represented in one response or separate
  collections?
- Should pagination stop on the first failed page or collect every result?
- Which `X-Pages` headers are authoritative in the current schema fixtures?
- What retry and delay policies should apply to 420, 429, 5xx, timeout, and connection
  failures?
- Should cache entries be returned as `msgspec.Struct`, and how should response bytes
  and JSON be represented?
- Should diskcache-oxide use `Cache` or `FanoutCache` by default for eve-link workloads?
- Should progress callbacks be sync, async, or both?
- How should CLI progress interact with stdout-only JSON and stderr terminal output?
- Which old CLI commands should be kept as stable final commands?
