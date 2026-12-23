"""Benchmark representative rewrite workloads without network access."""

import argparse
import asyncio
import json
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from pfmsoft.eve_link.api import EveLink
from pfmsoft.eve_link.http import DiskCacheBackend
from pfmsoft.eve_link.models import EsiRequest
from pfmsoft.eve_link.pagination import XPagesCollector
from pfmsoft.eve_link.protocols import HttpRequest, HttpResponse
from pfmsoft.eve_link.schema.operation_index import (
    OperationIndex,
    build_operation_index,
)
from pfmsoft.eve_link.settings import EveLinkSettings, get_settings


@dataclass(slots=True, kw_only=True)
class BenchmarkResult:
    """Elapsed seconds and request count for one local workload."""

    name: str
    elapsed_seconds: float
    requests: int


class BenchmarkTransport:
    """Return deterministic paged responses while counting requests."""

    def __init__(self, *, page_count: int) -> None:
        """Initialize one deterministic page-count fixture."""
        self.page_count = page_count
        self.requests = 0

    async def send(self, request: HttpRequest) -> HttpResponse:
        """Return one synthetic ESI response."""
        self.requests += 1
        page_value = request.query.get("page", 1)
        page = page_value if isinstance(page_value, int) else int(str(page_value))
        return HttpResponse(
            status=200,
            data=[{"page": page}],
            headers={
                "x-pages": str(self.page_count),
                "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
                "cache-control": "max-age=60",
            },
        )

    async def close(self) -> None:
        """Release no resources."""
        return


def operation_index() -> OperationIndex:
    """Return one indexed status operation and one X-Pages operation."""
    return build_operation_index(
        {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
                "/status/": {
                    "get": {
                        "operationId": "GetStatus",
                        "responses": {"200": {"description": "ok"}},
                    }
                },
                "/benchmark/": {
                    "get": {
                        "operationId": "GetBenchmarkMiss",
                        "parameters": [
                            {
                                "name": "request_id",
                                "in": "query",
                                "schema": {"type": "integer"},
                            }
                        ],
                        "responses": {"200": {"description": "ok"}},
                    }
                },
                "/orders/": {
                    "get": {
                        "operationId": "GetOrders",
                        "parameters": [
                            {
                                "name": "page",
                                "in": "query",
                                "schema": {"type": "integer"},
                            }
                        ],
                        "responses": {"200": {"headers": {"X-Pages": {}}}},
                    }
                },
            },
        }
    )


def settings(directory: Path) -> EveLinkSettings:
    """Use non-network-limited scheduler settings for local timing."""
    return replace(
        get_settings(directory),
        max_in_flight=20,
        starts_per_minute=60_000,
    )


async def one_page(directory: Path) -> BenchmarkResult:
    """Benchmark one ordinary request."""
    transport = BenchmarkTransport(page_count=1)
    eve_link = EveLink(
        settings=settings(directory),
        transport=transport,
        schema_index=operation_index(),
    )
    started = perf_counter()
    [
        result
        async for result in eve_link.run(EsiRequest(operation_id="GetStatus")).results()
    ]
    return BenchmarkResult(
        name="one-page",
        elapsed_seconds=perf_counter() - started,
        requests=transport.requests,
    )


async def many_pages(directory: Path, *, pages: int) -> BenchmarkResult:
    """Benchmark one complete bounded-concurrency X-Pages collection."""
    transport = BenchmarkTransport(page_count=pages)
    eve_link = EveLink(
        settings=settings(directory),
        transport=transport,
        paginator=XPagesCollector(transport=transport, max_in_flight=20),
        schema_index=operation_index(),
    )
    started = perf_counter()
    [
        result
        async for result in eve_link.run(EsiRequest(operation_id="GetOrders")).results()
    ]
    return BenchmarkResult(
        name=f"{pages}-pages",
        elapsed_seconds=perf_counter() - started,
        requests=transport.requests,
    )


async def cache_miss(directory: Path, *, requests: int) -> BenchmarkResult:
    """Benchmark independent persistent-cache misses."""
    transport = BenchmarkTransport(page_count=1)
    cache = DiskCacheBackend(directory=directory / "cache")
    eve_link = EveLink(
        settings=settings(directory),
        transport=transport,
        cache=cache,
        schema_index=operation_index(),
    )
    started = perf_counter()
    [
        result
        async for result in eve_link.run(
            EsiRequest(
                operation_id="GetBenchmarkMiss",
                query_parameters={"request_id": index},
            )
            for index in range(requests)
        ).results()
    ]
    await cache.close()
    return BenchmarkResult(
        name=f"{requests}-cache-misses",
        elapsed_seconds=perf_counter() - started,
        requests=transport.requests,
    )


async def run_benchmarks(*, pages: int, misses: int) -> list[BenchmarkResult]:
    """Run all representative local workloads."""
    with TemporaryDirectory() as directory:
        root = Path(directory)
        return [
            await one_page(root),
            await many_pages(root, pages=pages),
            await cache_miss(root, requests=misses),
        ]


def main() -> None:
    """Run the synthetic rewrite benchmark and print compact JSON."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--pages", type=int, default=100)
    parser.add_argument("--misses", type=int, default=100)
    arguments = parser.parse_args()
    if arguments.pages <= 0 or arguments.misses <= 0:
        parser.error("counts must be positive")
    results = asyncio.run(
        run_benchmarks(pages=arguments.pages, misses=arguments.misses)
    )
    print(json.dumps([asdict(result) for result in results], indent=2))


if __name__ == "__main__":
    main()
