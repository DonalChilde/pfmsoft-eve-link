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
        restart_count = 0
        baseline_last_modified: str | None = None
        baseline_page_count: int | None = None
        while True:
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
            if baseline_page_count is None:
                baseline_page_count = page_count
            elif page_count != baseline_page_count:
                if restart_count >= self._max_restarts:
                    raise PaginationError(
                        "X-Pages collection reached restart limit after page-count change"
                    )
                baseline_page_count = page_count
                baseline_last_modified = last_modified
                restart_count += 1
                continue
            if not isinstance(first.data, list):
                raise PaginationError("X-Pages page 1 did not contain a JSON array")

            last_modified = headers.get("last-modified")
            if baseline_last_modified is None:
                baseline_last_modified = last_modified
            elif last_modified != baseline_last_modified:
                if restart_count >= self._max_restarts:
                    raise PaginationError(
                        "X-Pages collection reached restart limit after Last-Modified mismatch"
                    )
                baseline_last_modified = last_modified
                restart_count += 1
                continue

            combined = list(first.data)
            mismatch = False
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
                page_headers = {
                    key.lower(): value for key, value in page.headers.items()
                }
                if baseline_last_modified is not None and page_headers.get(
                    "last-modified"
                ) not in (
                    None,
                    baseline_last_modified,
                ):
                    mismatch = True
                combined.extend(page.data)

            if mismatch:
                if restart_count >= self._max_restarts:
                    raise PaginationError(
                        "X-Pages collection reached restart limit after page mismatch"
                    )
                restart_count += 1
                continue
            recheck = await self._transport.send(
                HttpRequest(
                    method=request.method,
                    url=request.url,
                    headers=dict(request.headers),
                    query={**dict(request.query), "page": 1},
                    body=request.body,
                )
            )
            if recheck.status == 200:
                recheck_headers = {
                    key.lower(): value for key, value in recheck.headers.items()
                }
                recheck_pages = recheck_headers.get("x-pages")
                try:
                    recheck_count = (
                        int(recheck_pages) if recheck_pages is not None else page_count
                    )
                except TypeError, ValueError:
                    recheck_count = page_count
                if recheck_count != page_count:
                    if restart_count >= self._max_restarts:
                        raise PaginationError(
                            "X-Pages collection reached restart limit after page-count change"
                        )
                    restart_count += 1
                    continue
            return HttpResponse(
                status=first.status,
                data=combined,
                headers=dict(first.headers),
                page_count=page_count,
            )
