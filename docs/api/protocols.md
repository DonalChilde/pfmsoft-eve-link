# Backend protocols

Construct `EveLink` directly when replacing a backend. The injected backends are
caller-owned unless explicit ownership options apply. See
[API usage guide](../making-requests-api.md) for composition guidance.

## HTTP transport

Custom transports may supply `HttpResponse.received_at` as an ISO 8601 string
with a UTC offset. Use `None` when no receipt time is available; eve-link then
records one. An invalid supplied timestamp is an error. Cached responses retain
their original receipt time on a cache hit.

::: pfmsoft.eve_link.HttpTransport

## Response cache

::: pfmsoft.eve_link.CacheBackend

::: pfmsoft.eve_link.FencedCacheBackend

## Authentication

::: pfmsoft.eve_link.AuthBackend

::: pfmsoft.eve_link.IdentifiedAuthBackend

## Pagination

::: pfmsoft.eve_link.PaginationBackend

## Shared rate limits

Custom `RateLimitBackend` implementations must accept an aware `datetime`, a
`whenever.Instant`, or an offset ISO 8601 string for cooldown deadlines.
Transport responses can provide deadlines as strings. The built-in backend
normalizes them to UTC ISO strings before persistence.

::: pfmsoft.eve_link.RateLimitBackend
