# Making Requests Via the API

## Standalone example

This complete example makes a public `GetStatus` request using the built-in HTTP
transport and schema provider. Save it as `example.py` and run it with
`uv run example.py`. It requires Python 3.15 or newer and network access to ESI.

`get_settings()` reads the application configuration or defaults without
creating files. The schema cache is populated on first use. Call
`initialize_configuration()` separately if your application should explicitly
create the default eve-link configuration.

```python
# /// script
# requires-python = ">=3.15"
# dependencies = ["pfmsoft-eve-link"]
# ///
import asyncio

from pfmsoft.eve_link import (
    EveLink,
    EsiRequest,
    HttpTransportAdapter,
    SchemaProvider,
    build_eve_link_user_agent,
    get_settings,
)


async def main() -> None:
    settings = get_settings()
    transport = HttpTransportAdapter(
        user_agent=build_eve_link_user_agent(
            [
                {
                    "product_name": "example-client",
                    "version": "1.0",
                    "contact": "https://example.com",
                }
            ]
        )
    )
    schema_provider = SchemaProvider(
        cache_directory=settings.application_directory / "schema_cache"
    )

    async with EveLink(
        settings=settings,
        transport=transport,
        schema_provider=schema_provider,
        transport_owned=True,
    ) as eve_link:
        job = eve_link.run(EsiRequest(operation_id="GetStatus"))
        async with job:
            async for result in job.results():
                print(result)


asyncio.run(main())
```

The host identity is followed by eve-link's product, version, and project URL in
the transport's `User-Agent` header. Omit the identity list to identify eve-link
alone. Invalid identity fields raise `ValueError`.

This example does not configure response caching, persistent rate-limit state,
pagination, or authentication. Supply protocol-compatible backends when your
application needs those capabilities. Use a fenced cache backend when
state-changing requests need cache invalidation.

## Jobs and resource ownership

`EveLink.run()` and `EveLink.validate()` return a job. Read `job.progress` for an
immutable snapshot with `state`, `total`, `accepted`, `completed`, `cache_hits`,
`failed`, `cancelled`, and `elapsed_seconds`, as well as rate-limit counts and
wait time. Cache hits, failed results, and cancelled results are subsets of
completed; a request-level failure does not by itself make the job fail.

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
marked as owned by it.
