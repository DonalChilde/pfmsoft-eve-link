"""Production HTTP and disk-cache backend adapters."""

import asyncio
import hashlib
import logging
import re
import uuid
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import cast

import msgspec
from diskcache_oxide import Cache
from httpx2 import AsyncClient
from whenever import Instant

from pfmsoft.eve_link._timestamps import as_instant, receipt_instant
from pfmsoft.eve_link.blocking import run_blocking
from pfmsoft.eve_link.errors import EveLinkError
from pfmsoft.eve_link.protocols import HttpRequest, HttpResponse


class HttpBackendError(EveLinkError):
    """Report an HTTP transport or response decoding failure."""

    def __init__(
        self,
        message: str,
        *,
        http_status: int | None = None,
        retry_after: Instant | None = None,
        error_limit_reset: Instant | None = None,
    ) -> None:
        """Retain response status and cooldown metadata after decoding fails."""
        super().__init__(message)
        self.http_status = http_status
        self.retry_after = retry_after
        self.error_limit_reset = error_limit_reset


class CacheBackendError(EveLinkError):
    """Report an explicit disk-cache storage failure."""


class CacheInvalidationError(CacheBackendError):
    """Report invalidation failure after a received mutation response."""

    def __init__(self, message: str, *, http_status: int) -> None:
        """Preserve the status of the response that triggered invalidation."""
        super().__init__(message)
        self.http_status = http_status


class CachedHttpResponse(msgspec.Struct, kw_only=True, frozen=True):
    """Typed HTTP response entry stored by the disk cache."""

    status: int
    headers: dict[str, str]
    data: object
    received_at: str
    expires_at: str | None = None
    page_count: int | None = None
    version: str | None = None

    def __post_init__(self) -> None:
        """Store response metadata as canonical UTC ISO strings."""
        msgspec.structs.force_setattr(
            self, "received_at", as_instant(self.received_at).format_iso()
        )
        if self.expires_at is not None:
            msgspec.structs.force_setattr(
                self, "expires_at", as_instant(self.expires_at).format_iso()
            )


def _target_digest(target_uri: str) -> str:
    return hashlib.sha256(target_uri.encode("utf-8")).hexdigest()


