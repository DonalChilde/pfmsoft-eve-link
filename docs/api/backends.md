# Built-in backends

`create_eve_link()` composes these standard adapters. Direct construction lets
you choose a different combination; see [Backend protocols](protocols.md) for
the interfaces they implement.

## HTTP transport

::: pfmsoft.eve_link.HttpTransportAdapter

::: pfmsoft.eve_link.HttpBackendError

## Response cache

`CachedHttpResponse.received_at` and `expires_at` use UTC ISO strings.
`expires_at` is `None` when no expiry is available. Custom cache backends that
return this model must use the same representation.

::: pfmsoft.eve_link.DiskCacheBackend

::: pfmsoft.eve_link.CachedHttpResponse

::: pfmsoft.eve_link.CacheBackendError

## Eve-auth adapter

::: pfmsoft.eve_link.EveAuthManagerAdapter

::: pfmsoft.eve_link.AuthBackendError

## X-Pages collection

::: pfmsoft.eve_link.XPagesCollector

::: pfmsoft.eve_link.PaginationError

## Persistent rate-limit state

::: pfmsoft.eve_link.PersistentRateLimitState

::: pfmsoft.eve_link.RateLimitReservation

::: pfmsoft.eve_link.RateLimitReconciliation

::: pfmsoft.eve_link.RateLimitCapacityError

::: pfmsoft.eve_link.RateLimitStateError
