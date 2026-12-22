"""Default settings-driven composition for the eve-link facade."""

import inspect
from collections.abc import Awaitable, Callable
from contextlib import AsyncExitStack
from typing import cast

from pfmsoft.eve_link.api import EveLink
from pfmsoft.eve_link.auth import EveAuthManagerAdapter
from pfmsoft.eve_link.http import DiskCacheBackend, HttpTransportAdapter
from pfmsoft.eve_link.pagination import XPagesCollector
from pfmsoft.eve_link.protocols import HttpTransport
from pfmsoft.eve_link.rate_limit import PersistentRateLimitState
from pfmsoft.eve_link.schema_provider import SchemaProvider
from pfmsoft.eve_link.schema_selection import SchemaSelection
from pfmsoft.eve_link.settings import EveLinkSettings
from pfmsoft.eve_link.user_agent import build_eve_link_user_agent

type SchemaSelectionFactory = Callable[
    [HttpTransport, SchemaProvider], Awaitable[SchemaSelection]
]


async def _close_resource(resource: object) -> None:
    """Close one factory-owned resource, awaiting asynchronous close methods."""
    close_method = getattr(resource, "close", None)
    if not callable(close_method):
        return
    result = close_method()
    if inspect.isawaitable(result):
        await cast(Awaitable[object], result)


async def _create_eve_link(
    settings: EveLinkSettings,
    *,
    schema_selection_factory: SchemaSelectionFactory | None = None,
) -> EveLink:
    """Build the default facade, optionally resolving a CLI-specific schema."""
    resources = AsyncExitStack()
    try:
        transport = HttpTransportAdapter(user_agent=build_eve_link_user_agent())
        resources.push_async_callback(_close_resource, transport)

        cache = DiskCacheBackend(
            directory=settings.application_directory / "http_cache"
        )
        resources.push_async_callback(_close_resource, cache)

        rate_limit = PersistentRateLimitState(
            directory=settings.application_directory / "rate_limit"
        )
        resources.push_async_callback(_close_resource, rate_limit)

        schema_provider = SchemaProvider(
            cache_directory=settings.application_directory / "schema_cache"
        )
        schema_selection = None
        if schema_selection_factory is not None:
            schema_selection = await schema_selection_factory(
                transport,
                schema_provider,
            )

        eve_link = EveLink(
            settings=settings,
            transport=transport,
            cache=cache,
            auth=EveAuthManagerAdapter(settings=settings.eve_auth_settings),
            paginator=XPagesCollector(
                transport=transport,
                max_in_flight=settings.max_in_flight,
            ),
            rate_limit=rate_limit,
            schema_selection=schema_selection,
            schema_provider=schema_provider,
        )
        eve_link._adopt_owned_resources(resources)
    except BaseException:
        await resources.aclose()
        raise
    return eve_link


async def create_eve_link(settings: EveLinkSettings) -> EveLink:
    """Create a ready-to-use facade with eve-link's standard backends.

    Schema discovery and authorization storage remain lazy: construction does
    not make network requests or open an authorization or static-data database.
    The returned facade owns and closes the transport, response cache, and
    persistent rate-limit state it creates.

    Args:
        settings: Resolved settings snapshot for eve-link and its child apps.

    Returns:
        A facade configured with the standard HTTP, cache, rate-limit, schema,
        pagination, and eve-auth adapters.
    """
    return await _create_eve_link(settings)
