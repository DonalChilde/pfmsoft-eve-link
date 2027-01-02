# Making Requests Via the API

## Settings-driven construction

The default factory composes the HTTP transport, response cache, persistent
rate-limit state, schema provider, pagination, and eve-auth adapter from one
resolved settings snapshot. It requires Python 3.15 or newer and network access
when an operation fetches schemas or calls ESI.

```python
# /// script
# requires-python = ">=3.15"
# dependencies = ["pfmsoft-eve-link"]
# ///
import asyncio

from pfmsoft.eve_link import create_eve_link, get_settings


async def main() -> None:
    settings = get_settings()
    eve_link = await create_eve_link(settings)

    async with eve_link:
        job = eve_link.run({"operation_id": "GetStatus"})
        async with job:
            async for result in job.results():
                print(result)


asyncio.run(main())
```

`get_settings()` resolves eve-link, eve-auth, and eve-sd settings without
creating files or directories. Call `initialize_settings(get_settings())` when
the application should create each app's configuration and logging directories
through its own settings API. Initialization does not create authorization or
SDE databases.

The factory-created facade owns and closes its transport, response cache, and
rate-limit state in reverse construction order. Factory construction may create
local runtime cache and rate-limit storage, but schema discovery and
authorization storage remain lazy; it does not fetch schemas or open the
authorization database. An authenticated request requires a credential already
stored by eve-auth. See [Authentication](./authentication.md) for setup.

`EveLink(...)` remains available for applications that need custom backends.
Directly injected backends are caller-owned by default and must be closed by the
embedding application. Eve-sd settings are available as
`settings.eve_sd_settings`; use eve-sd's public factories to create the desired
client or database rather than opening SDE storage implicitly through EveLink.

For typed request factories and response models pinned to one schema version,
see [Generated access code](./generated-access-code.md).

## Jobs and resource ownership

`EveLink.run()` and `EveLink.validate()` return a job. Read `job.progress` for an
immutable snapshot with `state`, `total`, `accepted`, `completed`, `cache_hits`,
`failed`, `cancelled`, and `elapsed_seconds`, as well as rate-limit counts and
wait time. `rate_limit_420_count` and `rate_limit_429_count` count published
`EsiFailure` results whose final HTTP status is 420 or 429; intermediate
rate-limit responses recovered by retry are not counted.
`cumulative_rate_limit_wait_seconds` sums reservation-wait delays. Concurrent
waits can overlap, so this value is not total wall-clock time spent waiting.
Cache hits, failed results, and cancelled results are subsets of completed; a
request-level failure does not by itself make the job fail.

For progress-capable pagination backends, snapshots also expose `pages_total`,
`pages_completed`, `paged_collections`, `pages_verifying`, `page_retries`, and
`page_restarts`. Page totals are discovered during execution and include
completed collections. A consistency restart or cache-conflict refetch replaces
that collection's previous counts; retries and verification fetches do not add
pages. Cached responses and backends without page-progress support do not
contribute counts.
An `XPagesCollector` subclass overriding the collection method used by the
facade must implement `collect_with_progress` to opt in to page-progress
reporting.

Single requests have a total of one. Sized inputs report their size at
submission; avoid modifying them while the job runs. Unsized and async inputs
have an unknown total (`None`) until successfully exhausted. Cancellation or an
input failure may leave the total unknown. The final snapshot remains available
after the job ends.

Construct a facade once and reuse it on a single event loop. It permits one
active result-stream consumer per job. Use `async with job` to ensure the job is
closed; call `await job.cancel()` to cancel it explicitly. Set `details=True` in
`EveLink.run(..., details=True)` to include optional response timing and safe
metadata in successful results. The facade closes only transports and caches
marked as owned by it when constructed directly. A factory-created facade closes
all of its factory-owned resources, including persistent rate-limit state.

Facade shutdown waits for resource cleanup even when its caller is repeatedly
cancelled. Concurrent and repeated shutdown calls wait for the same cleanup;
resource cleanup failures are surfaced rather than hidden by cancellation.

`await job.cancel()` preserves queued results and waits for accepted work to
finish cancellation cleanup. If its caller is cancelled, cleanup still finishes
before `CancelledError` propagates, even with repeated cancellation. Closing a
job also finishes cleanup but discards undelivered results.

An input-stream failure stops new requests while accepted work is drained.
Cancelling that drain still preserves cancellation results for accepted
requests. The input failure is reported as a job-level error after queued
results are yielded.

`network_requests_completed` counts finished transport attempts attributed to a
job, including failed or cancelled sends, retries, and X-Pages verification
fetches. Cache hits and pre-send failures add no attempts. Schema discovery,
authentication calls, and transport sends hidden inside unmanaged custom
paginators are not included.