def _entry_digest(key: str) -> str:
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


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
        if isinstance(value, CachedHttpResponse):
            return msgspec.msgpack.encode(msgspec.to_builtins(value))
        return msgspec.msgpack.encode(value)

    def _decode(self, value: object) -> object:
        if not isinstance(value, bytes):
            raise CacheBackendError("Cached value is not encoded as bytes")
        if self._deserializer is not None:
            return self._deserializer(value)
        decoded: object = msgspec.msgpack.decode(value)
        if isinstance(decoded, dict):
            mapping = cast(dict[object, object], decoded)
            if not all(isinstance(key, str) for key in mapping):
                raise CacheBackendError("Cached response mapping has non-string keys")
            typed_mapping = cast(dict[str, object], mapping)
            if "received_at" in typed_mapping:
                try:
                    return msgspec.convert(typed_mapping, type=CachedHttpResponse)
                except msgspec.ValidationError:
                    pass
            return typed_mapping
        if isinstance(decoded, list):
            return cast(list[object], decoded)
        if decoded is None or isinstance(decoded, (str, int, float, bool)):
            return decoded
        raise CacheBackendError("Cached value is not supported serialized data")

    async def get(self, key: str) -> object | None:
        """Read a cache entry without converting an ordinary miss to a failure."""

        def read_and_decode() -> object | None:
            try:
                value = self._cache.get(key, None)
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

        return await run_blocking("reading the HTTP cache", read_and_decode)

    async def set(self, key: str, value: object) -> None:
        """Persist a cache entry with bounded expiry."""

        def encode_and_set() -> None:
            encoded = self._encode(value)
            self._cache.set(key, encoded, expire=self._expire_seconds)

        try:
            await run_blocking("writing the HTTP cache", encode_and_set)
        except CacheBackendError:
            raise
        except Exception as error:
            raise CacheBackendError(
                f"Unable to write cache key '{key}': {error}"
            ) from error

    async def set_if_version(
        self,
        key: str,
        value: object,
        *,
        expected_version: str | None,
        target_uri: str | None = None,
        expected_generation: str | None = None,
    ) -> bool:
        """Publish only if the entry version and optional target generation match."""
        if target_uri is None and expected_generation is not None:
            raise ValueError("A target URI is required with an expected generation")
        if target_uri is not None and (
            not isinstance(value, CachedHttpResponse) or not value.version
        ):
            raise CacheBackendError("Fenced cache publication requires a version")

        def compare_and_set() -> bool:
            result: bool | None = None
            encoded = self._encode(value)
            digest = _target_digest(target_uri) if target_uri is not None else None
            with self._cache.transact():
                current = self._cache.get(key, None)
                current_version = None
                if isinstance(current, bytes):
                    decoded = self._decode(current)
                    if isinstance(decoded, CachedHttpResponse):
                        current_version = decoded.version
                if digest is not None and current is not None and not current_version:
                    raise CacheBackendError("Existing cache entry has no valid version")
                matches = current_version == expected_version
                if digest is not None:
                    generation = self._cache.get(f"eve-link:fence:{digest}", None)
                    if generation is not None and not isinstance(generation, str):
                        raise CacheBackendError("Invalid cache target generation")
                    matches = matches and generation == expected_generation
                if matches:
                    self._cache.set(key, encoded, expire=self._expire_seconds)
                    if digest is not None:
                        entry_digest = _entry_digest(key)
                        self._cache.set(
                            f"eve-link:target:{digest}:{entry_digest}",
                            key,
                            expire=self._expire_seconds,
                        )
                        self._cache.set(
                            f"eve-link:owner:{entry_digest}",
                            digest,
                            expire=self._expire_seconds,
                        )
                result = matches
            if result is None:
                raise CacheBackendError(
                    f"Cache transaction did not complete for '{key}'"
                )
            return result

        try:
            return await run_blocking("publishing the HTTP cache", compare_and_set)
        except CacheBackendError:
            raise
        except Exception as error:
            raise CacheBackendError(
                f"Unable to publish cache key '{key}': {error}"
            ) from error

    async def delete_if_version(
        self,
        key: str,
        *,
        expected_version: str | None,
    ) -> bool:
        """Delete a cache entry only if its version matches."""

        def compare_and_delete() -> bool:
            result: bool | None = None
            with self._cache.transact():
                current = self._cache.get(key, None)
                current_version = None
                if isinstance(current, bytes):
                    decoded = self._decode(current)
                    if isinstance(decoded, CachedHttpResponse):
                        current_version = decoded.version
                matches = current_version == expected_version
                if matches:
                    self._cache.delete(key)
                result = matches
            if result is None:
                raise CacheBackendError(
                    f"Cache transaction did not complete for '{key}'"
                )
            return result

        try:
            return await run_blocking("removing a cached response", compare_and_delete)
        except Exception as error:
            raise CacheBackendError(
                f"Unable to remove cache key '{key}': {error}"
            ) from error

    async def close(self) -> None:
        """Close the cache handle."""
        await run_blocking("closing the HTTP cache", self._cache.close)

    async def delete(self, key: str) -> None:
        """Remove a cache entry."""
        try:
            await run_blocking("removing a cached response", self._cache.delete, key)
        except Exception as error:
            raise CacheBackendError(
                f"Unable to remove cache key '{key}': {error}"
            ) from error

    async def target_generation(self, target_uri: str) -> str | None:
        """Read the persistent invalidation generation for an exact target URI."""
        try:
            generation = await run_blocking(
                "reading the cache generation",
                self._cache.get,
                f"eve-link:fence:{_target_digest(target_uri)}",
                None,
            )
        except Exception as error:
            raise CacheBackendError(
                f"Unable to read cache target generation: {error}"
            ) from error
        if generation is not None and not isinstance(generation, str):
            raise CacheBackendError("Invalid cache target generation")
        return generation

    async def invalidate_target(self, target_uri: str) -> None:
        """Invalidate exact-target URI cache entries and raise a generation fence."""

        def invalidate() -> None:
            digest = _target_digest(target_uri)
            prefix = f"eve-link:target:{digest}:"
            with self._cache.transact():
                self._cache.set(f"eve-link:fence:{digest}", str(uuid.uuid4()))
                for index_key in self._cache.iterkeys(prefix=prefix):
                    key = self._cache.get(index_key, None)
                    if not isinstance(key, str):
                        raise CacheBackendError("Invalid cache target index")
                    owner_key = f"eve-link:owner:{_entry_digest(key)}"
                    if self._cache.get(owner_key, None) == digest:
                        self._cache.delete(key)
                        self._cache.delete(owner_key)
                    self._cache.delete(index_key)
                for key in self._cache.iterkeys(prefix="http:"):
                    if key.endswith(f":{target_uri}"):
                        self._cache.delete(key)

        try:
            await run_blocking("invalidating the HTTP cache", invalidate)
        except CacheBackendError:
            raise
        except Exception as error:
            raise CacheBackendError(
                f"Unable to invalidate target URI '{target_uri}': {error}"
            ) from error


