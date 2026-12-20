# /// script
# requires-python = ">=3.15"
# dependencies = ["pfmsoft-eve-link>=0.4.10"]
# ///
"""Run a public status request through the rewrite API."""

import asyncio
from pathlib import Path

import msgspec

from pfmsoft.eve_link import (
    DiskCacheBackend,
    EsiRequest,
    EveLink,
    HttpTransportAdapter,
    PersistentRateLimitState,
    XPagesCollector,
    build_eve_link_user_agent,
    initialize_configuration,
)
from pfmsoft.eve_link.schema_provider import SchemaProvider


async def main(application_directory: Path | None = None) -> None:
    """Fetch and print ESI status using the default local application stores."""
    settings = initialize_configuration(application_directory)
    transport = HttpTransportAdapter(user_agent=build_eve_link_user_agent())
    cache = DiskCacheBackend(directory=settings.application_directory / "http_cache")
    provider = SchemaProvider(
        cache_directory=settings.application_directory / "schema_cache"
    )
    rate_limit = PersistentRateLimitState(
        directory=settings.application_directory / "rate_limit"
    )
    eve_link = EveLink(
        settings=settings,
        transport=transport,
        cache=cache,
        paginator=XPagesCollector(transport=transport),
        rate_limit=rate_limit,
        schema_provider=provider,
        transport_owned=True,
        cache_owned=True,
    )
    async with eve_link:
        try:
            result = [
                item
                async for item in eve_link.run(
                    EsiRequest(operation_id="GetStatus")
                ).results()
            ][0]
            print(msgspec.json.format(msgspec.json.encode(result)).decode())
        finally:
            await rate_limit.close()


if __name__ == "__main__":
    asyncio.run(main())
