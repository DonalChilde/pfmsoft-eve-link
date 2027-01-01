"""Pagination protocols and X-Pages collection."""

import asyncio
from email.utils import parsedate_to_datetime
from typing import Protocol, cast

from whenever import Instant

from pfmsoft.eve_link._timestamps import as_instant
from pfmsoft.eve_link.errors import EveLinkError
from pfmsoft.eve_link.progress import PageProgress
from pfmsoft.eve_link.protocols import (
    HttpRequest,
    HttpResponse,
    ManagedPageSender,
    PageProgressCallback,
    PageSender,
)
from pfmsoft.eve_link.retry import retry_delay


class PaginationError(EveLinkError):
    """Report an incomplete or invalid paginated HTTP result."""


class PaginationRateLimit(PaginationError):
    """Preserve a rate-limited page response for the request coordinator."""

    def __init__(self, response: HttpResponse) -> None:
        """Record the response without publishing any partial collection."""
        self.response = response
        super().__init__(f"X-Pages collection received HTTP {response.status}")


class _PageTransport(Protocol):
    async def send(self, request: HttpRequest) -> HttpResponse: ...


def _page_metadata(response: HttpResponse, *, page: int) -> tuple[int, Instant]:
    headers = {key.lower(): value for key, value in response.headers.items()}
    raw_pages = headers.get("x-pages")
    if raw_pages is None:
        raise PaginationError(f"Page {page} has missing or invalid X-Pages metadata")
    try:
        page_count = int(raw_pages)
    except ValueError as error:
        raise PaginationError(f"Page {page} has invalid X-Pages metadata") from error
    invalid_zero_page = page_count == 0
    if invalid_zero_page:
        page_data: object = response.data
        if page != 1 or not isinstance(page_data, list):
            invalid_zero_page = True
        else:
            invalid_zero_page = bool(cast(list[object], page_data))
    if page_count < 0 or invalid_zero_page:
        raise PaginationError(f"Page {page} has missing or invalid X-Pages metadata")
    try:
        last_modified = parsedate_to_datetime(headers.get("last-modified", ""))
    except (TypeError, ValueError, OverflowError) as error:
        raise PaginationError(
            f"Page {page} has missing or invalid Last-Modified metadata"
        ) from error
    if last_modified.utcoffset() is None:
        raise PaginationError(
            f"Page {page} has missing or invalid Last-Modified metadata"
        )
    return page_count, as_instant(last_modified)


