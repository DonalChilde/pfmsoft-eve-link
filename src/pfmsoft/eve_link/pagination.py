"""Pagination protocols and X-Pages collection."""

import asyncio
from datetime import datetime
from email.utils import parsedate_to_datetime
from typing import Protocol, cast

from pfmsoft.eve_link.errors import EveLinkError
from pfmsoft.eve_link.protocols import (
    HttpRequest,
    HttpResponse,
    ManagedPageSender,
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


def _page_metadata(response: HttpResponse, *, page: int) -> tuple[int, datetime]:
    headers = {key.lower(): value for key, value in response.headers.items()}
    raw_pages = headers.get("x-pages")
    if raw_pages is None:
        raise PaginationError(f"Page {page} has missing or invalid X-Pages metadata")
    try:
        page_count = int(raw_pages)
    except ValueError as error:
        raise PaginationError(f"Page {page} has invalid X-Pages metadata") from error
    if page_count < 0 or (
        page_count == 0
        and (page != 1 or not isinstance(response.data, list) or response.data)
    ):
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
    return page_count, last_modified


class XPagesCollector:
    """Collect one complete X-Pages response under page 1 metadata."""

    def __init__(
        self,
        *,
        transport: _PageTransport,
        max_in_flight: int = 10,
        max_restarts: int = 2,
    ) -> None:
        """Create a collector using a protocol-compatible transport."""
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
            mismatch: str | None = None
            for page_number in range(2, page_count + 1):
                page = await fetch(page_number)
                other_count, other_modified = _page_metadata(page, page=page_number)
                page_data: object = page.data
                if not isinstance(page_data, list):
                    raise PaginationError(
                        f"X-Pages page {page_number} did not contain a JSON array"
                    )
                if (other_count, other_modified) != (page_count, last_modified):
                    mismatch = (
                        f"page {page_number} metadata differs from page 1 "
                        f"(X-Pages {other_count} vs {page_count}; "
                        f"Last-Modified {other_modified} vs {last_modified})"
                    )
                    break
                combined.extend(cast(list[object], page_data))

            if mismatch is None:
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
            await asyncio.sleep(retry_delay(attempt))
        raise PaginationError("X-Pages collection ended without a complete result")
