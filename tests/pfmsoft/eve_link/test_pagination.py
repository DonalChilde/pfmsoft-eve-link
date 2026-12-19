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
        assert [item.query["page"] for item in transport.requests] == [1, 2, 3, 1]
        assert response.headers["cache-control"] == "max-age=60"
        assert response.page_count == 3

    asyncio.run(scenario())


def test_page_count_change_restarts_collection_once() -> None:
    """A changed X-Pages count restarts the collection once."""

    async def scenario() -> None:
        class ChangingPageTransport(_PageTransport):
            def __init__(self) -> None:
                super().__init__()
                self.calls: dict[int, int] = {}

            async def send(self, request: HttpRequest) -> HttpResponse:
                page = int(request.query["page"])
                self.calls[page] = self.calls.get(page, 0) + 1
                if page == 1 and self.calls[page] == 1:
                    return HttpResponse(
                        status=200,
                        data=[{"id": 1}],
                        headers={
                            "x-pages": "3",
                            "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
                        },
                    )
                if page == 1:
                    return HttpResponse(
                        status=200,
                        data=[{"id": 1}],
                        headers={
                            "x-pages": "2",
                            "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
                        },
                    )
                if page == 2:
                    return HttpResponse(status=200, data=[{"id": 2}], headers={})
                return HttpResponse(status=200, data=[{"id": 3}], headers={})

        transport = ChangingPageTransport()
        collector = XPagesCollector(transport=transport, max_restarts=2)
        response = await collector.collect(
            HttpRequest(
                method="GET",
                url="https://esi.evetech.net/markets/10000002/orders",
            )
        )

        assert response.page_count == 2
        assert response.data == [{"id": 1}, {"id": 2}]
        assert transport.calls[1] >= 2

    asyncio.run(scenario())


def test_last_modified_mismatch_restarts_collection() -> None:
    """A mismatched page 1 Last-Modified restarts the collection."""

    async def scenario() -> None:
        class MismatchedTransport(_PageTransport):
            def __init__(self) -> None:
                super().__init__()
                self.calls = 0

            async def send(self, request: HttpRequest) -> HttpResponse:
                page = int(request.query["page"])
                if page == 1:
                    self.calls += 1
                    return HttpResponse(
                        status=200,
                        data=[{"id": 1}],
                        headers={
                            "x-pages": "2",
                            "last-modified": (
                                "Wed, 21 Oct 2015 07:28:00 GMT"
                                if self.calls == 1
                                else "Wed, 21 Oct 2015 07:29:00 GMT"
                            ),
                        },
                    )
                return HttpResponse(status=200, data=[{"id": 2}], headers={})

        collector = XPagesCollector(
            transport=MismatchedTransport(),
            max_restarts=2,
        )
        response = await collector.collect(
            HttpRequest(
                method="GET",
                url="https://esi.evetech.net/markets/10000002/orders",
            )
        )

        assert response.page_count == 2
        assert response.data == [{"id": 1}, {"id": 2}]

    asyncio.run(scenario())


def test_restart_limit_fails_explicitly() -> None:
    """Unstable page counts fail after the configured restart limit."""

    async def scenario() -> None:
        class UnstableTransport(_PageTransport):
            def __init__(self) -> None:
                super().__init__()
                self.calls = 0

            async def send(self, request: HttpRequest) -> HttpResponse:
                page = int(request.query["page"])
                if page == 1:
                    self.calls += 1
                    return HttpResponse(
                        status=200,
                        data=[{"id": 1}],
                        headers={"x-pages": str(2 + (self.calls % 2))},
                    )
                return HttpResponse(status=200, data=[{"id": 2}], headers={})

        collector = XPagesCollector(
            transport=UnstableTransport(),
            max_restarts=1,
        )
        with pytest.raises(PaginationError, match="restart"):
            await collector.collect(
                HttpRequest(
                    method="GET",
                    url="https://esi.evetech.net/markets/10000002/orders",
                )
            )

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
