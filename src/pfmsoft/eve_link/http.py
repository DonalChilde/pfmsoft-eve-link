"""Production HTTP and disk-cache backend adapters."""

import asyncio
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

import msgspec
from diskcache_oxide import Cache
from httpx2 import AsyncClient

from pfmsoft.eve_link.errors import EveLinkError
from pfmsoft.eve_link.protocols import HttpRequest, HttpResponse


class HttpBackendError(EveLinkError):
    """Report an HTTP transport or response decoding failure."""


class CacheBackendError(EveLinkError):
    """Report an explicit disk-cache storage failure."""


class CachedHttpResponse(msgspec.Struct, kw_only=True, frozen=True):
    """Typed HTTP response entry stored by the disk cache."""

    status: int
    headers: dict[str, str]
    data: object
    received_at: datetime
    expires_at: datetime | None = None


class DiskCacheBackend:
    """Asynchronous cache protocol adapter using diskcache-oxide."""

    def __init__(
        self,
        *,
        directory: str | Path,
        expire_seconds: int = 30 * 24 * 60 * 60,
        lock_timeout: float = 1.0,
        serializer: Callable[[object], bytes] | None = None,
        deserializer: Callable[[bytes], object] | None = None,
    ) -> None:
        """Open one cache handle for process-wide thread and worker reuse."""
        path = Path(directory)
        path.mkdir(parents=True, exist_ok=True)
        self._expire_seconds = expire_seconds
        self._serializer = serializer
        self._deserializer = deserializer
        self._cache = Cache(
            str(path),
            timeout=lock_timeout,
            size_limit=None,
            eviction_policy="none",
            pickle=False,
            on_decode_error="raise",
            durable=False,
        )

    def _encode(self, value: object) -> object:
        if self._serializer is not None:
            return self._serializer(value)
        return msgspec.msgpack.encode(value)

    def _decode(self, value: object) -> object:
        if not isinstance(value, bytes):
            raise CacheBackendError("Cached value is not encoded as bytes")
        if self._deserializer is not None:
            return self._deserializer(value)
        return msgspec.msgpack.decode(value)

    async def get(self, key: str) -> object | None:
        """Read a cache entry without converting an ordinary miss to a failure."""
        try:
            value = await asyncio.to_thread(self._cache.get, key, None)
        except Exception as error:
            raise CacheBackendError(
                f"Unable to read cache key '{key}': {error}"
            ) from error
        if value is None:
            return None
        try:
            return self._decode(value)
        except CacheBackendError:
            raise
        except Exception as error:
            raise CacheBackendError(
                f"Unable to decode cache key '{key}': {error}"
            ) from error

    async def set(self, key: str, value: object) -> None:
        """Persist a cache entry with bounded expiry."""
        try:
            encoded = self._encode(value)
            await asyncio.to_thread(
                self._cache.set,
                key,
                encoded,
                expire=self._expire_seconds,
            )
        except CacheBackendError:
            raise
        except Exception as error:
            raise CacheBackendError(
                f"Unable to write cache key '{key}': {error}"
            ) from error

    async def close(self) -> None:
        """Close the cache handle."""
        await asyncio.to_thread(self._cache.close)


class HttpTransportAdapter:
    """httpx2 transport implementing the rewrite HTTP protocol."""

    def __init__(
        self,
        *,
        timeout_seconds: float = 60.0,
        user_agent: str,
    ) -> None:
        """Create a redirect-disabled asynchronous HTTP client."""
        self._client = AsyncClient(
            follow_redirects=False,
            timeout=timeout_seconds,
            headers={"User-Agent": user_agent},
        )

    async def send(self, request: HttpRequest) -> HttpResponse:
        """Send a request and normalize JSON or bodyless responses."""
        try:
            response = await self._client.request(
                request.method,
                request.url,
                params=request.query,
                headers=request.headers,
                json=request.body,
            )
        except Exception as error:
            raise HttpBackendError(
                f"Unable to send {request.method} {request.url}: {error}"
            ) from error

        if 300 <= response.status_code < 400 and response.status_code != 304:
            raise HttpBackendError(
                f"Redirect response {response.status_code} from {request.url} "
                "was not followed"
            )
        if response.status_code in (204, 304):
            data: object = None
        else:
            try:
                data = response.json()
            except Exception as error:
                raise HttpBackendError(
                    f"Unable to decode JSON response from {request.url}: {error}"
                ) from error
        return HttpResponse(
            status=response.status_code,
            data=data,
            headers=dict(response.headers),
        )

    async def close(self) -> None:
        """Close the underlying asynchronous HTTP client."""
        await self._client.aclose()
