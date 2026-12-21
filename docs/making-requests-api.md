# Making Requests Via the API

## Complete authenticated example

This example makes an authenticated request using persistent response caching,
shared rate-limit state, the eve-auth adapter, schema discovery, and pagination
support. Before running it, register an ESI application and authorize a character
with the `esi-skills.read_skills.v1` scope required by this operation. See
[Authentication](./authentication.md). Replace `credential_name` and
`character_id` with the values stored by eve-auth; the script does not contain
client secrets or access tokens.

Save the script as `example.py` and run it with `uv run example.py`. It requires
Python 3.15 or newer and network access to ESI. It initializes missing
eve-link/eve-auth configuration, creates cache directories under the application
directory, and fetches schemas on first use.

```python
# /// script
# requires-python = ">=3.15"
# dependencies = ["pfmsoft-eve-link"]
# ///
import asyncio
from contextlib import AsyncExitStack

from pfmsoft.eve_link import (
    DiskCacheBackend,
    EveAuthManagerAdapter,
    EveLink,
    HttpTransportAdapter,
    PersistentRateLimitState,
    SchemaProvider,
    XPagesCollector,
    build_eve_link_user_agent,
)
from pfmsoft.eve_link.configuration import initialize_nested_configuration


async def main() -> None:
    settings, auth_settings = initialize_nested_configuration()
    credential_name = "My ESI App"
    character_id = 123456789

    async with AsyncExitStack() as stack:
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
        stack.push_async_callback(transport.close)
        cache = DiskCacheBackend(
            directory=settings.application_directory / "http_cache"
        )
        stack.push_async_callback(cache.close)
        rate_limit = PersistentRateLimitState(
            directory=settings.application_directory / "rate_limit"
        )
        stack.push_async_callback(rate_limit.close)
        schema_provider = SchemaProvider(
            cache_directory=settings.application_directory / "schema_cache"
        )
        auth = EveAuthManagerAdapter(
            database_path=auth_settings.authorization_database_path
        )
        request: dict[str, object] = {
            "operation_id": "GetCharactersCharacterIdAttributes",
            "authorization": {
                "credential_name": credential_name,
                "character_id": character_id,
            },
            "path_parameters": {"character_id": character_id},
        }

        async with EveLink(
            settings=settings,
            transport=transport,
            cache=cache,
            auth=auth,
            rate_limit=rate_limit,
            paginator=XPagesCollector(
                transport=transport,
                max_in_flight=settings.scheduler.max_in_flight,
            ),
            schema_provider=schema_provider,
        ) as eve_link:
            job = eve_link.run(request)
            async with job:
                async for result in job.results():
                    print(result)


asyncio.run(main())
```

The host identity is followed by eve-link's product, version, and project URL in
the transport's `User-Agent` header. Omit the identity list to identify eve-link
alone. Invalid identity fields raise `ValueError`.

The cache stores only responses allowed by ESI's HTTP cache headers; a fresh
authenticated cache hit still verifies the local authorization. The persistent
rate-limit ledger coordinates processes that share this local state directory.
The `AsyncExitStack` closes the transport, cache, and rate-limit state after the
facade has stopped its jobs. Use a fenced cache backend when your application
makes state-changing requests so cache invalidation remains atomic.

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
