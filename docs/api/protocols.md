# Backend protocols

Construct `EveLink` directly when replacing a backend. The injected backends are
caller-owned unless explicit ownership options apply. See
[API usage guide](../making-requests-api.md) for composition guidance.

## HTTP transport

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

::: pfmsoft.eve_link.RateLimitBackend
