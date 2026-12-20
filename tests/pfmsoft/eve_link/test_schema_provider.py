"""Tests for live and cached schema provider initialization."""

import asyncio
from pathlib import Path

import pytest

from pfmsoft.eve_link.protocols import HttpRequest, HttpResponse
from pfmsoft.eve_link.schema.cache.schema_cache_disk import SchemaCacheManager
from pfmsoft.eve_link.schema_provider import SchemaProvider, SchemaProviderError


def _schema(date: str) -> dict[str, object]:
    return {
        "openapi": "3.1.0",
        "info": {"version": date},
        "servers": [{"url": "https://esi.evetech.net"}],
        "paths": {
            "/status/": {
                "get": {
                    "operationId": "GetStatus",
                    "responses": {"200": {"description": "ok"}},
                }
            }
        },
    }


class _Transport:
    def __init__(self, responses: dict[str, HttpResponse]) -> None:
        self.responses = responses
        self.requests: list[HttpRequest] = []

    async def send(self, request: HttpRequest) -> HttpResponse:
        self.requests.append(request)
        if request.url == "https://esi.evetech.net/meta/openapi.json":
            compatibility_date = request.headers["X-Compatibility-Date"]
            return HttpResponse(
                status=200,
                data=_schema(compatibility_date),
                headers={},
            )
        if request.url == "https://esi.evetech.net/meta/changelog":
            return HttpResponse(status=200, data={"changes": []}, headers={})
        return self.responses[request.url]

    async def close(self) -> None:
        return None


def test_provider_uses_cached_schema_without_network(tmp_path: Path) -> None:
    """Available cached entries can initialize a pinned provider locally."""
    provider = SchemaProvider(cache_directory=tmp_path)
    provider.save_raw_schema(_schema("2026-11-19"))

    selection = asyncio.run(provider.initialize())

    assert selection.available_dates == ("2026-11-19",)
    assert selection.select("latest").compatibility_date == "2026-11-19"


def test_provider_refreshes_dates_and_missing_schemas(tmp_path: Path) -> None:
    """A date refresh advertises new dates and fetches missing raw schemas."""
    transport = _Transport(
        {
            "https://esi.evetech.net/meta/compatibility-dates": HttpResponse(
                status=200,
                data={"compatibility_dates": ["2026-11-19", "2026-12-10"]},
                headers={},
            ),
            "https://esi.evetech.net/meta/openapi.json": HttpResponse(
                status=200,
                data=_schema("2026-12-10"),
                headers={},
            ),
        }
    )
    provider = SchemaProvider(cache_directory=tmp_path)

    async def scenario() -> object:
        return await provider.refresh(transport)

    dates = asyncio.run(scenario())

    assert dates == ("2026-11-19", "2026-12-10")
    assert len(transport.requests) == 4


def test_provider_reports_empty_advertised_set(tmp_path: Path) -> None:
    """An empty advertised date set cannot initialize execution."""
    transport = _Transport(
        {
            "https://esi.evetech.net/meta/compatibility-dates": HttpResponse(
                status=200,
                data={"compatibility_dates": []},
                headers={},
            )
        }
    )
    provider = SchemaProvider(cache_directory=tmp_path)

    with pytest.raises(SchemaProviderError, match="compatibility dates"):
        asyncio.run(provider.refresh(transport))


def test_failed_refresh_preserves_complete_live_schema_set(tmp_path: Path) -> None:
    """A later schema failure cannot publish a partial replacement."""
    provider = SchemaProvider(cache_directory=tmp_path / "schemas")
    provider.save_raw_schema(_schema("2026-10-21"))

    class FailingTransport(_Transport):
        async def send(self, request: HttpRequest) -> HttpResponse:
            self.requests.append(request)
            if request.url.endswith("compatibility-dates"):
                return HttpResponse(
                    status=200,
                    data={"compatibility_dates": ["2026-11-19", "2026-12-10"]},
                    headers={},
                )
            date = request.headers["X-Compatibility-Date"]
            if date == "2026-12-10":
                return HttpResponse(status=503, data=None)
            return HttpResponse(status=200, data=_schema(date), headers={})

    with pytest.raises(SchemaProviderError, match="2026-12-10"):
        asyncio.run(provider.refresh(FailingTransport({})))

    selection = asyncio.run(provider.initialize())
    assert selection.available_dates == ("2026-10-21",)


