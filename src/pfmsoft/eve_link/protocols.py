"""Protocols and transport-neutral types for eve-link backends."""

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Protocol, runtime_checkable

import msgspec
from whenever import Instant

from pfmsoft.eve_link._timestamps import as_instant
from pfmsoft.eve_link.progress import PageProgress


def _empty_headers() -> dict[str, str]:
    return {}


def _empty_query() -> dict[str, object]:
    return {}


class HttpRequest(msgspec.Struct, kw_only=True, frozen=True):
    """One normalized HTTP request submitted to a transport."""

    method: str
    url: str
    headers: dict[str, str] = msgspec.field(default_factory=_empty_headers)
    query: dict[str, object] = msgspec.field(default_factory=_empty_query)
    body: object = None


class HttpResponse(msgspec.Struct, kw_only=True, frozen=True):
    """One normalized HTTP response returned by a transport.

    Timestamp fields are ISO strings with offsets. Leave the receipt time as
    `None` for eve-link to record it.
    """

    status: int
    data: object
    headers: dict[str, str] = msgspec.field(default_factory=_empty_headers)
    received_at: str | None = None
    cache_status: str = "miss"
    page_count: int | None = None
    retry_after: str | None = None
    error_limit_reset: str | None = None
    monolith_retry_after: str | None = None
    monolith_label: str | None = None
    http_elapsed: timedelta | None = None

    def __post_init__(self) -> None:
        """Normalize supplied timestamps to UTC."""
        for field in (
            "received_at",
            "retry_after",
            "error_limit_reset",
            "monolith_retry_after",
        ):
            value = getattr(self, field)
            if value is not None:
                msgspec.structs.force_setattr(
                    self, field, as_instant(value).format_iso()
                )


@runtime_checkable
class HttpTransport(Protocol):
    """Asynchronous HTTP transport boundary."""

    async def send(self, request: HttpRequest) -> HttpResponse:
        """Send one HTTP request and return a normalized response."""
        ...

    async def close(self) -> None:
        """Release transport resources owned by this transport."""
        ...


@runtime_checkable
class CacheBackend(Protocol):
    """Replaceable cache storage boundary."""

    async def get(self, key: str) -> object | None:
        """Return a cached value or None on an ordinary miss."""
        ...

    async def set(self, key: str, value: object) -> None:
        """Store a value under a key."""
        ...

    async def delete(self, key: str) -> None:
        """Remove a value under a key."""
        ...


@runtime_checkable
class FencedCacheBackend(CacheBackend, Protocol):
    """Cache supporting atomic target invalidation and versioned publication."""

    async def target_generation(self, target_uri: str) -> str | None:
        """Return the current generation for an exact target URI."""
        ...

    async def set_if_version(
        self,
        key: str,
        value: object,
        *,
        expected_version: str | None,
        target_uri: str | None = None,
        expected_generation: str | None = None,
    ) -> bool:
        """Publish only if the expected entry and target generation are unchanged."""
        ...

    async def delete_if_version(
        self, key: str, *, expected_version: str | None
    ) -> bool:
        """Remove an entry only if its version is unchanged."""
        ...

    async def invalidate_target(self, target_uri: str) -> None:
        """Atomically invalidate all variants and advance the target generation."""
        ...


@runtime_checkable
class AuthBackend(Protocol):
    """Replaceable authentication lookup boundary."""

    async def lookup_token(
        self,
        *,
        credential_name: str,
        character_id: int,
    ) -> str | None:
        """Return an access token or None when no credential is available."""
        ...


@runtime_checkable
class IdentifiedAuthBackend(AuthBackend, Protocol):
    """Authentication lookup that also resolves the stable credential ID."""

    async def lookup_credential_id(self, *, credential_name: str) -> str | None:
        """Resolve a stable credential ID without refreshing an access token."""
        ...

    async def lookup_authorization(
        self,
        *,
        credential_name: str,
        character_id: int,
    ) -> tuple[str, str] | None:
        """Return stable credential ID and access token, or no authorization."""
        ...

    async def authorization_valid(
        self, *, credential_id: str, character_id: int
    ) -> bool:
        """Check local credential and character authorization without refresh."""
        ...


@runtime_checkable
class PaginationBackend(Protocol):
    """Replaceable paginated collection workflow."""

    async def collect(self, request: HttpRequest) -> HttpResponse:
        """Return one complete logical paginated response."""
        ...


type PageSender = Callable[[HttpRequest], Awaitable[HttpResponse]]
type ManagedPageSender = Callable[[HttpRequest, PageSender], Awaitable[HttpResponse]]
type PageProgressCallback = Callable[[PageProgress], None]


@dataclass(frozen=True, slots=True, kw_only=True)
class RateLimitReconciliation:
    """One reservation release reconciled in a shared transaction."""

    reservation: object
    used: int
    remaining: object | None = None
    target_bucket: str | None = None
    max_tokens: object | None = None
    window: object | None = None


@runtime_checkable
class ManagedPaginationBackend(PaginationBackend, Protocol):
    """Pagination backend that delegates each page attempt to a coordinator."""

    async def collect_with_sender(
        self, request: HttpRequest, *, send_page: ManagedPageSender
    ) -> HttpResponse:
        """Collect pages while allowing the coordinator to wrap each send."""
        ...


@runtime_checkable
class ProgressPaginationBackend(ManagedPaginationBackend, Protocol):
    """Managed pagination backend that reports per-collection page progress."""

    async def collect_with_progress(
        self,
        request: HttpRequest,
        *,
        send_page: ManagedPageSender,
        on_progress: PageProgressCallback,
    ) -> HttpResponse:
        """Collect pages and report current attempt counts and phase."""
        ...


@runtime_checkable
class RateLimitBackend(Protocol):
    """Persistent rate-limit reservation and cooldown boundary."""

    async def configure_bucket(
        self, *, bucket: str, max_tokens: int, window: timedelta
    ) -> None:
        """Publish a bucket's token capacity and floating-window duration."""
        ...

    async def resolve_bucket(self, route_bucket: str) -> tuple[str, int, float] | None:
        """Return a response-learned bucket and policy for a route."""
        ...

    async def confirm_bucket(
        self,
        *,
        route_bucket: str,
        target_bucket: str,
        max_tokens: int,
        window: object,
    ) -> None:
        """Replace a stale route mapping after schema and response agree."""
        ...

    async def reserve(self, *, bucket: str, cost: int) -> object:
        """Atomically check applicable cooldowns and reserve bucket capacity."""
        ...

    async def reserve_many(
        self, *, buckets: tuple[str, ...], cost: int
    ) -> tuple[object, ...]:
        """Atomically reserve every distinct applicable bucket."""
        ...

    async def release(
        self,
        reservation: object,
        *,
        used: int | None = None,
        remaining: object | None = None,
        target_bucket: str | None = None,
        max_tokens: object | None = None,
        window: object | None = None,
    ) -> bool:
        """Release an existing reservation."""
        ...

    async def release_many(
        self, reconciliations: tuple[RateLimitReconciliation, ...]
    ) -> bool:
        """Atomically release and reconcile several reservations."""
        ...

    async def set_cooldown(
        self, *, bucket: str, deadline: datetime | Instant | str
    ) -> None:
        """Persist an aware datetime, Instant, or offset ISO 8601 deadline."""
        ...

    async def remaining_cooldown(self, *, bucket: str) -> object | None:
        """Return remaining cooldown state."""
        ...
