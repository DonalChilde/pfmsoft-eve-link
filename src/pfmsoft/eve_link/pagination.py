"""Pagination protocols and X-Pages collection."""

from pfmsoft.eve_link.errors import EveLinkError
from pfmsoft.eve_link.protocols import HttpRequest, HttpResponse


class PaginationError(EveLinkError):
    """Report an incomplete or invalid paginated HTTP result."""


class XPagesCollector:
    """Collect one complete X-Pages response under page 1 metadata."""

    def __init__(
        self,
        *,
        transport: object,
        max_in_flight: int = 10,
    ) -> None:
        """Create a collector using a protocol-compatible transport."""
        if type(max_in_flight) is not int or max_in_flight <= 0:
            raise ValueError("max_in_flight must be a positive integer")
        self._transport = transport
        self._max_in_flight = max_in_flight

    async def collect(self, request: HttpRequest) -> HttpResponse:
        """Fetch page 1 first, then every advertised remaining page."""
        page_one = dict(request.query)
        page_one["page"] = 1
        first = await self._transport.send(
            HttpRequest(
                method=request.method,
                url=request.url,
                headers=dict(request.headers),
                query=page_one,
                body=request.body,
            )
        )
        if first.status != 200:
            raise PaginationError(
                f"X-Pages collection failed on page 1 with HTTP status {first.status}"
            )

        headers = {key.lower(): value for key, value in first.headers.items()}
        raw_pages = headers.get("x-pages")
        if raw_pages is None:
            raise PaginationError("X-Pages collection response omitted X-Pages")
        try:
            page_count = int(raw_pages)
        except (TypeError, ValueError) as error:
            raise PaginationError(
                "X-Pages collection has invalid X-Pages metadata"
            ) from error
        if page_count < 1:
            raise PaginationError("X-Pages collection has invalid X-Pages metadata")
        if not isinstance(first.data, list):
            raise PaginationError("X-Pages page 1 did not contain a JSON array")

        combined = list(first.data)
        for page_number in range(2, page_count + 1):
            page_query = dict(request.query)
            page_query["page"] = page_number
            page = await self._transport.send(
                HttpRequest(
                    method=request.method,
                    url=request.url,
                    headers=dict(request.headers),
                    query=page_query,
                    body=request.body,
                )
            )
            if page.status != 200:
                raise PaginationError(
                    f"X-Pages collection failed on page {page_number} "
                    f"with HTTP status {page.status}"
                )
            if not isinstance(page.data, list):
                raise PaginationError(
                    f"X-Pages page {page_number} did not contain a JSON array"
                )
            combined.extend(page.data)

        if len(combined) == 0:
            return HttpResponse(
                status=first.status,
                data=[],
                headers=dict(first.headers),
            )
        return HttpResponse(
            status=first.status,
            data=combined,
            headers=dict(first.headers),
            page_count=page_count,
        )