def _delay_deadline(value: str) -> Instant | None:
    """Convert delay seconds to a deadline, saturating on overflow."""
    if not value.isascii() or not value.isdecimal():
        return None
    digits = value.lstrip("0") or "0"
    if len(digits) > 12:
        return Instant.parse_iso("9999-12-31T23:59:59.999999Z")
    try:
        return Instant.now().add(seconds=int(digits))
    except OverflowError, ValueError:
        return Instant.parse_iso("9999-12-31T23:59:59.999999Z")


def parse_retry_after(value: str | None) -> Instant | None:
    """Parse Retry-After seconds or HTTP-date into a UTC deadline."""
    if value is None:
        return None
    value = value.strip()
    if not value:
        return None
    deadline = _delay_deadline(value)
    if deadline is not None:
        return deadline
    try:
        parsed = parsedate_to_datetime(value)
    except TypeError, ValueError, OverflowError:
        return None
    if parsed.tzinfo is None:
        return None
    return as_instant(parsed)


def retry_after_detail(*, status: int | None, deadline: object) -> str:
    """Return an error-message suffix describing when a 429 can be retried.

    Args:
        status: HTTP status of the failed response.
        deadline: Parsed `Retry-After` deadline, if the server sent one.

    Returns:
        The suffix, or an empty string for other statuses or without a deadline.
    """
    if status != 429 or not isinstance(deadline, (str, datetime, Instant)):
        return ""
    instant = as_instant(deadline)
    remaining_ns = instant.timestamp(unit="nanosecond") - Instant.now().timestamp(
        unit="nanosecond"
    )
    seconds = max(0, (remaining_ns + 999_999_999) // 1_000_000_000)
    return f"; retry after {seconds} seconds ({instant.to_stdlib():%Y-%m-%dT%H:%M:%SZ})"


def parse_error_limit_reset(value: str | None) -> Instant | None:
    """Parse ESI X-ErrorLimit-Reset seconds into a UTC deadline."""
    if value is None:
        return None
    return _delay_deadline(value.strip())


_MONOLITH_ERROR = re.compile(
    r"""['"]error_label['"]\s*:\s*['"](ConStopSpamming|MailStopSpamming)['"]"""
    r""".*['"]remainingTime['"]\s*:\s*(\d+)L?""",
    re.DOTALL,
)


def parse_monolith_throttle(data: object) -> tuple[str, Instant] | None:
    """Parse documented ESI 520 labels and tick delays without evaluation."""
    if not isinstance(data, dict):
        return None
    mapping = cast(dict[object, object], data)
    error = mapping.get("error")
    if not isinstance(error, str):
        return None
    match = _MONOLITH_ERROR.search(error)
    if match is None:
        return None
    digits = match.group(2).lstrip("0") or "0"
    if len(digits) > 17:
        return match.group(1), Instant.parse_iso("9999-12-31T23:59:59.999999Z")
    try:
        deadline = Instant.now().add(nanoseconds=int(digits) * 100)
    except OverflowError, ValueError:
        return match.group(1), Instant.parse_iso("9999-12-31T23:59:59.999999Z")
    return match.group(1), deadline


type _QueryScalar = str | int | float | bool
type _QueryValue = _QueryScalar | list[_QueryScalar]


def _transport_query(query: dict[str, object]) -> dict[str, _QueryValue]:
    """Validate transport query values and preserve repeated parameters."""
    result: dict[str, _QueryValue] = {}
    for name, value in query.items():
        if isinstance(value, (str, int, float, bool)):
            result[name] = value
            continue
        if isinstance(value, list):
            items = cast(list[object], value)
            if not all(isinstance(item, (str, int, float, bool)) for item in items):
                raise HttpBackendError(f"Invalid query values for parameter '{name}'")
            result[name] = [cast(_QueryScalar, item) for item in items]
            continue
        raise HttpBackendError(f"Invalid query value for parameter '{name}'")
    return result


class HttpTransportAdapter:
    """httpx2 transport implementing the eve-link HTTP protocol.

    Redirects are rejected, not followed. Each send has a 60-second overall
    deadline by default. The facade, rather than this adapter, owns retry,
    scheduling, rate-limit, and logical response-cache policy.
    """

    def __init__(
        self,
        *,
        timeout_seconds: float = 60.0,
        user_agent: str,
    ) -> None:
        """Create a redirect-disabled asynchronous HTTP client."""
        self._timeout_seconds = timeout_seconds
        self._client = AsyncClient(
            follow_redirects=False,
            timeout=timeout_seconds,
            headers={"User-Agent": user_agent},
        )

    async def send(self, request: HttpRequest) -> HttpResponse:
        """Send a request and normalize JSON or bodyless responses.

        HTTP 204 and 304 have null data; other responses must contain JSON.
        Non-success HTTP statuses are returned for the coordinator to interpret.

        Raises:
            HttpBackendError: On transport failure, deadline expiry, rejected
                redirects, or invalid response JSON.
        """
        deadline = asyncio.timeout(self._timeout_seconds)
        try:
            async with deadline:
                response = await self._client.request(
                    request.method,
                    request.url,
                    params=_transport_query(request.query),
                    headers=request.headers,
                    json=request.body,
                )
        except TimeoutError as error:
            if deadline.expired():
                raise HttpBackendError(
                    f"HTTP attempt exceeded its "
                    f"{self._timeout_seconds:g}-second deadline"
                ) from error
            raise HttpBackendError(
                f"Unable to send {request.method} {request.url}: {error}"
            ) from error
        except Exception as error:
            raise HttpBackendError(
                f"Unable to send {request.method} {request.url}: {error}"
            ) from error

        received_at = Instant.now()
        if 300 <= response.status_code < 400 and response.status_code != 304:
            raise HttpBackendError(
                f"Redirect response {response.status_code} from {request.url} "
                "was not followed",
                http_status=response.status_code,
            )
        if response.status_code in (204, 304):
            data: object = None
        else:
            try:
                data = response.json()
            except Exception as error:
                retry_after = parse_retry_after(response.headers.get("Retry-After"))
                status_detail = (
                    f" (HTTP 429{retry_after_detail(status=429, deadline=retry_after)})"
                    if response.status_code == 429
                    else ""
                )
                raise HttpBackendError(
                    f"Unable to decode JSON response from {request.url}"
                    f"{status_detail}: {error}",
                    http_status=response.status_code,
                    retry_after=retry_after,
                    error_limit_reset=parse_error_limit_reset(
                        response.headers.get("X-ErrorLimit-Reset")
                    ),
                ) from error
        monolith = (
            parse_monolith_throttle(data) if response.status_code == 520 else None
        )
        retry_after = parse_retry_after(response.headers.get("Retry-After"))
        error_limit_reset = parse_error_limit_reset(
            response.headers.get("X-ErrorLimit-Reset")
        )
        response_elapsed: object = getattr(response, "elapsed", None)
        return HttpResponse(
            status=response.status_code,
            data=data,
            headers=dict(response.headers),
            received_at=received_at.format_iso(),
            retry_after=as_instant(retry_after).format_iso()
            if retry_after is not None
            else None,
            error_limit_reset=as_instant(error_limit_reset).format_iso()
            if error_limit_reset is not None
            else None,
            monolith_retry_after=as_instant(monolith[1]).format_iso()
            if monolith is not None
            else None,
            monolith_label=monolith[0] if monolith is not None else None,
            http_elapsed=(
                response_elapsed if isinstance(response_elapsed, timedelta) else None
            ),
        )

    async def close(self) -> None:
        """Close the underlying asynchronous HTTP client."""
        await self._client.aclose()


def _headers(headers: dict[str, str]) -> dict[str, str]:
    return {key.lower(): value for key, value in headers.items()}


def merge_revalidation_headers(
    cached: dict[str, str], update: dict[str, str]
) -> dict[str, str]:
    """Merge 304 metadata case-insensitively without hop-by-hop fields."""
    excluded = {
        "connection",
        "keep-alive",
        "proxy-authenticate",
        "proxy-authorization",
        "te",
        "trailer",
        "transfer-encoding",
        "upgrade",
        "content-length",
    }
    for headers in (cached, update):
        for name, value in headers.items():
            if name.casefold() == "connection":
                excluded.update(part.strip().casefold() for part in value.split(","))
    merged: dict[str, str] = {}
    names: dict[str, str] = {}
    for headers in (cached, update):
        for name, value in headers.items():
            normalized = name.casefold()
            if normalized in excluded:
                continue
            previous = names.get(normalized)
            if previous is not None:
                del merged[previous]
            merged[name] = value
            names[normalized] = name
    return merged


def _response_cache_key(request: HttpRequest) -> str:
    headers = sorted(
        (name.casefold(), value)
        for name, value in request.headers.items()
        if name.casefold() not in {"if-none-match", "if-modified-since"}
    )
    variant = msgspec.json.encode([sorted(request.query.items()), headers])
    digest = hashlib.sha256(variant).hexdigest()
    return f"http:{request.method}:{digest}:{request.url}"


def _parse_http_date(value: str | None) -> datetime | None:
    if value is None:
        return None
    try:
        parsed = parsedate_to_datetime(value)
    except TypeError, ValueError, OverflowError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(UTC)


def unsupported_vary(headers: dict[str, str]) -> tuple[str, ...]:
    """Return unsupported Vary field names without echoing malformed values."""
    vary = _headers(headers).get("vary")
    if not vary:
        return ()
    unsupported: set[str] = set()
    for item in vary.split(","):
        name = item.strip().casefold()
        if not re.fullmatch(r"[!#$%&'*+.^_`|~0-9a-z-]+", name):
            unsupported.add("<invalid>")
        elif name not in {
            "accept",
            "accept-encoding",
            "accept-language",
            "x-compatibility-date",
            "x-tenant",
        }:
            unsupported.add(name)
    return tuple(sorted(unsupported))


def _cache_directives(value: str) -> list[str] | None:
    parts: list[str] = []
    start = 0
    quoted = False
    escaped = False
    for index, character in enumerate(value):
        if escaped:
            escaped = False
        elif quoted and character == "\\":
            escaped = True
        elif character == '"':
            quoted = not quoted
        elif character == "," and not quoted:
            parts.append(value[start:index].strip())
            start = index + 1
    if quoted:
        return None
    parts.append(value[start:].strip())
    return parts


def evaluate_http_cache_policy(
    headers: dict[str, str],
    *,
    received_at: datetime | str | Instant,
    now: datetime | Instant,
) -> tuple[bool, Instant | None, bool]:
    """Return cacheable, expiry, and revalidate-every-use policy."""
    received_instant = as_instant(received_at)
    now_instant = as_instant(now)
    normalized = _headers(headers)
    cache_control = normalized.get("cache-control", "")
    parts = _cache_directives(cache_control)
    if parts is None:
        logging.getLogger(__name__).warning("Invalid HTTP Cache-Control header")
        return False, None, True
    directives = {
        directive.strip().split("=", 1)[0].lower()
        for directive in parts
        if directive.strip()
    }
    if "no-store" in directives:
        return False, None, True
    if unsupported_vary(headers):
        return False, None, True
    if "no-cache" in directives:
        return (
            bool(normalized.get("etag") or normalized.get("last-modified")),
            None,
            True,
        )

    max_age_values = [
        directive.partition("=")[2].strip()
        for directive in parts
        if directive.partition("=")[0].strip().lower() == "max-age"
    ]
    max_age_match = (
        re.fullmatch(r'(?:([0-9]+)|"([0-9]+)")', max_age_values[0])
        if len(max_age_values) == 1
        else None
    )
    if max_age_values and max_age_match is None:
        logging.getLogger(__name__).warning("Invalid HTTP max-age directive")
        return False, None, True
    if max_age_match is not None:
        age_header = normalized.get("age", "0").strip()
        if not age_header.isascii() or not age_header.isdecimal():
            logging.getLogger(__name__).warning("Invalid HTTP Age header")
            return False, None, True
        age_digits = age_header.lstrip("0") or "0"
        max_age_digits = (max_age_match.group(1) or max_age_match.group(2)).lstrip(
            "0"
        ) or "0"
        if len(age_digits) > 20 or len(max_age_digits) > 20:
            logging.getLogger(__name__).warning("HTTP freshness value is too large")
            return False, None, True
        age = int(age_digits)
        date = _parse_http_date(normalized.get("date"))
        apparent_age = (
            max(
                0.0,
                (
                    received_instant.timestamp(unit="nanosecond")
                    - as_instant(date).timestamp(unit="nanosecond")
                )
                / 1_000_000_000,
            )
            if date
            else 0
        )
        seconds = max(0, int(max_age_digits) - max(age, apparent_age))
        try:
            expires_at = received_instant.add(seconds=seconds)
        except OverflowError, ValueError:
            logging.getLogger(__name__).warning("HTTP freshness expiry is out of range")
            return False, None, True
        return True, expires_at, expires_at <= now_instant

    expires = _parse_http_date(normalized.get("expires"))
    if expires is not None:
        expires_instant = as_instant(expires)
        return True, expires_instant, expires_instant <= now_instant

    validator_available = bool(
        normalized.get("etag") or normalized.get("last-modified")
    )
    return validator_available, None, True


class RevalidatingHttpCache:
    """Use cached entries for freshness and conditional revalidation."""

    def __init__(
        self,
        *,
        transport: HttpTransportAdapter,
        cache: DiskCacheBackend,
        retention_seconds: int = 30 * 24 * 60 * 60,
    ) -> None:
        """Create a cache revalidation wrapper."""
        self._transport = transport
        self._cache = cache
        self._retention_seconds = retention_seconds

    async def send(self, request: HttpRequest) -> HttpResponse:
        """Return a fresh cache entry or revalidate a stale entry."""
        if request.method != "GET" or "authorization" in _headers(request.headers):
            return await self._transport.send(request)
        key = _response_cache_key(request)
        entry_value = await self._cache.get(key)
        entry: CachedHttpResponse | None
        if isinstance(entry_value, CachedHttpResponse):
            entry = entry_value
        else:
            entry = None

        now = Instant.now()
        if entry is not None:
            cacheable, expires_at, revalidate = evaluate_http_cache_policy(
                entry.headers,
                received_at=entry.received_at,
                now=now,
            )
            if cacheable and not revalidate:
                return HttpResponse(
                    status=entry.status,
                    data=entry.data,
                    headers=entry.headers,
                    received_at=entry.received_at,
                    cache_status="hit",
                    page_count=entry.page_count,
                )

            if revalidate:
                normalized = _headers(entry.headers)
                if normalized.get("etag") or normalized.get("last-modified"):
                    conditional = dict(request.headers)
                    if normalized.get("etag"):
                        conditional["If-None-Match"] = normalized["etag"]
                    if normalized.get("last-modified"):
                        conditional["If-Modified-Since"] = normalized["last-modified"]
                    request = HttpRequest(
                        method=request.method,
                        url=request.url,
                        headers=conditional,
                        query=request.query,
                        body=request.body,
                    )

        response = await self._transport.send(request)
        received_at = receipt_instant(response.received_at)
        if response.status == 304 and entry is not None:
            merged_headers = dict(entry.headers)
            merged_headers.update(response.headers)
            cacheable, expires_at, revalidate = evaluate_http_cache_policy(
                merged_headers,
                received_at=received_at,
                now=received_at,
            )
            if "no-cache" in {
                directive.strip().split("=", 1)[0].lower()
                for directive in _headers(merged_headers)
                .get("cache-control", "")
                .split(",")
            }:
                await self._cache.delete_if_version(
                    key,
                    expected_version=entry.version,
                )
                return HttpResponse(
                    status=entry.status,
                    data=entry.data,
                    headers=merged_headers,
                    received_at=received_at.format_iso(),
                    cache_status="revalidated",
                    page_count=entry.page_count,
                    http_elapsed=response.http_elapsed,
                )
            if not cacheable:
                await self._cache.delete_if_version(
                    key,
                    expected_version=entry.version,
                )
                return HttpResponse(
                    status=entry.status,
                    data=entry.data,
                    headers=merged_headers,
                    received_at=received_at.format_iso(),
                    cache_status="revalidated",
                    page_count=entry.page_count,
                    http_elapsed=response.http_elapsed,
                )
            refreshed = CachedHttpResponse(
                status=entry.status,
                headers=merged_headers,
                data=entry.data,
                received_at=received_at.format_iso(),
                expires_at=expires_at.format_iso() if expires_at is not None else None,
                page_count=entry.page_count,
                version=str(uuid.uuid4()),
            )
            published = await self._cache.set_if_version(
                key,
                refreshed,
                expected_version=entry.version,
            )
            if not published:
                raise CacheBackendError(
                    f"Cache entry changed while revalidating '{key}'"
                )
            return HttpResponse(
                status=refreshed.status,
                data=refreshed.data,
                headers=refreshed.headers,
                received_at=received_at.format_iso(),
                cache_status="revalidated",
                page_count=refreshed.page_count,
                http_elapsed=response.http_elapsed,
            )

        if response.status == 304:
            unconditional = HttpRequest(
                method=request.method,
                url=request.url,
                headers={
                    name: value
                    for name, value in request.headers.items()
                    if name.casefold() not in {"if-none-match", "if-modified-since"}
                },
                query=request.query,
                body=request.body,
            )
            response = await self._transport.send(unconditional)
            if response.status == 304:
                raise HttpBackendError(
                    "Received unusable 304 twice; unconditional retry did not resolve it"
                )
            received_at = receipt_instant(response.received_at)

        normalized = _headers(response.headers)
        cacheable, expires_at, _ = evaluate_http_cache_policy(
            normalized,
            received_at=received_at,
            now=received_at,
        )
        if response.status in range(200, 300) and response.status != 204 and cacheable:
            refreshed = CachedHttpResponse(
                status=response.status,
                headers=dict(response.headers),
                data=response.data,
                received_at=received_at.format_iso(),
                expires_at=expires_at.format_iso() if expires_at is not None else None,
                page_count=response.page_count,
                version=str(uuid.uuid4()),
            )
            published = await self._cache.set_if_version(
                key,
                refreshed,
                expected_version=entry.version if entry is not None else None,
            )
            if not published:
                raise CacheBackendError(f"Cache entry changed while refreshing '{key}'")
            return HttpResponse(
                status=response.status,
                data=response.data,
                headers=response.headers,
                received_at=received_at.format_iso(),
                cache_status="refreshed",
                page_count=response.page_count,
                http_elapsed=response.http_elapsed,
            )
        if response.status in range(200, 300) and entry is not None:
            await self._cache.delete_if_version(
                key,
                expected_version=entry.version,
            )
        return HttpResponse(
            status=response.status,
            data=response.data,
            headers=response.headers,
            received_at=received_at.format_iso(),
            cache_status="not-cacheable",
            http_elapsed=response.http_elapsed,
        )

    async def close(self) -> None:
        """Close both owned cache and transport."""
        await self._cache.close()
        await self._transport.close()
