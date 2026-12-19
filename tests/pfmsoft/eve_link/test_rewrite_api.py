"""Tests for the eve-link rewrite public facade boundary."""

import asyncio
from collections.abc import AsyncIterator
from pathlib import Path

import pytest

from pfmsoft.eve_link.api import EveLink
from pfmsoft.eve_link.configuration import (
    EveLinkSettings,
    LoggingSettings,
    SchedulerSettings,
)
from pfmsoft.eve_link.models import EsiRequest, EsiSuccess
from pfmsoft.eve_link.protocols import HttpRequest, HttpResponse


class _FakeTransport:
    """Minimal replaceable HTTP transport for facade tests."""

    def __init__(self) -> None:
        self.requests: list[HttpRequest] = []
        self.closed = False

    async def send(self, request: HttpRequest) -> HttpResponse:
        self.requests.append(request)
        await asyncio.sleep(0)
        return HttpResponse(
            status=200, data={"operation_id": request.method}, headers={}
        )

    async def close(self) -> None:
        self.closed = True


def test_run_accepts_request_and_records_effective_settings_snapshot(
    tmp_path: Path,
) -> None:
    """A facade uses supplied backends and captures settings at construction."""

    async def scenario() -> None:
        transport = _FakeTransport()
        settings = EveLinkSettings(
            application_directory=tmp_path,
            scheduler=SchedulerSettings(max_in_flight=2, starts_per_minute=30),
            logging=LoggingSettings(level="INFO"),
        )
        eve_link = EveLink(settings=settings, transport=transport)

        settings.scheduler.max_in_flight = 99
        job = eve_link.run(EsiRequest(operation_id="GetStatus"))
        results = [result async for result in job.results()]

        assert len(results) == 1
        assert results[0].input_index == 0
        assert isinstance(results[0].result, EsiSuccess)
        assert eve_link.settings.scheduler.max_in_flight == 2
        assert transport.requests[0].url.endswith("/GetStatus")
        assert job.progress.accepted == 1
        assert job.progress.completed == 1

    asyncio.run(scenario())


def test_run_stream_accepts_async_iterable(tmp_path: Path) -> None:
    """Single and streamed collection inputs use the same public workflow."""

    async def scenario() -> None:
        transport = _FakeTransport()
        eve_link = EveLink(
            settings=EveLinkSettings(
                application_directory=tmp_path,
                scheduler=SchedulerSettings(),
                logging=LoggingSettings(),
            ),
            transport=transport,
        )

        async def inputs() -> AsyncIterator[dict[str, object]]:
            yield {"operation_id": "GetStatus"}
            yield {"operation_id": "GetMarketsRegionIdHistory"}

        job = eve_link.run(inputs())
        results = [result async for result in job.results()]

        assert [result.input_index for result in results] == [0, 1]
        assert len(transport.requests) == 2

    asyncio.run(scenario())


def test_close_rejects_new_jobs_and_closes_created_transport(
    tmp_path: Path,
) -> None:
    """Facade closure stops new work and closes facade-owned resources."""

    async def scenario() -> None:
        transport = _FakeTransport()
        eve_link = EveLink(
            settings=EveLinkSettings(
                application_directory=tmp_path,
                scheduler=SchedulerSettings(),
                logging=LoggingSettings(),
            ),
            transport=transport,
            transport_owned=True,
        )

        await eve_link.close()

        assert transport.closed
        with pytest.raises(RuntimeError, match="closed"):
            eve_link.run({"operation_id": "GetStatus"})

    asyncio.run(scenario())
