"""Tests for rewrite pagination workflows."""

import asyncio
from datetime import UTC, datetime

import pytest

from pfmsoft.eve_link.pagination import (
    PaginationError,
    PaginationRateLimit,
    XPagesCollector,
)
from pfmsoft.eve_link.protocols import HttpRequest, HttpResponse


def _page_number(request: HttpRequest) -> int:
    value = request.query["page"]
    if isinstance(value, str):
        return int(value)
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    raise AssertionError(f"unexpected page value: {value!r}")


def test_collection_restarts_back_off_before_refetching(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Consistency retries use increasing delays and stop after the final attempt."""

    async def scenario() -> None:
        delays: list[float] = []

        async def record_sleep(delay: float) -> None:
            delays.append(delay)

        def minimum_delay(lower: float, upper: float) -> float:
            return lower

        monkeypatch.setattr(asyncio, "sleep", record_sleep)
        monkeypatch.setattr("random.uniform", minimum_delay)

        class ChangingTransport:
            def __init__(self) -> None:
                self.calls = 0

            async def send(self, request: HttpRequest) -> HttpResponse:
                self.calls += 1
                revision = "28" if self.calls % 2 else "29"
                return HttpResponse(
                    status=200,
                    data=[revision],
                    headers={
                        "x-pages": "1",
                        "last-modified": f"Wed, 21 Oct 2015 07:{revision}:00 GMT",
                    },
                )

        transport = ChangingTransport()
        with pytest.raises(PaginationError, match="restart limit"):
            await XPagesCollector(transport=transport, max_restarts=2).collect(
                HttpRequest(method="GET", url="https://example.test/")
            )
        assert transport.calls == 6
        assert delays == [0.5, 1.0]

    asyncio.run(scenario())


def test_cancellation_during_restart_backoff_stops_collection(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Cancellation during backoff cannot start another page request."""

    async def scenario() -> None:
        waiting = asyncio.Event()

        async def pause(delay: float) -> None:
            waiting.set()
            await asyncio.Event().wait()

        monkeypatch.setattr(asyncio, "sleep", pause)

        class ChangingTransport:
            def __init__(self) -> None:
                self.calls = 0

            async def send(self, request: HttpRequest) -> HttpResponse:
                self.calls += 1
                revision = "28" if self.calls == 1 else "29"
                return HttpResponse(
                    status=200,
                    data=[revision],
                    headers={
                        "x-pages": "1",
                        "last-modified": f"Wed, 21 Oct 2015 07:{revision}:00 GMT",
                    },
                )

        transport = ChangingTransport()
        task = asyncio.create_task(
            XPagesCollector(transport=transport).collect(
                HttpRequest(method="GET", url="https://example.test/")
            )
        )
        await asyncio.wait_for(waiting.wait(), timeout=1)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        assert transport.calls == 2

    asyncio.run(scenario())


class _PageTransport:
    def __init__(self) -> None:
        self.requests: list[HttpRequest] = []

    async def send(self, request: HttpRequest) -> HttpResponse:
        self.requests.append(request)
        page = _page_number(request)
        headers = {
            "x-pages": "3",
            "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
        }
        if page == 1:
            return HttpResponse(
                status=200,
                data=[{"id": 1}],
                headers={**headers, "cache-control": "max-age=60"},
            )
        if page == 2:
            return HttpResponse(status=200, data=[{"id": 2}], headers=headers)
        return HttpResponse(status=200, data=[{"id": 3}], headers=headers)

    async def close(self) -> None:
        return None


def test_x_pages_fetches_bounded_batches_and_preserves_order() -> None:
    """Later pages run concurrently but aggregate in ascending page order."""

    async def scenario() -> None:
        class OrderedTransport(_PageTransport):
            def __init__(self) -> None:
                super().__init__()
                self.active = 0
                self.maximum = 0
                self.page_one_calls = 0

            async def send(self, request: HttpRequest) -> HttpResponse:
                page = _page_number(request)
                if page == 1:
                    self.page_one_calls += 1
                    return HttpResponse(
                        status=200,
                        data=[1],
                        received_at=(
                            "2026-01-01T00:00:00.123456789Z"
                            if self.page_one_calls == 1
                            else "2026-01-01T00:01:00Z"
                        ),
                        headers={
                            "x-pages": "4",
                            "last-modified": "Wednesday, 21-Oct-15 07:28:00 GMT",
                        },
                    )
                self.active += 1
                self.maximum = max(self.maximum, self.active)
                await asyncio.sleep((5 - page) * 0.01)
                self.active -= 1
                return HttpResponse(
                    status=200,
                    data=[page],
                    headers={
                        "x-pages": "4",
                        "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
                    },
                )

        transport = OrderedTransport()
        response = await XPagesCollector(transport=transport, max_in_flight=2).collect(
            HttpRequest(method="GET", url="https://example.test/")
        )

        assert transport.maximum == 2
        assert response.data == [1, 2, 3, 4]
        assert response.received_at == "2026-01-01T00:00:00.123456789Z"

    asyncio.run(scenario())


def test_page_failure_cancels_outstanding_page_tasks() -> None:
    """A page failure stops the in-flight batch and later chunks."""

    async def scenario() -> None:
        third_started = asyncio.Event()
        third_cancelled = asyncio.Event()

        class FailingTransport(_PageTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                page = _page_number(request)
                if page == 1:
                    return HttpResponse(
                        status=200,
                        data=[1],
                        headers={
                            "x-pages": "4",
                            "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
                        },
                    )
                if page == 2:
                    await third_started.wait()
                    return HttpResponse(status=503, data=None, headers={})
                if page == 3:
                    third_started.set()
                    try:
                        await asyncio.Event().wait()
                    except asyncio.CancelledError:
                        third_cancelled.set()
                        raise
                raise AssertionError("page 4 should not be scheduled")

        with pytest.raises(PaginationError, match="page 2"):
            await XPagesCollector(
                transport=FailingTransport(), max_in_flight=2
            ).collect(HttpRequest(method="GET", url="https://example.test/"))
        assert third_cancelled.is_set()

    asyncio.run(scenario())


def test_cancelling_collection_cancels_and_drains_page_tasks() -> None:
    """Cancellation waits for all in-flight page requests to finish cleanup."""

    async def scenario() -> None:
        started = asyncio.Event()
        children: list[asyncio.Task[object]] = []
        cancelled: list[int] = []

        class BlockingTransport(_PageTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                page = _page_number(request)
                if page == 1:
                    return await super().send(request)
                current = asyncio.current_task()
                assert current is not None
                children.append(current)
                if len(children) == 2:
                    started.set()
                try:
                    await asyncio.Event().wait()
                finally:
                    cancelled.append(page)
                raise AssertionError("page should be cancelled")

        task = asyncio.create_task(
            XPagesCollector(transport=BlockingTransport()).collect(
                HttpRequest(method="GET", url="https://example.test/")
            )
        )
        try:
            await asyncio.wait_for(started.wait(), timeout=1)
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
            assert sorted(cancelled) == [2, 3]
            assert all(child.done() for child in children)
        finally:
            for child in children:
                child.cancel()
            await asyncio.gather(*children, return_exceptions=True)

    asyncio.run(scenario())


def test_metadata_mismatch_cancels_outstanding_page_tasks() -> None:
    """A consistency mismatch stops slower pages in the current batch."""

    async def scenario() -> None:
        third_cancelled = asyncio.Event()

        class MismatchedTransport(_PageTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                page = _page_number(request)
                if page == 1:
                    return HttpResponse(
                        status=200,
                        data=[1],
                        headers={
                            "x-pages": "3",
                            "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
                        },
                    )
                if page == 2:
                    return HttpResponse(
                        status=200,
                        data=[2],
                        headers={
                            "x-pages": "3",
                            "last-modified": "Wed, 21 Oct 2015 07:29:00 GMT",
                        },
                    )
                try:
                    await asyncio.Event().wait()
                except asyncio.CancelledError:
                    third_cancelled.set()
                    raise
                raise AssertionError("page 3 should be cancelled")

        with pytest.raises(PaginationError, match="restart limit"):
            await XPagesCollector(
                transport=MismatchedTransport(),
                max_in_flight=2,
                max_restarts=0,
            ).collect(HttpRequest(method="GET", url="https://example.test/"))
        assert third_cancelled.is_set()

    asyncio.run(scenario())


def test_monolith_page_response_is_preserved_for_coordinator() -> None:
    """A recognized 520 page is not reduced to a generic pagination failure."""

    async def scenario() -> None:
        response = HttpResponse(
            status=520,
            data={"error": "throttled"},
            headers={},
            monolith_retry_after=datetime.now(UTC).isoformat(),
            monolith_label="ConStopSpamming",
        )

        class LimitedTransport:
            async def send(self, request: HttpRequest) -> HttpResponse:
                return response

        with pytest.raises(PaginationRateLimit) as caught:
            await XPagesCollector(transport=LimitedTransport()).collect(
                HttpRequest(method="GET", url="https://example.test/")
            )
        assert caught.value.response is response

    asyncio.run(scenario())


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


@pytest.mark.parametrize(("data", "accepted"), [([], True), ([{"id": 1}], False)])
def test_zero_pages_requires_empty_page_one(data: list[object], accepted: bool) -> None:
    """Zero pages are a complete collection only when page 1 is empty."""

    async def scenario() -> None:
        class ZeroPageTransport(_PageTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(
                    status=200,
                    data=data,
                    headers={
                        "x-pages": "0",
                        "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
                    },
                )

        transport = ZeroPageTransport()
        collector = XPagesCollector(transport=transport)
        request = HttpRequest(method="GET", url="https://esi.evetech.net/orders")
        if accepted:
            response = await collector.collect(request)
            assert response.data == []
            assert response.page_count == 0
            assert [item.query["page"] for item in transport.requests] == [1, 1]
        else:
            with pytest.raises(PaginationError, match="X-Pages"):
                await collector.collect(request)

    asyncio.run(scenario())


def test_page_count_change_restarts_collection_once() -> None:
    """A changed X-Pages count restarts the collection once."""

    async def scenario() -> None:
        class ChangingPageTransport(_PageTransport):
            def __init__(self) -> None:
                super().__init__()
                self.calls: dict[int, int] = {}

            async def send(self, request: HttpRequest) -> HttpResponse:
                page = _page_number(request)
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
                    return HttpResponse(
                        status=200,
                        data=[{"id": 2}],
                        headers={
                            "x-pages": "3" if self.calls[1] == 1 else "2",
                            "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
                        },
                    )
                return HttpResponse(
                    status=200,
                    data=[{"id": 3}],
                    headers={
                        "x-pages": "3",
                        "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
                    },
                )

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
                page = _page_number(request)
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
                return HttpResponse(
                    status=200,
                    data=[{"id": 2}],
                    headers={
                        "x-pages": "2",
                        "last-modified": (
                            "Wed, 21 Oct 2015 07:28:00 GMT"
                            if self.calls == 1
                            else "Wed, 21 Oct 2015 07:29:00 GMT"
                        ),
                    },
                )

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
                page = _page_number(request)
                if page == 1:
                    self.calls += 1
                    return HttpResponse(
                        status=200,
                        data=[{"id": 1}],
                        headers={
                            "x-pages": str(2 + (self.calls % 2)),
                            "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
                        },
                    )
                return HttpResponse(
                    status=200,
                    data=[{"id": 2}],
                    headers={
                        "x-pages": str(2 + (self.calls % 2)),
                        "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
                    },
                )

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
                if _page_number(request) == 2:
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


@pytest.mark.parametrize(
    ("page_one", "later", "message"),
    [
        ({"x-pages": "2"}, {"x-pages": "2"}, "Last-Modified"),
        (
            {"x-pages": "2", "last-modified": "not-a-date"},
            {"x-pages": "2", "last-modified": "not-a-date"},
            "Last-Modified",
        ),
        (
            {"x-pages": "2", "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT"},
            {"last-modified": "Wed, 21 Oct 2015 07:28:00 GMT"},
            "X-Pages",
        ),
        (
            {"x-pages": "2", "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT"},
            {"x-pages": "2"},
            "Last-Modified",
        ),
    ],
)
def test_missing_or_invalid_pagination_metadata_fails(
    page_one: dict[str, str], later: dict[str, str], message: str
) -> None:
    """Every required page must carry valid pagination consistency metadata."""

    async def scenario() -> None:
        class InvalidMetadataTransport:
            async def send(self, request: HttpRequest) -> HttpResponse:
                page = _page_number(request)
                return HttpResponse(
                    status=200, data=[page], headers=page_one if page == 1 else later
                )

        collector = XPagesCollector(transport=InvalidMetadataTransport())
        with pytest.raises(PaginationError, match=message):
            await collector.collect(
                HttpRequest(method="GET", url="https://example.test/")
            )

    asyncio.run(scenario())


def test_changed_last_modified_on_recheck_restarts_collection() -> None:
    """A changed page-one validator cannot confirm the preceding aggregate."""

    async def scenario() -> None:
        class ChangedTransport:
            def __init__(self) -> None:
                self.calls = 0

            async def send(self, request: HttpRequest) -> HttpResponse:
                self.calls += 1
                revision = "28" if self.calls == 1 else "29"
                return HttpResponse(
                    status=200,
                    data=[revision],
                    headers={
                        "x-pages": "1",
                        "last-modified": f"Wed, 21 Oct 2015 07:{revision}:00 GMT",
                    },
                )

        transport = ChangedTransport()
        response = await XPagesCollector(transport=transport).collect(
            HttpRequest(method="GET", url="https://example.test/")
        )
        assert response.data == ["29"]
        assert transport.calls == 4

    asyncio.run(scenario())


@pytest.mark.parametrize("mismatch", ["count", "last-modified"])
def test_inconsistent_later_page_restarts_without_combining_attempts(
    mismatch: str,
) -> None:
    """A changed later page discards the entire first collection attempt."""

    async def scenario() -> None:
        class ChangingTransport:
            def __init__(self) -> None:
                self.pages: list[int] = []
                self.attempt = 0

            async def send(self, request: HttpRequest) -> HttpResponse:
                page = _page_number(request)
                self.pages.append(page)
                if page == 1:
                    self.attempt += 1
                first_attempt_page_two = self.attempt == 1 and page == 2
                return HttpResponse(
                    status=200,
                    data=[f"{self.attempt}:{page}"],
                    headers={
                        "x-pages": "3"
                        if first_attempt_page_two and mismatch == "count"
                        else "2",
                        "last-modified": (
                            "Wed, 21 Oct 2015 07:29:00 GMT"
                            if first_attempt_page_two and mismatch == "last-modified"
                            else "Wed, 21 Oct 2015 07:28:00 GMT"
                        ),
                    },
                )

        transport = ChangingTransport()
        response = await XPagesCollector(transport=transport).collect(
            HttpRequest(method="GET", url="https://example.test/")
        )
        assert transport.pages == [1, 2, 1, 2, 1]
        assert response.data == ["2:1", "2:2"]

    asyncio.run(scenario())


def test_failed_recheck_does_not_return_partial_success() -> None:
    """A failed final metadata check cannot certify a complete result."""

    async def scenario() -> None:
        class FailedCheckTransport:
            def __init__(self) -> None:
                self.calls = 0

            async def send(self, request: HttpRequest) -> HttpResponse:
                self.calls += 1
                return HttpResponse(
                    status=200 if self.calls == 1 else 503,
                    data=[1],
                    headers={
                        "x-pages": "1",
                        "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
                    },
                )

        with pytest.raises(PaginationError, match="503"):
            await XPagesCollector(transport=FailedCheckTransport()).collect(
                HttpRequest(method="GET", url="https://example.test/")
            )

    asyncio.run(scenario())
