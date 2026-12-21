# ESI Behavior Reference

This is an archived research snapshot of EVE Online's ESI, collected during the
eve-link rewrite review. It describes external ESI observations, not current
eve-link architecture or supported behavior. Maintained application documentation,
code, and tests describe the implemented behavior.

The official documentation and live ESI responses take precedence over this
reference. ESI routes, compatibility dates, limits, and headers can change.
Documented guidance below was checked on 2026-12-10; observations from that date
are snapshots, not guarantees. The earlier investigation recorded its findings
in the rewrite plan, but did not preserve all raw responses or exact probes.

## Starting points

- [ESI overview and versioning](https://developers.eveonline.com/docs/services/esi/overview/)
- [ESI API Explorer](https://developers.eveonline.com/api-explorer)
- [ESI best practices](https://developers.eveonline.com/docs/services/esi/best-practices/)
- [Rate limiting](https://developers.eveonline.com/docs/services/esi/rate-limiting/)
- Pagination: [X-Pages](https://developers.eveonline.com/docs/services/esi/pagination/x-pages/),
  [cursor-based](https://developers.eveonline.com/docs/services/esi/pagination/cursor-based/),
  and [from-ID](https://developers.eveonline.com/docs/services/esi/pagination/from-id/)
- [EVE SSO](https://developers.eveonline.com/docs/services/sso/)
- [HTTP caching, RFC 9111](https://www.rfc-editor.org/rfc/rfc9111.html)

The current application uses these ESI metadata endpoints through
[`SchemaProvider`](../../src/pfmsoft/eve_link/schema_provider.py):

- [Advertised compatibility dates](https://esi.evetech.net/meta/compatibility-dates)
- [OpenAPI schema](https://esi.evetech.net/meta/openapi.json)
- [Schema changelog](https://esi.evetech.net/meta/changelog)

Schema refresh requests select the schema with the `X-Compatibility-Date`
request header. The query-parameter mechanism described in the external ESI
documentation below is not how the current schema provider makes this request.

## Compatibility dates and schemas

**Documented:** ESI accepts a `YYYY-MM-DD` date through the
`X-Compatibility-Date` request header or `compatibility_date` query parameter.
If neither is supplied, ESI uses the oldest available compatibility date, not
necessarily the latest. Dates cannot be in the future or before the supported
minimum. ESI documents its API date change at 11:00 UTC. See
[versioning](https://developers.eveonline.com/docs/services/esi/overview/#versioning).

New routes and certain breaking changes are introduced under a new date, but
optional request parameters and added response fields, headers, or enum values
can also appear under existing dates. A previously downloaded schema is therefore
not necessarily an immutable description of that date.

**Observed on 2026-12-10:** Requests using `2026-11-19` received
`X-Compatibility-Date: 2020-01-01` for market history and `2026-08-04` for
military campaigns. The investigation did not establish why. A response date
should not be assumed to echo the requested date.

The same investigation found `/universe/regions` and
`/universe/regions/{region_id}` in the `2025-09-30` schema but not in the
`2026-11-19` schema. This comparison does not imply either date remains advertised
or establish why the routes differed.

## Requests, responses, and authentication

**Documented:** Some routes are public; protected routes use EVE SSO. Consult
the selected operation's schema or API Explorer for required scopes. The
[ESI overview](https://developers.eveonline.com/docs/services/esi/overview/#authentication)
and [SSO documentation](https://developers.eveonline.com/docs/services/sso/)
describe the authentication boundary.

**Observed on 2026-12-10:**

- The `2026-11-19` schema declared array query parameters for five operations
  and boolean query parameters for seven. Parameter serialization should be
  checked against the selected OpenAPI operation, not inferred from these counts.
- That schema declared `Accept-Language: en` and `X-Tenant: tranquility` as
  defaults where applicable. These are schema values, not permanent constants.
- Across the 15 advertised schemas, each contained 21 or 22 request bodies. After
  resolving top-level references, all were required JSON arrays or objects; none
  allowed a top-level JSON `null`. This says nothing about nested null values or
  future schemas.
- The oldest and newest advertised schemas (`2020-01-01` and `2026-11-19`)
  declared only `application/json` for successful responses with bodies. Both
  also declared bodyless 204 successes for POST, PUT, and DELETE operations.

## HTTP caching

**Documented:** ESI describes `Expires` as the time when updated cached data
should become available and warns against fetching before then. `Last-Modified`
indicates when cached data was last updated. ESI describes using an `ETag` with
`If-None-Match`; an unchanged response can return 304 rather than a new body.
Some resources, particularly POST operations, may not expose cache headers.
See [ESI caching guidance](https://developers.eveonline.com/docs/services/esi/best-practices/#caching).

General HTTP semantics for freshness, conditional requests, `Cache-Control`,
and `Vary` are specified in [RFC 9111](https://www.rfc-editor.org/rfc/rfc9111.html).
In particular, its [`no-store` response directive](https://www.rfc-editor.org/rfc/rfc9111.html#section-5.2.2.5)
prohibits a cache from storing any part of that response. Do not equate an
application's chosen cache policy with an ESI or HTTP guarantee.

## Pagination

### X-Pages

**Documented:** The `page` parameter starts at 1, and `X-Pages` gives the total
page count. A collection can change between page requests around cache expiry,
producing duplicate or inconsistent items. ESI suggests avoiding collection
fetches close to expiry and recommends comparing `Last-Modified` across pages.
See [X-Pages pagination](https://developers.eveonline.com/docs/services/esi/pagination/x-pages/)
and [caching guidance](https://developers.eveonline.com/docs/services/esi/best-practices/#caching).
Matching `Last-Modified` values are a useful check, not proof of an atomic snapshot.

**Observed on 2026-12-10:** The oldest and newest advertised schemas declared
40 and 38 operations, respectively, with an explicit `page` query parameter.
Every such operation declared `X-Pages`, `Last-Modified`, and `ETag` on its 200
response; none declared `Expires`. A public market-orders request on the newer
date reported `X-Pages: 420`; pages 1 and 2 had matching `Last-Modified`, and
both included `ETag` and `Expires`. The schema's declared headers did not fully
describe those observed runtime headers.

### Other strategies

**Documented:** [Cursor-based pagination](https://developers.eveonline.com/docs/services/esi/pagination/cursor-based/)
uses opaque `before` and `after` tokens. Records can appear again when they
change; traversal and deduplication depend on direction.
[From-ID pagination](https://developers.eveonline.com/docs/services/esi/pagination/from-id/)
walks backward using `from_id` and includes the referenced record in the next
response. Consult each route's contract for its actual continuation behavior.

**Observed on 2026-12-10:** The `2026-11-19` schema declared both `before`
and `after` on 12 operations, and `from_id` on two: character and corporation
wallet transactions. Parameter names are leads for investigation, not proof
that a route uses a particular strategy or that every strategy is identified.

## Rate limits and errors

**Documented:** The newer [ESI rate limiter](https://developers.eveonline.com/docs/services/esi/rate-limiting/)
uses floating-window token buckets. A bucket is scoped by rate-limit group and
ESI user identity: authenticated routes use application ID plus character ID;
unauthenticated routes use source IP, or source IP plus application ID if a
token is supplied. Inspect the current schema and response headers: not all routes
use this limiter.

The documented token costs are 2 for 2xx, 1 for 3xx, 5 for 4xx excluding 429,
and 0 for 5xx. Bucket responses may provide `X-Ratelimit-Group`,
`X-Ratelimit-Limit`, `X-Ratelimit-Remaining`, and `X-Ratelimit-Used`; a 429 may
include `Retry-After`, which ESI documents in seconds. General
[HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110.html#section-10.2.3)
also allow an HTTP-date. The OpenAPI `x-rate-limit` extension describes a group,
window size, and maximum tokens where present.

The older error limit is separate. ESI describes a fixed window and the
`X-ESI-Error-Limit-Remain` and `X-ESI-Error-Limit-Reset` headers; exhausting
the limit can cause 420 responses. These headers are documented as mutually
exclusive with the newer bucket headers. See
[ESI error-limit guidance](https://developers.eveonline.com/docs/services/esi/best-practices/#error-limit).

Some routes also have server-side Monolith limits. ESI documents 429 or 520
responses without the usual rate-limit headers, shared quotas, and limits that
can change without notice. Missing headers alone do not prove a Monolith limit.
For documented 520 examples, the outer JSON `error` field is a Python-like
string containing labels such as `ConStopSpamming` or `MailStopSpamming` and a
`remainingTime` in 100-nanosecond ticks, potentially with a trailing `L`. It is
not JSON and must not be evaluated as code. See
[Monolith rate limits](https://developers.eveonline.com/docs/services/esi/rate-limiting/#monolith-rate-limits).
On 2026-12-10, the documentation listed market history at 100 requests per
minute per source IP, while the `2026-11-19` schema lacked an `x-rate-limit`
extension for that operation. Do not treat either a historical figure or an
individual throughput observation as a permanent quota.

**Schema comparison on 2026-12-10:**

- Fourteen locally cached schemas fetched at different times had identical
  `x-rate-limit` metadata for their 194 common method/path operations. Their
  `freelance-job` values differed between older and newer cached files, but
  differing fetch times prevent attributing that difference to compatibility date.
- A contemporaneous comparison of all 15 advertised dates found no rate-limit
  metadata differences among 169 common method/path operations and no differing
  `max-tokens`/`window-size` pairs among 46 group names. The group above reported
  `12000/15m` in that live comparison. This suggests backporting in that snapshot;
  it does not establish a general rule for every route or future update.

## User-Agent

**Documented:** ESI recommends identifying the application and providing contact
information. For libraries and nested applications, it recommends including the
code that generates the request and permits identifying multiple products. Browser
clients may need alternatives to the normal `User-Agent` header. See
[ESI User-Agent guidance](https://developers.eveonline.com/docs/services/esi/best-practices/#user-agents).

## Rechecking these findings

1. Consult the current official pages and advertised compatibility dates. Record
   the date checked and distinguish documentation from observed responses.
2. Fetch relevant schemas for the exact advertised dates and compare the selected
   operations, resolved references, parameters, headers, and rate-limit extensions.
   Record schema fetch times; files fetched at different times are not a controlled
   compatibility-date comparison.
3. If runtime behavior matters, use minimal appropriate requests, identify the
   client, respect ESI freshness and rate limits, and record the request date,
   route, relevant non-secret parameters and headers, status, and response headers.
   Never record access tokens or secrets.
4. Treat one route or response as a sample. Preserve unresolved explanations and
   update tests and the relevant plan separately from the external reference.
