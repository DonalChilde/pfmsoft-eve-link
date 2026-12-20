"""Tests for live and cached schema provider initialization."""

import asyncio
from pathlib import Path

import pytest

from pfmsoft.eve_link.protocols import HttpRequest, HttpResponse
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
    assert len(transport.requests) == 3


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
