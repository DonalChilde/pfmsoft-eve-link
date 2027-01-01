# Requests and results

The facade accepts decoded requests and returns correlated result envelopes.
See [Request format](../requests.md) for JSON examples and
[Making requests via the API](../making-requests-api.md) for streaming usage.

## Submitted requests

::: pfmsoft.eve_link.EsiRequest

## Result envelopes and errors

::: pfmsoft.eve_link.EsiResult

::: pfmsoft.eve_link.EsiError

## Execution and validation outcomes

`EsiSuccess.http_status` is required and must be an integer from 200 through
299. A successful cache revalidation retains the cached response status, not
304. Existing code that constructs or decodes a success without a valid status
must supply the effective status.

`EsiSuccess.received_at` and `expires_at` are ISO 8601 strings or `None`.
Constructors accept timestamps with UTC offsets and normalize them to UTC,
preserving nanosecond precision. `EsiCacheStatus.expires_at` is an ISO string
when present and is otherwise unset. These fields no longer contain Python
`datetime` objects. Response headers and timestamps in ESI bodies are unchanged.

::: pfmsoft.eve_link.EsiSuccess

::: pfmsoft.eve_link.EsiFailure

::: pfmsoft.eve_link.EsiValid

::: pfmsoft.eve_link.EsiInvalid

## Read-only cache status

::: pfmsoft.eve_link.EsiCacheStatus

::: pfmsoft.eve_link.CacheCheckStatus

## Transport-neutral types

::: pfmsoft.eve_link.HttpRequest

::: pfmsoft.eve_link.HttpResponse

::: pfmsoft.eve_link.RuntimeHttpRequest

::: pfmsoft.eve_link.build_runtime_http_request