def test_failed_changelog_preserves_previous_complete_set(tmp_path: Path) -> None:
    """A schema set is incomplete until its changelog also stages."""
    provider = SchemaProvider(cache_directory=tmp_path / "schemas")
    provider.save_raw_schema(_schema("2026-10-21"))

    class ChangelogFailure(_Transport):
        async def send(self, request: HttpRequest) -> HttpResponse:
            self.requests.append(request)
            if request.url.endswith("compatibility-dates"):
                return HttpResponse(
                    status=200,
                    data={"compatibility_dates": ["2026-11-19"]},
                    headers={},
                )
            if request.url.endswith("openapi.json"):
                return HttpResponse(
                    status=200,
                    data=_schema("2026-11-19"),
                    headers={},
                )
            return HttpResponse(status=503, data=None)

    with pytest.raises(SchemaProviderError, match="changelog"):
        asyncio.run(provider.refresh(ChangelogFailure({})))

    selection = asyncio.run(provider.initialize())
    assert selection.available_dates == ("2026-10-21",)


def test_refresh_refetches_complete_advertised_set(tmp_path: Path) -> None:
    """Cached dates are refreshed so backported constraints are not retained."""
    provider = SchemaProvider(cache_directory=tmp_path / "schemas")
    provider.save_raw_schema(_schema("2026-11-19"))
    transport = _Transport(
        {
            "https://esi.evetech.net/meta/compatibility-dates": HttpResponse(
                status=200,
                data={"compatibility_dates": ["2026-11-19"]},
                headers={},
            )
        }
    )

    asyncio.run(provider.refresh(transport))

    schema_requests = [
        request
        for request in transport.requests
        if request.url.endswith("openapi.json")
    ]
    assert len(schema_requests) == 1
    manager = vars(provider)["_manager"]
    assert isinstance(manager, SchemaCacheManager)
    assert manager.load_changelog() == {"changes": []}
    checked_at = manager.compatibility_dates_checked_at()
    assert checked_at is not None
    assert checked_at.tzinfo is not None


def test_older_concurrent_refresh_cannot_replace_newer_publication(
    tmp_path: Path,
) -> None:
    """A slow candidate is rejected after a newer refresh claims publication."""
    cache_directory = tmp_path / "schemas"
    first = SchemaProvider(cache_directory=cache_directory)
    second = SchemaProvider(cache_directory=cache_directory)
    first_started = asyncio.Event()
    release_first = asyncio.Event()

    class DateTransport(_Transport):
        def __init__(self, date: str, *, paused: bool = False) -> None:
            super().__init__(
                {
                    "https://esi.evetech.net/meta/compatibility-dates": (
                        HttpResponse(
                            status=200,
                            data={"compatibility_dates": [date]},
                            headers={},
                        )
                    )
                }
            )
            self.date = date
            self.paused = paused

        async def send(self, request: HttpRequest) -> HttpResponse:
            if self.paused and request.url.endswith("openapi.json"):
                first_started.set()
                await release_first.wait()
            return await super().send(request)

    async def scenario() -> None:
        first_task = asyncio.create_task(
            first.refresh(DateTransport("2026-10-21", paused=True))
        )
        await first_started.wait()
        await second.refresh(DateTransport("2026-11-19"))
        release_first.set()
        with pytest.raises(SchemaProviderError, match="superseded"):
            await first_task

    asyncio.run(scenario())
    selection = asyncio.run(first.initialize())
    assert selection.available_dates == ("2026-11-19",)
