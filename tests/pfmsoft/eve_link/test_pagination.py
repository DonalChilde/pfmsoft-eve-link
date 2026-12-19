"""Tests for rewrite pagination workflows."""

import asyncio

import pytest

from pfmsoft.eve_link.pagination import PaginationError, XPagesCollector
from pfmsoft.eve_link.protocols import HttpRequest, HttpResponse


class _PageTransport:
    def __init__(self) -> None:
        self.requests: list[HttpRequest] = []

    async def send(self, request: HttpRequest) -> HttpResponse:
        self.requests.append(request)
        page = int(request.query["page"])
        if page == 1:
            return HttpResponse(
                status=200,
                data=[{"id": 1}],
                headers={"x-pages": "3", "cache-control": "max-age=60"},
            )
        if page == 2:
            return HttpResponse(status=200, data=[{"id": 2}], headers={})
        return HttpResponse(status=200, data=[{"id": 3}], headers={})

    async def close(self) -> None:
        return None


def test_collects_all_x_pages_with_page_parameter() -> None:
    """Page 1's X-Pages header determines and bounds the complete collection."""

    async def scenario() -> None:
        transport = _PageTransport()
        collector = XPagesCollector(transport=transport)
        request = HttpRequest(
            method="GET",
            url="https://esi.evetech.net/markets/10000002/orders",
            query={"type_id": 34},
        )

        response = await collector.collect(request)

        assert response.status == 200
        assert response.data == [{"id": 1}, {"id": 2}, {"id": 3}]
        assert [item.query["page"] for item in transport.requests] == [1, 2, 3]
        assert response.headers["cache-control"] == "max-age=60"
        assert response.page_count == 3

    asyncio.run(scenario())


def test_missing_x_pages_fails_explicitly() -> None:
    """Page 1 without X-Pages cannot produce a claimed complete result."""

    async def scenario() -> None:
        class MissingPagesTransport(_PageTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                return HttpResponse(status=200, data=[{"id": 1}], headers={})

        collector = XPagesCollector(transport=MissingPagesTransport())
        with pytest.raises(PaginationError, match="X-Pages"):
            await collector.collect(
                HttpRequest(
                    method="GET",
                    url="https://esi.evetech.net/markets/10000002/orders",
                )
            )

    asyncio.run(scenario())


def test_failed_page_does_not_publish_partial_collection() -> None:
    """A page failure is returned as an error instead of partial success."""

    async def scenario() -> None:
        class FailedPageTransport(_PageTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                if int(request.query["page"]) == 2:
                    return HttpResponse(
                        status=500, data={"error": "failed"}, headers={}
                    )
                return await super().send(request)

        collector = XPagesCollector(transport=FailedPageTransport())
        with pytest.raises(PaginationError, match="page 2"):
            await collector.collect(
                HttpRequest(
                    method="GET",
                    url="https://esi.evetech.net/markets/10000002/orders",
                )
            )

    asyncio.run(scenario())
