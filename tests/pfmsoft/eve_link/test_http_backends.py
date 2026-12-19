"""Tests for rewrite HTTP and cache backend adapters."""

import asyncio
from datetime import UTC, datetime
from pathlib import Path

import msgspec
import pytest
from diskcache_oxide import Timeout

from pfmsoft.eve_link.http import (
    CacheBackendError,
    CachedHttpResponse,
    DiskCacheBackend,
    HttpBackendError,
    HttpTransportAdapter,
)
from pfmsoft.eve_link.protocols import HttpRequest


def test_disk_cache_round_trips_typed_cached_response(tmp_path: Path) -> None:
    """The cache adapter stores and retrieves structured values by string key."""

    async def scenario() -> None:
        cache = DiskCacheBackend(
            directory=tmp_path / "cache",
            serializer=lambda value: b"serialized:" + str(value).encode(),
            deserializer=lambda value: value.removeprefix(b"serialized:").decode(),
            expire_seconds=30,
        )
        await cache.set("esi:status", {"status": "ok"})

        assert await cache.get("esi:status") == "{'status': 'ok'}"
        await cache.close()

    asyncio.run(scenario())


def test_http_adapter_send_uses_async_client(monkeypatch, tmp_path: Path) -> None:
    """The production transport adapter disables redirects and closes its client."""
    sent: list[tuple[str, str]] = []

    class _FakeAsyncClient:
        def __init__(self, **kwargs: object) -> None:
            assert kwargs["follow_redirects"] is False
            self.kwargs = kwargs

        async def request(self, method: str, url: str, **kwargs: object) -> object:
            sent.append((method, url))
            return _FakeResponse()

        async def aclose(self) -> None:
            return None

    class _FakeResponse:
        status_code = 200
        headers = {"content-type": "application/json"}

        def json(self) -> object:
            return {"status": "ok"}

    monkeypatch.setattr("pfmsoft.eve_link.http.AsyncClient", _FakeAsyncClient)

    async def scenario() -> None:
        transport = HttpTransportAdapter(
            timeout_seconds=60,
            user_agent="eve-link/1.0 (https://example.com)",
        )
        response = await transport.send(
            HttpRequest(method="GET", url="https://esi.evetech.net/status")
        )

        assert response.status == 200
        assert response.data == {"status": "ok"}
        await transport.close()

    asyncio.run(scenario())
    assert sent == [("GET", "https://esi.evetech.net/status")]


def test_http_adapter_reports_redirect_and_bodyless_response(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Redirects are explicit failures and 204 remains bodyless."""
    responses = iter([302, 204])

    class _FakeAsyncClient:
        def __init__(self, **kwargs: object) -> None:
            assert kwargs["follow_redirects"] is False

        async def request(self, method: str, url: str, **kwargs: object) -> object:
            return _FakeResponse(next(responses))

        async def aclose(self) -> None:
            return None

    class _FakeResponse:
        def __init__(self, status: int) -> None:
            self.status_code = status
            self.headers = {"location": "https://elsewhere.invalid"}

        def json(self) -> object:
            raise ValueError("redirect has no JSON body")

    monkeypatch.setattr("pfmsoft.eve_link.http.AsyncClient", _FakeAsyncClient)

    async def scenario() -> None:
        transport = HttpTransportAdapter(
            timeout_seconds=60,
            user_agent="eve-link/1.0 (https://example.com)",
        )
        try:
            await transport.send(
                HttpRequest(method="GET", url="https://esi.evetech.net/status")
            )
        except HttpBackendError as error:
            assert "302" in str(error)
            assert "not followed" in str(error)
        else:
            raise AssertionError("302 redirect was not reported")
        bodyless = await transport.send(
            HttpRequest(method="DELETE", url="https://esi.evetech.net/status")
        )
        assert bodyless.status == 204
        assert bodyless.data is None
        await transport.close()

    asyncio.run(scenario())


def test_typed_cached_response_round_trips_through_msgspec() -> None:
    """Cached response metadata uses UTC timestamps and typed bytes."""
    entry = CachedHttpResponse(
        status=200,
        headers={"etag": '"123"'},
        data={"status": "ok"},
        received_at=datetime(2026, 12, 19, tzinfo=UTC),
    )

    decoded = msgspec.json.decode(msgspec.json.encode(entry), type=CachedHttpResponse)

    assert decoded == entry


def test_cache_timeout_is_reported_explicitly(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Backend lock failures become explicit cache storage errors."""
    cache = DiskCacheBackend(directory=tmp_path / "cache")

    def fail_get(*args: object, **kwargs: object) -> object:
        raise Timeout("cache lock timed out")

    class _FailingCache:
        def get(self, *args: object, **kwargs: object) -> object:
            return fail_get(*args, **kwargs)

        def close(self) -> None:
            return None

    monkeypatch.setattr(cache, "_cache", _FailingCache())

    async def scenario() -> None:
        with pytest.raises(CacheBackendError, match="Unable to read"):
            await cache.get("esi:status")
        await cache.close()

    asyncio.run(scenario())