class XPagesCollector:
    """Collect a consistent X-Pages response in page order.

    All pages must return HTTP 200 JSON arrays with matching `X-Pages` and
    `Last-Modified` metadata. Page 1 is fetched again to verify consistency before
    returning. Metadata changes restart the collection up to `max_restarts`
    times (two by default); incomplete collections raise `PaginationError`.
    """

    def __init__(
        self,
        *,
        transport: _PageTransport,
        max_in_flight: int = 10,
        max_restarts: int = 2,
    ) -> None:
        """Create a collector with bounded page sends and consistency restarts.

        Args:
            transport: Transport used for individual page attempts.
            max_in_flight: Positive maximum number of concurrent page tasks.
            max_restarts: Non-negative number of consistency restarts.
        """
        if type(max_in_flight) is not int or max_in_flight <= 0:
            raise ValueError("max_in_flight must be a positive integer")
        self._transport = transport
        self._max_in_flight = max_in_flight
        if type(max_restarts) is not int or max_restarts < 0:
            raise ValueError("max_restarts must be a non-negative integer")
        self._max_restarts = max_restarts

    async def collect(self, request: HttpRequest) -> HttpResponse:
        """Fetch page 1 first, then every advertised remaining page."""

        async def send_page(page: HttpRequest, sender: PageSender) -> HttpResponse:
            return await sender(page)

        return await self.collect_with_sender(request, send_page=send_page)

    async def collect_with_sender(
        self, request: HttpRequest, *, send_page: ManagedPageSender
    ) -> HttpResponse:
        """Collect pages, delegating each send to the provided coordinator."""
        return await self._collect(request, send_page=send_page, on_progress=None)

    async def collect_with_progress(
        self,
        request: HttpRequest,
        *,
        send_page: ManagedPageSender,
        on_progress: PageProgressCallback,
    ) -> HttpResponse:
        """Collect pages while reporting current attempt counts and phase.

        Verification fetches are not counted as completed pages; a consistency
        restart replaces the previous attempt's counts. Subclasses overriding
        `collect` or `collect_with_sender` should override this method explicitly
        to opt into facade page progress without bypassing their custom workflow.
        """
        return await self._collect(
            request, send_page=send_page, on_progress=on_progress
        )

    def _supports_progress(self, *, managed: bool) -> bool:
        """Avoid bypassing subclass overrides that predate progress support."""
        if (
            getattr(self.collect_with_progress, "__func__", None)
            is not XPagesCollector.collect_with_progress
        ):
            return True
        if (
            getattr(self.collect_with_sender, "__func__", None)
            is not XPagesCollector.collect_with_sender
        ):
            return False
        return managed or (
            getattr(self.collect, "__func__", None) is XPagesCollector.collect
        )

    async def _collect(
        self,
        request: HttpRequest,
        *,
        send_page: ManagedPageSender,
        on_progress: PageProgressCallback | None,
    ) -> HttpResponse:

        async def fetch(page: int) -> HttpResponse:
            response = await send_page(
                HttpRequest(
                    method=request.method,
                    url=request.url,
                    headers=dict(request.headers),
                    query={**request.query, "page": page},
                    body=request.body,
                ),
                self._transport.send,
            )
            if response.status in (420, 429) or (
                response.status == 520 and response.monolith_retry_after is not None
            ):
                raise PaginationRateLimit(response)
            if response.status != 200:
                raise PaginationError(
                    f"X-Pages collection failed on page {page} "
                    f"with HTTP status {response.status}"
                )
            return response

        for attempt in range(self._max_restarts + 1):
            first = await fetch(1)
            page_count, last_modified = _page_metadata(first, page=1)
            first_data: object = first.data
            if not isinstance(first_data, list):
                raise PaginationError("X-Pages page 1 did not contain a JSON array")
            combined = list(cast(list[object], first_data))
            pages_completed = int(page_count > 0)
            if on_progress is not None:
                on_progress(
                    PageProgress(
                        total=page_count, completed=pages_completed, phase="collecting"
                    )
                )
            mismatch: str | None = None

            async def fetch_checked(
                page_number: int,
                *,
                expected_count: int = page_count,
                expected_modified: Instant = last_modified,
            ) -> tuple[list[object] | None, str | None]:
                nonlocal pages_completed
                page = await fetch(page_number)
                other_count, other_modified = _page_metadata(page, page=page_number)
                page_data: object = page.data
                if not isinstance(page_data, list):
                    raise PaginationError(
                        f"X-Pages page {page_number} did not contain a JSON array"
                    )
                if (other_count, other_modified) != (
                    expected_count,
                    expected_modified,
                ):
                    return (
                        None,
                        (
                            f"page {page_number} metadata differs from page 1 "
                            f"(X-Pages {other_count} vs {expected_count}; "
                            f"Last-Modified {other_modified} vs {expected_modified})"
                        ),
                    )
                pages_completed += 1
                if on_progress is not None:
                    on_progress(
                        PageProgress(
                            total=expected_count,
                            completed=pages_completed,
                            phase="collecting",
                        )
                    )
                return cast(list[object], page_data), None

            page_numbers = range(2, page_count + 1)
            for chunk_start in range(0, len(page_numbers), self._max_in_flight):
                numbers = tuple(
                    page_numbers[chunk_start : chunk_start + self._max_in_flight]
                )
                tasks = {
                    page_number: asyncio.create_task(fetch_checked(page_number))
                    for page_number in numbers
                }
                completed: dict[int, list[object]] = {}
                pending = set(tasks.values())
                try:
                    while pending and mismatch is None:
                        done, pending = await asyncio.wait(
                            pending, return_when=asyncio.FIRST_COMPLETED
                        )
                        for task in done:
                            page_data, page_mismatch = task.result()
                            if page_mismatch is not None:
                                mismatch = page_mismatch
                                break
                            assert page_data is not None
                            page_number = next(
                                number
                                for number, candidate in tasks.items()
                                if candidate is task
                            )
                            completed[page_number] = page_data
                finally:
                    for task in tasks.values():
                        if not task.done():
                            task.cancel()
                    await asyncio.gather(*tasks.values(), return_exceptions=True)
                if mismatch is not None:
                    break
                for page_number in numbers:
                    combined.extend(completed[page_number])

            if mismatch is None:
                if on_progress is not None:
                    on_progress(
                        PageProgress(
                            total=page_count,
                            completed=pages_completed,
                            phase="verifying",
                        )
                    )
                recheck = await fetch(1)
                checked_count, checked_modified = _page_metadata(recheck, page=1)
                if (checked_count, checked_modified) == (page_count, last_modified):
                    return HttpResponse(
                        status=first.status,
                        data=combined,
                        headers=dict(first.headers),
                        received_at=first.received_at,
                        page_count=page_count,
                    )
                mismatch = (
                    f"page 1 recheck metadata changed "
                    f"(X-Pages {page_count} vs {checked_count}; "
                    f"Last-Modified {last_modified} vs {checked_modified})"
                )
            if attempt == self._max_restarts:
                raise PaginationError(
                    f"X-Pages collection reached restart limit: {mismatch}"
                )
            if on_progress is not None:
                on_progress(
                    PageProgress(
                        total=page_count,
                        completed=pages_completed,
                        phase="restarting",
                    )
                )
            await asyncio.sleep(retry_delay(attempt))
        raise PaginationError("X-Pages collection ended without a complete result")
