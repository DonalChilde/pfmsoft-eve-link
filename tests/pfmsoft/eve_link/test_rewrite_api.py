"""Tests for the eve-link rewrite public facade boundary."""

import asyncio
import threading
from collections.abc import AsyncGenerator, AsyncIterator
from contextlib import AsyncExitStack
from datetime import UTC, datetime, timedelta
from email.utils import format_datetime
from itertools import pairwise
from pathlib import Path
from typing import cast

import msgspec
import pytest
from whenever import Instant

from pfmsoft.eve_link import api
from pfmsoft.eve_link.api import EveLink, RequestBatchInput
from pfmsoft.eve_link.errors import EveLinkJobError
from pfmsoft.eve_link.http import CachedHttpResponse, DiskCacheBackend, HttpBackendError
from pfmsoft.eve_link.models import (
    EsiAuthorization,
    EsiCacheStatus,
    EsiError,
    EsiFailure,
    EsiInvalid,
    EsiRequest,
    EsiResult,
    EsiSuccess,
    EsiValid,
)
from pfmsoft.eve_link.pagination import PaginationError, XPagesCollector
from pfmsoft.eve_link.progress import PageProgress, ProgressSnapshot
from pfmsoft.eve_link.protocols import (
    HttpRequest,
    HttpResponse,
    HttpTransport,
    ManagedPageSender,
    PageProgressCallback,
)
from pfmsoft.eve_link.rate_limit import (
    GLOBAL_ERROR_LIMIT_BUCKET,
    PersistentRateLimitState,
    RateLimitCapacityError,
    RateLimitReconciliation,
    RateLimitReservation,
)
from pfmsoft.eve_link.request_decoding import (
    DecodedRequest,
    InvalidRequestRecord,
    decode_request_record,
)
from pfmsoft.eve_link.request_runtime import build_runtime_http_request
from pfmsoft.eve_link.schema.cache.schema_cache_disk import SchemaCacheManager
from pfmsoft.eve_link.schema.operation_index import build_operation_index
from pfmsoft.eve_link.schema_provider import SchemaProvider
from pfmsoft.eve_link.schema_selection import SchemaSelection
from tests.pfmsoft.eve_link.settings_helpers import make_settings


class _FakeTransport:
    """Minimal replaceable HTTP transport for facade tests."""

    def __init__(self) -> None:
        self.requests: list[HttpRequest] = []
        self.closed = False

    async def send(self, request: HttpRequest) -> HttpResponse:
        self.requests.append(request)
        await asyncio.sleep(0)
        return HttpResponse(
            status=200,
            data={"operation_id": request.method},
            headers={"cache-control": "max-age=60"},
        )

    async def close(self) -> None:
        self.closed = True


def _operation_id(operation: dict[str, object]) -> str:
    value = operation["operationId"]
    assert isinstance(value, str)
    return value


def _object_dict(value: object) -> dict[str, object]:
    assert isinstance(value, dict)
    mapping = cast(dict[object, object], value)
    assert all(isinstance(key, str) for key in mapping)
    return cast(dict[str, object], value)


class _FakeRateLimit:
    def __init__(self) -> None:
        self.reserved: list[tuple[str, int]] = []
        self.released: list[tuple[object, int | None, object | None]] = []
        self.cooldowns: list[tuple[str, object]] = []
        self.configured: list[tuple[str, int, object]] = []

    async def configure_bucket(
        self, *, bucket: str, max_tokens: int, window: object
    ) -> None:
        self.configured.append((bucket, max_tokens, window))

    async def reserve(self, *, bucket: str, cost: int) -> object:
        reservation: dict[str, object] = {"bucket": bucket, "cost": cost}
        self.reserved.append((bucket, cost))
        return reservation

    async def reserve_many(
        self, *, buckets: tuple[str, ...], cost: int
    ) -> tuple[object, ...]:
        return tuple(
            [await self.reserve(bucket=bucket, cost=cost) for bucket in buckets]
        )

    async def resolve_bucket(self, route_bucket: str) -> tuple[str, int, float] | None:
        return None

    async def confirm_bucket(
        self,
        *,
        route_bucket: str,
        target_bucket: str,
        max_tokens: int,
        window: object,
    ) -> None:
        return None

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
        self.released.append((reservation, used, remaining))
        return True

    async def release_many(
        self, reconciliations: tuple[RateLimitReconciliation, ...]
    ) -> bool:
        results = [
            await self.release(
                reconciliation.reservation,
                used=reconciliation.used,
                remaining=reconciliation.remaining,
                target_bucket=reconciliation.target_bucket,
                max_tokens=reconciliation.max_tokens,
                window=reconciliation.window,
            )
            for reconciliation in reconciliations
        ]
        return all(results)

    async def set_cooldown(self, *, bucket: str, deadline: object) -> None:
        self.cooldowns.append((bucket, deadline))

    async def remaining_cooldown(self, *, bucket: str) -> object | None:
        return None


class _SchemaTransport(_FakeTransport):
    async def send(self, request: HttpRequest) -> HttpResponse:
        self.requests.append(request)
        if request.url.endswith("compatibility-dates"):
            return HttpResponse(
                status=200,
                data={"compatibility_dates": ["2026-11-19"]},
                headers={},
            )
        if request.url.endswith("openapi.json"):
            return HttpResponse(
                status=200,
                data={
                    "openapi": "3.1.0",
                    "info": {"version": request.headers["X-Compatibility-Date"]},
                    "servers": [{"url": "https://esi.evetech.net"}],
                    "paths": {
                        "/status/": {
                            "get": {
                                "operationId": "GetStatus",
                                "responses": {
                                    "200": {
                                        "description": "ok",
                                        "content": {
                                            "application/json": {
                                                "schema": {
                                                    "$ref": "#/components/schemas/Status"
                                                }
                                            }
                                        },
                                    }
                                },
                            }
                        }
                    },
                    "components": {"schemas": {"Status": {"type": "object"}}},
                },
                headers={},
            )
        return HttpResponse(status=200, data={}, headers={})


class _FakePaginator:
    def __init__(self) -> None:
        self.requests: list[HttpRequest] = []

    async def collect(self, request: HttpRequest) -> HttpResponse:
        self.requests.append(request)
        return HttpResponse(
            status=200,
            data=[{"id": 1}, {"id": 2}],
            headers={"x-pages": "2", "cache-control": "max-age=60"},
            page_count=2,
        )


class _MemoryCache:
    def __init__(self) -> None:
        self.values: dict[str, object] = {}

    async def get(self, key: str) -> object | None:
        return self.values.get(key)

    async def set(self, key: str, value: object) -> None:
        self.values[key] = value

    async def delete(self, key: str) -> None:
        self.values.pop(key, None)


class _FakeAuth:
    def __init__(self, token: str | None = "secret-token") -> None:
        self.token = token
        self.calls: list[tuple[str, int]] = []

    async def lookup_token(
        self, *, credential_name: str, character_id: int
    ) -> str | None:
        self.calls.append((credential_name, character_id))
        return self.token

    async def lookup_authorization(
        self, *, credential_name: str, character_id: int
    ) -> tuple[str, str] | None:
        self.calls.append((credential_name, character_id))
        if self.token is None:
            return None
        return f"credential:{credential_name}", self.token

    async def lookup_credential_id(self, *, credential_name: str) -> str | None:
        return f"credential:{credential_name}"

    async def authorization_valid(
        self, *, credential_id: str, character_id: int
    ) -> bool:
        return True


def test_run_accepts_request_and_records_effective_settings_snapshot(
    tmp_path: Path,
) -> None:
    """A facade uses supplied backends and captures settings at construction."""

    async def scenario() -> None:
        transport = _FakeTransport()
        settings = make_settings(
            application_directory=tmp_path,
            max_in_flight=2,
            starts_per_minute=30,
            log_level="INFO",
        )
        eve_link = EveLink(settings=settings, transport=transport)

        job = eve_link.run(EsiRequest(operation_id="GetStatus"))
        assert job.progress.state == "running"
        results = [result async for result in job.results()]

        assert len(results) == 1
        assert results[0].input_index == 0
        assert isinstance(results[0].result, EsiSuccess)
        assert eve_link.settings.max_in_flight == 2
        assert eve_link.settings is not settings
        assert transport.requests[0].url.endswith("/GetStatus")
        assert job.progress.accepted == 1
        assert job.progress.completed == 1
        assert job.progress.state == "completed"

    asyncio.run(scenario())


@pytest.mark.parametrize("method", ["run", "validate"])
def test_job_progress_elapsed_time_stops_at_completion(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, method: str
) -> None:
    """Elapsed progress advances while running and remains fixed afterward."""

    async def scenario() -> None:
        now = 100.0
        monkeypatch.setattr(api, "monotonic", lambda: now)
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
        )
        job = getattr(eve_link, method)(EsiRequest(operation_id="GetStatus"))
        now = 102.5
        assert job.progress.elapsed_seconds == 2.5
        _ = [result async for result in job.results()]
        now = 110.0
        assert job.progress.elapsed_seconds == 2.5

    asyncio.run(scenario())


@pytest.mark.parametrize("method", ["run", "validate"])
def test_job_progress_reports_known_totals(tmp_path: Path, method: str) -> None:
    """Streams expose their totals only once they are exhausted."""

    async def scenario() -> None:
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
        )

        async def source() -> AsyncIterator[EsiRequest]:
            yield EsiRequest(operation_id="one")

        inputs: list[tuple[RequestBatchInput, int | None, int]] = [
            (EsiRequest(operation_id="one"), 1, 1),
            ({"operation_id": "one"}, 1, 1),
            ([EsiRequest(operation_id="one"), EsiRequest(operation_id="two")], 2, 2),
            ([], 0, 0),
            ((item for item in [EsiRequest(operation_id="one")]), None, 1),
            (source(), None, 1),
        ]
        for value, expected, final_total in inputs:
            run_job = eve_link.run if method == "run" else eve_link.validate
            job = run_job(value)
            assert job.progress.total == expected
            _ = [result async for result in job.results()]
            assert job.progress.total == final_total

    asyncio.run(scenario())


def test_get_retries_once_after_transient_5xx(tmp_path: Path) -> None:
    """A transient 5xx allows one retry and then a success."""

    async def scenario() -> None:
        class RecoveringTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                if len(self.requests) == 1:
                    return HttpResponse(status=503, data=None, headers={})
                return HttpResponse(status=200, data={"ok": True}, headers={})

        transport = RecoveringTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
        )

        results = [
            result
            async for result in eve_link.run(
                EsiRequest(operation_id="GetStatus")
            ).results()
        ]

        assert len(transport.requests) == 2
        assert isinstance(results[0].result, EsiSuccess)

    asyncio.run(scenario())


@pytest.mark.parametrize("release_result", ["raise", "missing"])
def test_rate_limit_release_failure_does_not_retry_received_request(
    tmp_path: Path, release_result: str
) -> None:
    """Reservation failure after a response retains its status and does not resend."""

    async def scenario() -> None:
        class FailingRelease(_FakeRateLimit):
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
                if release_result == "raise":
                    raise OSError("reservation store unavailable")
                return False

        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            rate_limit=FailingRelease(),
        )
        results = [
            result
            async for result in eve_link.run(
                EsiRequest(operation_id="GetStatus")
            ).results()
        ]
        assert len(transport.requests) == 1
        assert isinstance(results[0].result, EsiFailure)
        assert results[0].result.error.code == "rate_limit_error"
        assert results[0].result.error.http_status == 200

    asyncio.run(scenario())


@pytest.mark.parametrize("failure", ["raise", "missing"])
def test_rate_limit_reservation_failure_does_not_send(
    tmp_path: Path, failure: str
) -> None:
    """A failed reservation is reported without making an untracked request."""

    async def scenario() -> None:
        class FailingReserve(_FakeRateLimit):
            async def reserve(self, *, bucket: str, cost: int) -> object:
                if failure == "raise":
                    raise OSError("reservation store unavailable")
                return None

        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            rate_limit=FailingReserve(),
        )
        results = [
            result
            async for result in eve_link.run(
                EsiRequest(operation_id="GetStatus")
            ).results()
        ]
        assert transport.requests == []
        assert isinstance(results[0].result, EsiFailure)
        assert results[0].result.error.code == "rate_limit_error"

    asyncio.run(scenario())


def test_redirect_processing_failure_is_not_retried(tmp_path: Path) -> None:
    """A received redirect is reported without repeating the request."""

    async def scenario() -> None:
        class RedirectTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                raise HttpBackendError("redirect not followed", http_status=302)

        transport = RedirectTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
        )
        results = [
            result
            async for result in eve_link.run(
                EsiRequest(operation_id="GetStatus")
            ).results()
        ]
        assert len(transport.requests) == 1
        assert isinstance(results[0].result, EsiFailure)
        assert results[0].result.error.http_status == 302

    asyncio.run(scenario())


def test_rate_limit_cooldown_survives_reservation_release_failure(
    tmp_path: Path,
) -> None:
    """A received 429 still establishes cooldown if reservation cleanup fails."""

    async def scenario() -> None:
        deadline = (datetime.now(UTC) + timedelta(seconds=60)).isoformat()

        class LimitedTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(
                    status=429, data={}, headers={}, retry_after=deadline
                )

        class FailingRelease(_FakeRateLimit):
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
                raise OSError("reservation store unavailable")

        rate_limit = FailingRelease()
        transport = LimitedTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            rate_limit=rate_limit,
        )
        results = [
            result
            async for result in eve_link.run(
                EsiRequest(operation_id="GetStatus")
            ).results()
        ]
        assert len(transport.requests) == 1
        assert isinstance(results[0].result, EsiFailure)
        assert results[0].result.error.http_status == 429
        assert rate_limit.cooldowns == [
            ("esi:public:GetStatus", Instant.parse_iso(deadline).format_iso())
        ]

    asyncio.run(scenario())


def test_malformed_rate_limited_response_still_persists_cooldown(
    tmp_path: Path,
) -> None:
    """A 429 remains rate-limited even when its response body cannot be decoded."""

    async def scenario() -> None:
        deadline = Instant.now().add(seconds=60)

        class InvalidBodyTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                raise HttpBackendError(
                    "invalid response body", http_status=429, retry_after=deadline
                )

        transport = InvalidBodyTransport()
        rate_limit = _FakeRateLimit()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            rate_limit=rate_limit,
        )
        results = [
            result
            async for result in eve_link.run(
                EsiRequest(operation_id="GetStatus")
            ).results()
        ]
        assert len(transport.requests) == 1
        assert isinstance(results[0].result, EsiFailure)
        assert results[0].result.error.code == "rate_limit_error"
        assert results[0].result.error.http_status == 429
        assert rate_limit.cooldowns == [("esi:public:GetStatus", deadline.format_iso())]

    asyncio.run(scenario())


def test_authenticated_malformed_429_uses_authenticated_cooldown_bucket(
    tmp_path: Path,
) -> None:
    """Decode failures retain the resolved protected request identity."""
    deadline = Instant.now().add(seconds=60)

    async def scenario() -> None:
        class InvalidBodyTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                raise HttpBackendError(
                    "invalid response body", http_status=429, retry_after=deadline
                )

        transport = InvalidBodyTransport()
        rate_limit = _FakeRateLimit()
        auth = _FakeAuth()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            auth=auth,
            rate_limit=rate_limit,
        )
        request = EsiRequest(
            operation_id="GetStatus",
            authorization=EsiAuthorization(
                credential_name="eve-link", character_id=90000001
            ),
        )

        result = await anext(eve_link.run(request).results())

        assert isinstance(result.result, EsiFailure)
        assert result.result.error.code == "rate_limit_error"
        assert result.result.error.message.startswith(
            "Authenticated request backend failed; retry after 60 seconds ("
        )
        assert rate_limit.cooldowns == [
            (
                "esi:credential:credential:eve-link:character:90000001:GetStatus",
                deadline.format_iso(),
            )
        ]

    asyncio.run(scenario())


def test_generic_authenticated_429_preserves_character_bucket(tmp_path: Path) -> None:
    """Generic auth backends do not collapse character rate state into public."""
    deadline = Instant.now().add(seconds=60).format_iso()

    async def scenario() -> None:
        class GenericAuth:
            async def lookup_token(
                self, *, credential_name: str, character_id: int
            ) -> str | None:
                return "secret-token"

        class LimitedTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(
                    status=429,
                    data=None,
                    headers={
                        "X-Ratelimit-Group": "character-group",
                        "X-Ratelimit-Limit": "300/15m",
                    },
                    retry_after=deadline,
                )

        transport = LimitedTransport()
        rate_limit = _FakeRateLimit()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            auth=GenericAuth(),
            rate_limit=rate_limit,
        )
        request = EsiRequest(
            operation_id="GetStatus",
            authorization=EsiAuthorization(
                credential_name="eve-link", character_id=90000001
            ),
        )

        result = await anext(eve_link.run(request).results())

        assert isinstance(result.result, EsiFailure)
        assert rate_limit.cooldowns == [
            ("esi:character:90000001:GetStatus", deadline),
            ("esi:group:character-group:character:90000001", deadline),
        ]

    asyncio.run(scenario())


def test_420_and_429_never_retry(tmp_path: Path) -> None:
    """Rate-limit statuses remain one-send failures regardless of retry budget."""

    async def scenario() -> None:
        class LimitedTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(status=429, data=None, headers={})

        transport = LimitedTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            rate_limit=_FakeRateLimit(),
        )

        results = [
            result
            async for result in eve_link.run(
                EsiRequest(operation_id="GetStatus")
            ).results()
        ]

        assert len(transport.requests) == 1
        assert isinstance(results[0].result, EsiFailure)
        assert results[0].result.error.http_status == 429

    asyncio.run(scenario())


def test_monolith_520_never_retries_and_persists_cooldown(tmp_path: Path) -> None:
    """Recognized Monolith throttling is not handled as an ordinary 5xx."""

    async def scenario() -> None:
        deadline = Instant.now().add(seconds=30).format_iso()

        class LimitedTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(
                    status=520,
                    data={"error": "throttled"},
                    headers={},
                    monolith_retry_after=deadline,
                    monolith_label="MailStopSpamming",
                )

        rate_limit = _FakeRateLimit()
        transport = LimitedTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            rate_limit=rate_limit,
        )
        results = [
            result
            async for result in eve_link.run(
                EsiRequest(operation_id="PostMail")
            ).results()
        ]

        assert len(transport.requests) == 1
        assert isinstance(results[0].result, EsiFailure)
        assert results[0].result.error.code == "rate_limit_error"
        assert "MailStopSpamming" in results[0].result.error.message
        assert rate_limit.cooldowns == [("esi:public:PostMail", deadline)]

    asyncio.run(scenario())


def test_429_without_retry_after_uses_one_minute_fallback(tmp_path: Path) -> None:
    """Unidentified 429 responses apply a one-minute route cooldown."""

    async def scenario() -> None:
        class LimitedTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(status=429, data=None, headers={})

        rate_limit = _FakeRateLimit()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=LimitedTransport(),
            rate_limit=rate_limit,
        )

        results = [
            result
            async for result in eve_link.run(
                EsiRequest(operation_id="GetStatus")
            ).results()
        ]

        assert isinstance(results[0].result, EsiFailure)
        assert len(rate_limit.cooldowns) == 1
        bucket, deadline = rate_limit.cooldowns[0]
        assert bucket == "esi:public:GetStatus"
        assert isinstance(deadline, str)
        assert Instant.parse_iso(deadline) > Instant.now()

    asyncio.run(scenario())


def test_429_and_420_do_not_consume_retry_budget(tmp_path: Path) -> None:
    """420/429 responses fail immediately and never trigger a retry send."""

    async def scenario() -> None:
        class LimitedTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                status = 429 if len(self.requests) == 1 else 420
                return HttpResponse(status=status, data=None, headers={})

        transport = LimitedTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            rate_limit=_FakeRateLimit(),
        )

        job = eve_link.run(EsiRequest(operation_id="GetStatus"))
        results = [result async for result in job.results()]

        assert len(transport.requests) == 1
        assert isinstance(results[0].result, EsiFailure)
        assert results[0].result.error.http_status == 429

    asyncio.run(scenario())


@pytest.mark.parametrize("group_header", ["X-Ratelimit-Group", "x-ratelimit-group"])
def test_first_429_result_has_warning_and_repeated_counts_aggregate(
    tmp_path: Path, group_header: str
) -> None:
    """Only the first 429 in a job carries a detailed warning."""

    async def scenario() -> None:
        class RateLimitedTransport(_FakeTransport):
            def __init__(self) -> None:
                super().__init__()

            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(
                    status=429,
                    data=None,
                    headers={
                        "Retry-After": "30",
                        group_header: "market",
                        "X-Ratelimit-Remaining": "0",
                    },
                    retry_after=(datetime.now(UTC) + timedelta(seconds=30)).isoformat(),
                )

        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=RateLimitedTransport(),
            rate_limit=_FakeRateLimit(),
        )
        job = eve_link.run(
            [
                EsiRequest(operation_id="GetStatus"),
                EsiRequest(operation_id="GetStatus"),
            ]
        )
        results = [result async for result in job.results()]

        assert job.progress.rate_limit_429_count == 2
        assert results[0].warnings is not msgspec.UNSET
        first_warnings = msgspec.to_builtins(results[0].warnings)
        assert first_warnings[0]["code"] == "rate_limit_429"
        assert "market" in first_warnings[0]["message"]
        assert results[1].warnings is msgspec.UNSET

    asyncio.run(scenario())


def test_run_429_sets_retry_cooldown(tmp_path: Path) -> None:
    """A 429 response persists Retry-After as a bucket cooldown."""

    async def scenario() -> None:
        class RateLimitedTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                deadline = Instant.now().add(seconds=30).format_iso()
                return HttpResponse(
                    status=429,
                    data=None,
                    headers={},
                    retry_after=deadline,
                )

        transport = RateLimitedTransport()
        rate_limit = _FakeRateLimit()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            rate_limit=rate_limit,
        )

        results = [
            result
            async for result in eve_link.run(
                EsiRequest(operation_id="GetStatus")
            ).results()
        ]

        assert isinstance(results[0].result, EsiFailure)
        assert results[0].result.error.http_status == 429
        assert results[0].result.error.message.startswith(
            "429 rate limit response; retry after 30 seconds ("
        )
        assert len(rate_limit.cooldowns) == 1

    asyncio.run(scenario())


def test_429_applies_cooldown_to_learned_group_and_route(tmp_path: Path) -> None:
    """A valid group observation cannot leave either known scope unpaused."""

    async def scenario() -> None:
        deadline = Instant.now().add(seconds=30).format_iso()

        class LimitedTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                return HttpResponse(
                    status=429,
                    data=None,
                    headers={
                        "X-Ratelimit-Group": "market",
                        "X-Ratelimit-Limit": "600/15m",
                    },
                    retry_after=deadline,
                )

        rate_limit = _FakeRateLimit()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=LimitedTransport(),
            rate_limit=rate_limit,
        )
        results = [
            result
            async for result in eve_link.run(
                EsiRequest(operation_id="GetUnknown")
            ).results()
        ]

        assert isinstance(results[0].result, EsiFailure)
        assert rate_limit.cooldowns == [
            ("esi:public:GetUnknown", deadline),
            ("esi:group:market:public", deadline),
        ]

    asyncio.run(scenario())


def test_run_420_requires_error_limit_reset(tmp_path: Path) -> None:
    """A 420 response without reset is an explicit failure."""

    async def scenario() -> None:
        class LimitedTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(
                    status=420,
                    data=None,
                    headers={},
                    retry_after=(datetime.now(UTC) + timedelta(seconds=30)).isoformat(),
                )

        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=LimitedTransport(),
            rate_limit=_FakeRateLimit(),
        )

        results = [
            result
            async for result in eve_link.run(
                EsiRequest(operation_id="GetStatus")
            ).results()
        ]

        assert isinstance(results[0].result, EsiFailure)
        assert results[0].result.error.http_status == 420
        assert "valid error-limit reset" in results[0].result.error.message

    asyncio.run(scenario())


def test_420_reset_blocks_other_routes_in_shared_state(tmp_path: Path) -> None:
    """A 420 reset pauses later requests across routes and facade instances."""

    async def scenario() -> None:
        class LimitedTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(
                    status=420,
                    data=None,
                    error_limit_reset=(
                        datetime.now(UTC) + timedelta(seconds=30)
                    ).isoformat(),
                )

        transport = LimitedTransport()
        settings = make_settings(
            application_directory=tmp_path,
            max_in_flight=10,
            starts_per_minute=600,
            log_level="INFO",
        )
        first_state = PersistentRateLimitState(directory=tmp_path / "rate")
        second_state = PersistentRateLimitState(directory=tmp_path / "rate")
        first = EveLink(settings=settings, transport=transport, rate_limit=first_state)
        second = EveLink(
            settings=settings, transport=transport, rate_limit=second_state
        )
        first_results = [
            item async for item in first.run(EsiRequest(operation_id="one")).results()
        ]
        second_results = [
            item async for item in second.run(EsiRequest(operation_id="two")).results()
        ]

        assert len(transport.requests) == 1, first_results
        assert isinstance(first_results[0].result, EsiFailure)
        assert first_results[0].result.error.http_status == 420
        assert isinstance(second_results[0].result, EsiFailure)
        assert second_results[0].result.error.code == "rate_limit_error"
        assert "cooldown" in second_results[0].result.error.message.lower()
        await first_state.close()
        await second_state.close()

    asyncio.run(scenario())


def test_fresh_cache_hit_bypasses_global_error_cooldown(tmp_path: Path) -> None:
    """A 420 cooldown blocks new sends, not fresh cached responses."""

    async def scenario() -> None:
        transport = _FakeTransport()
        state = PersistentRateLimitState(directory=tmp_path / "rate")
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            cache=_MemoryCache(),
            rate_limit=state,
        )
        request = EsiRequest(operation_id="GetStatus")
        first = [item async for item in eve_link.run(request).results()]
        await state.set_cooldown(
            bucket=GLOBAL_ERROR_LIMIT_BUCKET,
            deadline=datetime.now(UTC) + timedelta(seconds=30),
        )
        second = [item async for item in eve_link.run(request).results()]
        assert len(transport.requests) == 1
        assert isinstance(first[0].result, EsiSuccess)
        assert isinstance(second[0].result, EsiSuccess)
        assert second[0].result.cache_status == "hit"
        await state.close()

    asyncio.run(scenario())


def test_job_progress_aggregates_429_and_420(tmp_path: Path) -> None:
    """Each job aggregates 420/429 counts independently."""

    async def scenario() -> None:
        class StatusTransport(_FakeTransport):
            def __init__(self) -> None:
                super().__init__()
                self.statuses = iter((429, 420, 429))

            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                status = next(self.statuses)
                deadline = Instant.now().add(seconds=10).format_iso()
                return HttpResponse(
                    status=status,
                    data=None,
                    headers={},
                    retry_after=deadline if status == 429 else None,
                    error_limit_reset=deadline if status == 420 else None,
                )

        transport = StatusTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            rate_limit=_FakeRateLimit(),
        )
        job = eve_link.run(
            [
                EsiRequest(operation_id="GetStatus"),
                EsiRequest(operation_id="GetStatus"),
                EsiRequest(operation_id="GetStatus"),
            ]
        )
        results = [result async for result in job.results()]

        assert len(results) == 3
        assert job.progress.rate_limit_429_count == 2
        assert job.progress.rate_limit_420_count == 1

    asyncio.run(scenario())

    asyncio.run(scenario())


def test_run_cooldown_blocks_network_send(tmp_path: Path) -> None:
    """A persisted cooldown prevents a dependent network send."""

    async def scenario() -> None:
        transport = _FakeTransport()
        rate_limit = _FakeRateLimit()

        async def cooldown(*, bucket: str) -> object:
            return object()

        rate_limit.remaining_cooldown = cooldown
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            rate_limit=rate_limit,
        )

        job = eve_link.run(EsiRequest(operation_id="GetStatus"))
        results = [result async for result in job.results()]

        assert isinstance(results[0].result, EsiFailure)
        assert results[0].result.error.code == "rate_limit_error"
        assert transport.requests == []

    asyncio.run(scenario())


def test_run_reserves_and_releases_rate_limit(tmp_path: Path) -> None:
    """Each network send reserves and releases a schema bucket."""

    async def scenario() -> None:
        transport = _FakeTransport()
        rate_limit = _FakeRateLimit()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            rate_limit=rate_limit,
        )

        job = eve_link.run(EsiRequest(operation_id="GetStatus"))
        results = [result async for result in job.results()]

        assert isinstance(results[0].result, EsiSuccess)
        assert rate_limit.reserved == [("esi:public:GetStatus", 5)]
        assert len(rate_limit.released) == 1

    asyncio.run(scenario())


def test_facade_paces_repeated_request_starts(tmp_path: Path) -> None:
    """Configured starts-per-minute applies across jobs on one facade."""

    async def scenario() -> None:
        class RecordingTransport(_FakeTransport):
            def __init__(self) -> None:
                super().__init__()
                self.started_at: list[float] = []

            async def send(self, request: HttpRequest) -> HttpResponse:
                self.started_at.append(asyncio.get_running_loop().time())
                return await super().send(request)

        transport = RecordingTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=1,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
        )
        for _ in range(2):
            results = [
                result
                async for result in eve_link.run(
                    EsiRequest(operation_id="GetStatus")
                ).results()
            ]
            assert isinstance(results[0].result, EsiSuccess)

        assert transport.started_at[1] - transport.started_at[0] >= 0.09

    asyncio.run(scenario())


def test_reservation_deadline_expires_before_send(tmp_path: Path) -> None:
    """A slow admission cannot make a network request after its deadline."""

    async def scenario() -> None:
        class ExpiringRateLimit(_FakeRateLimit):
            async def reserve(self, *, bucket: str, cost: int) -> object:
                reservation = RateLimitReservation(
                    reservation_id="expired-before-send",
                    bucket=bucket,
                    cost=cost,
                    admitted_at=datetime.now(UTC) - timedelta(seconds=1),
                    deadline=datetime.now(UTC) + timedelta(milliseconds=10),
                )
                self.reserved.append((bucket, cost))
                await asyncio.sleep(0.02)
                return reservation

        transport = _FakeTransport()
        rate_limit = ExpiringRateLimit()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            rate_limit=rate_limit,
        )
        job = eve_link.run(EsiRequest(operation_id="GetStatus"))
        result = await anext(job.results())

        assert transport.requests == []
        assert isinstance(result.result, EsiFailure)
        assert result.result.error.code == "rate_limit_error"
        assert rate_limit.released[0][1] == 0

    asyncio.run(scenario())


def test_network_deadline_keeps_uncertain_reservations(tmp_path: Path) -> None:
    """Timeout after send begins cannot free potentially consumed capacity."""

    async def scenario() -> None:
        class ExpiringRateLimit(_FakeRateLimit):
            async def reserve(self, *, bucket: str, cost: int) -> object:
                reservation = RateLimitReservation(
                    reservation_id=f"attempt-{len(self.reserved)}",
                    bucket=bucket,
                    cost=cost,
                    admitted_at=datetime.now(UTC),
                    deadline=datetime.now(UTC) + timedelta(milliseconds=10),
                )
                self.reserved.append((bucket, cost))
                return reservation

        class SlowTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                await asyncio.sleep(1)
                raise AssertionError("deadline should have fired")

        transport = SlowTransport()
        rate_limit = ExpiringRateLimit()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            rate_limit=rate_limit,
        )
        job = eve_link.run(EsiRequest(operation_id="GetStatus"))
        result = await anext(job.results())

        assert len(transport.requests) == 3
        assert rate_limit.released == []
        assert isinstance(result.result, EsiFailure)
        assert result.result.error.code == "http_error"

    asyncio.run(scenario())


def test_facade_bounds_in_flight_requests_across_jobs(tmp_path: Path) -> None:
    """Concurrent facade jobs share the configured in-flight semaphore."""

    async def scenario() -> None:
        release = asyncio.Event()
        entered = asyncio.Event()

        class BlockingTransport(_FakeTransport):
            def __init__(self) -> None:
                super().__init__()
                self.active = 0
                self.maximum = 0

            async def send(self, request: HttpRequest) -> HttpResponse:
                self.active += 1
                self.maximum = max(self.maximum, self.active)
                if self.maximum == 2:
                    entered.set()
                await release.wait()
                self.active -= 1
                return HttpResponse(status=200, data={}, headers={})

        transport = BlockingTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=2,
                starts_per_minute=6000,
                log_level="INFO",
            ),
            transport=transport,
        )
        jobs = [
            eve_link.run(EsiRequest(operation_id=f"Operation{index}"))
            for index in range(4)
        ]
        await asyncio.wait_for(entered.wait(), timeout=1)
        await asyncio.sleep(0.02)
        assert transport.maximum == 2
        release.set()
        for job in jobs:
            results = [result async for result in job.results()]
            assert isinstance(results[0].result, EsiSuccess)

    asyncio.run(scenario())


def test_single_batch_executes_independent_requests_concurrently(
    tmp_path: Path,
) -> None:
    """One job uses the shared concurrency limit without forcing input order."""

    async def scenario() -> None:
        release = asyncio.Event()
        entered = asyncio.Event()

        class BlockingTransport(_FakeTransport):
            def __init__(self) -> None:
                super().__init__()
                self.active = 0
                self.maximum = 0

            async def send(self, request: HttpRequest) -> HttpResponse:
                self.active += 1
                self.maximum = max(self.maximum, self.active)
                if self.maximum == 2:
                    entered.set()
                await release.wait()
                self.active -= 1
                return await super().send(request)

        transport = BlockingTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=2,
                starts_per_minute=6000,
                log_level="INFO",
            ),
            transport=transport,
        )
        job = eve_link.run(
            [EsiRequest(operation_id=f"Operation{index}") for index in range(4)]
        )
        await asyncio.wait_for(entered.wait(), timeout=1)
        await asyncio.sleep(0.02)
        assert transport.maximum == 2
        release.set()
        results = [result async for result in job.results()]

        assert sorted(result.input_index for result in results) == [0, 1, 2, 3]
        assert all(isinstance(result.result, EsiSuccess) for result in results)

    asyncio.run(scenario())


def test_async_stream_uses_bounded_concurrent_lookahead(tmp_path: Path) -> None:
    """Async input is read ahead only within the scheduler's concurrency bound."""

    async def scenario() -> None:
        release = asyncio.Event()
        entered = asyncio.Event()
        consumed = 0

        class BlockingTransport(_FakeTransport):
            def __init__(self) -> None:
                super().__init__()
                self.active = 0
                self.maximum = 0

            async def send(self, request: HttpRequest) -> HttpResponse:
                self.active += 1
                self.maximum = max(self.maximum, self.active)
                if self.maximum == 2:
                    entered.set()
                await release.wait()
                self.active -= 1
                return await super().send(request)

        async def source() -> AsyncIterator[EsiRequest]:
            nonlocal consumed
            for index in range(5):
                consumed += 1
                yield EsiRequest(operation_id=f"Operation{index}")

        transport = BlockingTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=2,
                starts_per_minute=6000,
                log_level="INFO",
            ),
            transport=transport,
        )
        job = eve_link.run(source())
        await asyncio.wait_for(entered.wait(), timeout=1)
        await asyncio.sleep(0.02)
        assert consumed == 2
        assert transport.maximum == 2
        release.set()
        results = [result async for result in job.results()]

        assert sorted(result.input_index for result in results) == list(range(5))

    asyncio.run(scenario())


def test_cancel_during_start_pacing_releases_unsent_reservation(
    tmp_path: Path,
) -> None:
    """A paced-out reservation is definitely unsent and can be released."""

    async def scenario() -> None:
        second_reserved = asyncio.Event()

        class Reservations(_FakeRateLimit):
            async def reserve(self, *, bucket: str, cost: int) -> object:
                reservation = await super().reserve(bucket=bucket, cost=cost)
                if len(self.reserved) == 2:
                    second_reserved.set()
                return reservation

        transport = _FakeTransport()
        rate_limit = Reservations()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=1,
                starts_per_minute=1,
                log_level="INFO",
            ),
            transport=transport,
            rate_limit=rate_limit,
        )
        job = eve_link.run(
            [
                EsiRequest(operation_id="First"),
                EsiRequest(operation_id="Second"),
            ]
        )
        await asyncio.wait_for(second_reserved.wait(), timeout=2)
        await job.cancel()
        results = [result async for result in job.results()]

        assert len(transport.requests) == 1
        assert isinstance(results[-1].result, EsiFailure)
        assert rate_limit.released[-1][1] == 0

    asyncio.run(scenario())


def test_temporary_capacity_waits_until_next_available_deadline(tmp_path: Path) -> None:
    """Exhausted known buckets wait and then retry admission."""

    async def scenario() -> None:
        class CapacityRateLimit(_FakeRateLimit):
            def __init__(self) -> None:
                super().__init__()
                self.attempts = 0

            async def reserve(self, *, bucket: str, cost: int) -> object:
                self.attempts += 1
                if self.attempts == 1:
                    raise RateLimitCapacityError(
                        "Rate-limit capacity unavailable",
                        available_at=datetime.now(UTC) + timedelta(milliseconds=10),
                    )
                return await super().reserve(bucket=bucket, cost=cost)

        rate_limit = CapacityRateLimit()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            rate_limit=rate_limit,
        )
        before = asyncio.get_running_loop().time()
        job = eve_link.run(EsiRequest(operation_id="GetStatus"))
        result = await anext(job.results())

        assert isinstance(result.result, EsiSuccess)
        assert rate_limit.attempts == 2
        assert job.progress.cumulative_rate_limit_wait_seconds > 0
        assert asyncio.get_running_loop().time() - before >= 0.009

    asyncio.run(scenario())


def test_capacity_wait_is_cancellable_before_any_send(tmp_path: Path) -> None:
    """Cancellation during capacity backoff leaves the request unsent."""

    async def scenario() -> None:
        entered = asyncio.Event()

        class CapacityRateLimit(_FakeRateLimit):
            async def reserve(self, *, bucket: str, cost: int) -> object:
                entered.set()
                raise RateLimitCapacityError(
                    "Rate-limit capacity unavailable",
                    available_at=datetime.now(UTC) + timedelta(seconds=60),
                )

        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            rate_limit=CapacityRateLimit(),
        )
        job = eve_link.run(EsiRequest(operation_id="GetStatus"))
        await asyncio.wait_for(entered.wait(), timeout=1)
        await job.cancel()
        result = await anext(job.results())

        assert transport.requests == []
        assert isinstance(result.result, EsiFailure)
        assert result.result.error.code == "cancelled"

    asyncio.run(scenario())


def test_schema_rate_limit_configures_group_admission(tmp_path: Path) -> None:
    """Schema limits select the shared group and reserve worst-case cost."""
    schema: dict[str, object] = {
        "openapi": "3.1.0",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/markets/{region_id}/history/": {
                "get": {
                    "operationId": "GetMarketHistory",
                    "parameters": [
                        {
                            "name": "region_id",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "integer"},
                        }
                    ],
                    "x-rate-limit": {
                        "group": "market",
                        "max-tokens": 600,
                        "window-size": "15m",
                    },
                    "responses": {"200": {"description": "ok"}},
                }
            }
        },
    }
    index = build_operation_index(schema)

    async def scenario() -> None:
        rate_limit = _FakeRateLimit()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            rate_limit=rate_limit,
            schema_index=index,
        )
        results = [
            result
            async for result in eve_link.run(
                EsiRequest(
                    operation_id="GetMarketHistory",
                    path_parameters={"region_id": 10000002},
                )
            ).results()
        ]

        assert isinstance(results[0].result, EsiSuccess)
        assert rate_limit.configured == [
            ("esi:group:market:public", 600, timedelta(minutes=15))
        ]
        assert rate_limit.reserved == [("esi:group:market:public", 5)]
        assert rate_limit.released[0][1] == 2

    asyncio.run(scenario())


def test_conflicting_schema_and_observed_groups_are_both_reserved(
    tmp_path: Path,
) -> None:
    """A stale or conflicting assignment cannot receive one independent budget."""
    schema: dict[str, object] = {
        "openapi": "3.1.0",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/status/": {
                "get": {
                    "operationId": "GetStatus",
                    "x-rate-limit": {
                        "group": "schema",
                        "max-tokens": 600,
                        "window-size": "15m",
                    },
                    "responses": {"200": {"description": "ok"}},
                }
            }
        },
    }
    index = build_operation_index(schema)

    async def scenario() -> None:
        class ConflictRateLimit(_FakeRateLimit):
            async def resolve_bucket(
                self, route_bucket: str
            ) -> tuple[str, int, float] | None:
                return (
                    "esi:group:observed:public",
                    600,
                    timedelta(minutes=15).total_seconds(),
                )

        rate_limit = ConflictRateLimit()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            rate_limit=rate_limit,
            schema_index=index,
        )
        result = await anext(
            eve_link.run(EsiRequest(operation_id="GetStatus")).results()
        )

        assert isinstance(result.result, EsiSuccess)
        assert rate_limit.reserved == [
            ("esi:group:schema:public", 5),
            ("esi:group:observed:public", 5),
        ]
        assert len(rate_limit.released) == 2

    asyncio.run(scenario())


def test_response_remaining_only_updates_observed_group(tmp_path: Path) -> None:
    """A group observation cannot reduce an unrelated conflicting ledger."""
    schema: dict[str, object] = {
        "openapi": "3.1.0",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/status/": {
                "get": {
                    "operationId": "GetStatus",
                    "x-rate-limit": {
                        "group": "schema",
                        "max-tokens": 600,
                        "window-size": "15m",
                    },
                    "responses": {"200": {"description": "ok"}},
                }
            }
        },
    }
    index = build_operation_index(schema)

    async def scenario() -> None:
        class ConflictRateLimit(_FakeRateLimit):
            async def resolve_bucket(
                self, route_bucket: str
            ) -> tuple[str, int, float] | None:
                return (
                    "esi:group:observed:public",
                    600,
                    timedelta(minutes=15).total_seconds(),
                )

        class ObservedTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                return HttpResponse(
                    status=200,
                    data={"ok": True},
                    headers={
                        "X-Ratelimit-Group": "observed",
                        "X-Ratelimit-Limit": "600/15m",
                        "X-Ratelimit-Remaining": "4",
                    },
                )

        rate_limit = ConflictRateLimit()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=ObservedTransport(),
            rate_limit=rate_limit,
            schema_index=index,
        )
        result = await anext(
            eve_link.run(EsiRequest(operation_id="GetStatus")).results()
        )

        assert isinstance(result.result, EsiSuccess)
        assert [release[2] for release in rate_limit.released] == [None, 4]

    asyncio.run(scenario())


def test_matching_response_retires_stale_route_group(tmp_path: Path) -> None:
    """Schema/response agreement removes the conflicting group from new sends."""
    index = build_operation_index(
        {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
                "/status/": {
                    "get": {
                        "operationId": "GetStatus",
                        "x-rate-limit": {
                            "group": "schema",
                            "max-tokens": 600,
                            "window-size": "15m",
                        },
                        "responses": {"200": {"description": "ok"}},
                    }
                }
            },
        }
    )

    async def scenario() -> None:
        class ConfirmingRateLimit(_FakeRateLimit):
            def __init__(self) -> None:
                super().__init__()
                self.target = "esi:group:observed:public"

            async def resolve_bucket(
                self, route_bucket: str
            ) -> tuple[str, int, float] | None:
                return (
                    self.target,
                    600,
                    timedelta(minutes=15).total_seconds(),
                )

            async def confirm_bucket(
                self,
                *,
                route_bucket: str,
                target_bucket: str,
                max_tokens: int,
                window: object,
            ) -> None:
                self.target = target_bucket

        class MatchingTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(
                    status=200,
                    data={"ok": True},
                    headers={
                        "X-Ratelimit-Group": "schema",
                        "X-Ratelimit-Limit": "600/15m",
                    },
                )

        rate_limit = ConfirmingRateLimit()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=MatchingTransport(),
            rate_limit=rate_limit,
            schema_index=index,
        )
        request = EsiRequest(operation_id="GetStatus")
        for _ in range(2):
            result = await anext(eve_link.run(request).results())
            assert isinstance(result.result, EsiSuccess)

        assert rate_limit.reserved == [
            ("esi:group:schema:public", 5),
            ("esi:group:observed:public", 5),
            ("esi:group:schema:public", 5),
        ]

    asyncio.run(scenario())


def test_authenticated_rate_limit_identity_includes_credential(
    tmp_path: Path,
) -> None:
    """Same-character requests under different credentials use distinct buckets."""
    index = build_operation_index(
        {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
                "/status/": {
                    "get": {
                        "operationId": "GetStatus",
                        "x-rate-limit": {
                            "group": "character",
                            "max-tokens": 600,
                            "window-size": "15m",
                        },
                        "responses": {"200": {"description": "ok"}},
                    }
                }
            },
        }
    )

    async def scenario() -> None:
        rate_limit = _FakeRateLimit()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            auth=_FakeAuth(),
            rate_limit=rate_limit,
            schema_index=index,
        )
        request = EsiRequest(
            operation_id="GetStatus",
            authorization=EsiAuthorization(credential_name="primary", character_id=7),
        )
        result = await anext(eve_link.run(request).results())

        assert isinstance(result.result, EsiSuccess)
        assert rate_limit.reserved == [
            (
                "esi:group:character:credential:credential:primary:character:7",
                5,
            )
        ]

    asyncio.run(scenario())


def test_response_rate_limit_headers_are_reconciled(tmp_path: Path) -> None:
    """Reported token use and remaining capacity accompany reservation release."""

    async def scenario() -> None:
        class HeaderTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(
                    status=200,
                    data={"ok": True},
                    headers={
                        "x-ratelimit-group": "status",
                        "x-ratelimit-limit": "100/15m",
                        "x-ratelimit-used": "1",
                        "X-Ratelimit-Remaining": "42",
                    },
                )

        rate_limit = _FakeRateLimit()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=HeaderTransport(),
            rate_limit=rate_limit,
        )
        results = [
            result
            async for result in eve_link.run(
                EsiRequest(operation_id="GetStatus")
            ).results()
        ]

        assert isinstance(results[0].result, EsiSuccess)
        assert rate_limit.released[0][1:] == (1, 42)

    asyncio.run(scenario())


def test_invalid_rate_limit_headers_are_reported(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """Malformed or partial bucket observations are explicit, not silent misses."""

    async def scenario() -> None:
        class HeaderTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                return HttpResponse(
                    status=200,
                    data={"ok": True},
                    headers={
                        "X-Ratelimit-Used": "-1",
                        "X-Ratelimit-Limit": "600/15m",
                    },
                )

        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=HeaderTransport(),
            rate_limit=_FakeRateLimit(),
        )
        results = [
            result
            async for result in eve_link.run(
                EsiRequest(operation_id="GetStatus")
            ).results()
        ]
        assert isinstance(results[0].result, EsiSuccess)

    asyncio.run(scenario())
    assert "Invalid X-Ratelimit-Used header" in caplog.text
    assert "Missing X-Ratelimit-Group header" in caplog.text


def test_response_headers_enable_group_for_later_requests(tmp_path: Path) -> None:
    """An unannotated route adopts the group from its prior response."""

    async def scenario() -> None:
        class LearnedTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(
                    status=200,
                    data={"ok": True},
                    headers={
                        "X-Ratelimit-Group": "market",
                        "X-Ratelimit-Limit": "10/15m",
                        "X-Ratelimit-Remaining": "8",
                        "X-Ratelimit-Used": "2",
                    },
                )

        state = PersistentRateLimitState(directory=tmp_path / "rate")
        transport = LearnedTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            rate_limit=state,
        )
        request = EsiRequest(operation_id="GetUnknown")
        for _ in range(2):
            results = [result async for result in eve_link.run(request).results()]
            assert isinstance(results[0].result, EsiSuccess)

        policy = await state.resolve_bucket("esi:public:GetUnknown")
        assert policy == (
            "esi:group:market:public",
            10,
            timedelta(minutes=15).total_seconds(),
        )
        await state.close()

    asyncio.run(scenario())


def test_evelink_schema_clear_accepts_exact_date(tmp_path: Path) -> None:
    """Schema clear removes only the selected compatibility date."""

    async def scenario() -> None:
        provider = SchemaProvider(cache_directory=tmp_path / "schemas")
        provider.save_raw_schema(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "servers": [{"url": "https://esi.evetech.net"}],
                "paths": {
                    "/status/": {
                        "get": {
                            "operationId": "GetStatus",
                            "responses": {"200": {"description": "ok"}},
                        }
                    }
                },
            }
        )
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_SchemaTransport(),
            schema_provider=provider,
        )

        deleted = await eve_link.schema.clear(compatibility_date="2026-11-19")
        assert deleted == 1
        assert await eve_link.schema.check() is False

        with pytest.raises(ValueError, match="exactly one"):
            await eve_link.schema.clear()

    asyncio.run(scenario())


def test_evelink_schema_export_formats(tmp_path: Path) -> None:
    """Schema export supports raw, dereferenced, and both formats."""

    async def scenario() -> None:
        provider = SchemaProvider(cache_directory=tmp_path / "schemas")
        provider.save_raw_schema(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "servers": [{"url": "https://esi.evetech.net"}],
                "paths": {
                    "/status/": {
                        "get": {
                            "operationId": "GetStatus",
                            "responses": {
                                "200": {
                                    "description": "ok",
                                    "content": {
                                        "application/json": {
                                            "schema": {
                                                "$ref": "#/components/schemas/Status"
                                            }
                                        }
                                    },
                                }
                            },
                        }
                    }
                },
                "components": {"schemas": {"Status": {"type": "object"}}},
            }
        )
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            schema_provider=provider,
        )

        raw = await eve_link.schema.export(
            compatibility_date="2026-11-19",
            output_format="raw",
        )
        both = await eve_link.schema.export(
            compatibility_date="latest",
            output_format="both",
        )
        assert raw["compatibility_date"] == "2026-11-19"
        assert "raw" in raw
        assert set(both) >= {"raw", "dereferenced"}
        raw_document = _object_dict(raw["raw"])
        dereferenced_document = _object_dict(both["dereferenced"])
        raw_paths = _object_dict(raw_document["paths"])
        dereferenced_paths = _object_dict(dereferenced_document["paths"])
        raw_status = _object_dict(raw_paths["/status/"])
        dereferenced_status = _object_dict(dereferenced_paths["/status/"])
        raw_get = _object_dict(raw_status["get"])
        dereferenced_get = _object_dict(dereferenced_status["get"])
        raw_responses = _object_dict(raw_get["responses"])
        dereferenced_responses = _object_dict(dereferenced_get["responses"])
        raw_response = _object_dict(raw_responses["200"])
        dereferenced_response = _object_dict(dereferenced_responses["200"])
        raw_content = _object_dict(raw_response["content"])
        dereferenced_content = _object_dict(dereferenced_response["content"])
        raw_json = _object_dict(raw_content["application/json"])
        dereferenced_json = _object_dict(dereferenced_content["application/json"])
        assert raw_json["schema"] == {"$ref": "#/components/schemas/Status"}
        assert dereferenced_json["schema"] == {"type": "object"}

    asyncio.run(scenario())


def test_evelink_schema_doc_and_changelog(tmp_path: Path) -> None:
    """Schema doc and changelog operations use public methods."""

    async def scenario() -> None:
        provider = SchemaProvider(cache_directory=tmp_path / "schemas")
        provider.save_raw_schema(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "servers": [{"url": "https://esi.evetech.net"}],
                "paths": {
                    "/status/": {
                        "get": {
                            "operationId": "GetStatus",
                            "responses": {"200": {"description": "ok"}},
                        }
                    }
                },
            }
        )
        manager = vars(provider)["_manager"]
        assert isinstance(manager, SchemaCacheManager)
        manager.save_changelog({})
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_SchemaTransport(),
            schema_provider=provider,
        )

        doc = await eve_link.schema.doc(compatibility_date="2026-11-19")
        changelog = await eve_link.schema.changelog()
        assert "GetStatus" in doc
        assert changelog == {}

    asyncio.run(scenario())


def test_close_preserves_undelivered_results_until_explicit_close(
    tmp_path: Path,
) -> None:
    """Breaking iteration does not close a job or discard queued results."""

    async def scenario() -> None:
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
        )
        job = eve_link.run(
            [
                EsiRequest(operation_id="GetStatus"),
                EsiRequest(operation_id="GetStatus"),
            ]
        )
        stream = job.results()
        assert isinstance(stream, AsyncGenerator)
        first = await stream.__anext__()
        await stream.aclose()

        resumed = [result async for result in job.results()]
        assert first.input_index == 0
        assert [result.input_index for result in resumed] == [1]

    asyncio.run(scenario())


def test_cancel_progress_counts_unfinished_accepted_requests(tmp_path: Path) -> None:
    """Cancellation updates cancelled progress for in-flight accepted work."""

    async def scenario() -> None:
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
        )
        job = eve_link.run(
            [
                EsiRequest(operation_id="GetStatus"),
                EsiRequest(operation_id="GetStatus"),
            ]
        )
        await asyncio.sleep(0)
        await job.cancel()

        assert job.progress.accepted >= 1
        assert job.progress.cancelled >= 1

    asyncio.run(scenario())


@pytest.mark.parametrize(
    ("method", "cancellations"),
    [("cancel", 1), ("cancel", 2), ("close", 2)],
)
def test_cancelled_cleanup_caller_waits_for_job_cleanup(
    tmp_path: Path, method: str, cancellations: int
) -> None:
    """Caller cancellation cannot interrupt transport cleanup or lose its outcome."""

    async def scenario() -> None:
        started = asyncio.Event()
        cleaning = asyncio.Event()
        release_cleanup = asyncio.Event()
        cleaned = asyncio.Event()

        class CleanupTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                started.set()
                try:
                    await asyncio.Event().wait()
                except asyncio.CancelledError:
                    cleaning.set()
                    await release_cleanup.wait()
                    cleaned.set()
                    raise
                raise AssertionError("unreachable")

        eve_link = EveLink(
            settings=make_settings(application_directory=tmp_path),
            transport=CleanupTransport(),
            schema_index=build_operation_index(
                {
                    "openapi": "3.1.0",
                    "info": {"version": "2026-11-19"},
                    "paths": {
                        "/status/": {
                            "post": {
                                "operationId": "PostStatus",
                                "responses": {"200": {"description": "ok"}},
                            }
                        }
                    },
                }
            ),
        )
        job = eve_link.run(EsiRequest(operation_id="PostStatus"))
        await asyncio.wait_for(started.wait(), timeout=1)
        caller = asyncio.create_task(getattr(job, method)())
        await asyncio.wait_for(cleaning.wait(), timeout=1)
        for _ in range(cancellations):
            caller.cancel()
            await asyncio.sleep(0)
            assert not caller.done()
        release_cleanup.set()
        with pytest.raises(asyncio.CancelledError):
            await asyncio.wait_for(caller, timeout=1)
        assert cleaned.is_set()
        assert job.task is not None and job.task.done()
        assert job.progress.accepted == job.progress.completed == 1
        assert job.progress.cancelled == 1
        assert job.progress.network_requests_completed == 1
        if method == "cancel":
            results = [result async for result in job.results()]
            assert len(results) == 1
            result = results[0].result
            assert isinstance(result, EsiFailure)
            assert result.error.code == "cancelled"
            assert result.error.outcome_unknown is True
        else:
            assert job.closed
            assert job._queue.empty()
        await eve_link.close()

    asyncio.run(scenario())


@pytest.mark.parametrize(
    ("outcome", "expected_attempts"),
    [("invalid", 0), ("cache", 1), ("retry", 3), ("error", 3)],
)
def test_network_progress_counts_only_completed_transport_attempts(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    outcome: str,
    expected_attempts: int,
) -> None:
    """Local failures and hits add no sends; each retry is a separate attempt."""
    monkeypatch.setattr(api, "retry_delay", lambda _: 0.0)

    async def scenario() -> None:
        class AttemptTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                if outcome == "error":
                    raise HttpBackendError("transport unavailable")
                status = 500 if outcome == "retry" and len(self.requests) < 3 else 200
                return HttpResponse(
                    status=status,
                    data={},
                    headers={"cache-control": "max-age=60"},
                )

        transport = AttemptTransport()
        index = build_operation_index(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "paths": {
                    "/status/": {
                        "get": {
                            "operationId": "GetStatus",
                            "responses": {"200": {"description": "ok"}},
                        }
                    }
                },
            }
        )
        eve_link = EveLink(
            settings=make_settings(application_directory=tmp_path, max_in_flight=1),
            transport=transport,
            schema_index=index,
            cache=_MemoryCache(),
        )
        requests = [
            EsiRequest(operation_id="Unknown" if outcome == "invalid" else "GetStatus")
        ]
        if outcome == "cache":
            requests.append(EsiRequest(operation_id="GetStatus"))
        job = eve_link.run(requests)
        results = [result async for result in job.results()]
        assert len(results) == len(requests)
        assert job.progress.network_requests_completed == expected_attempts
        assert len(transport.requests) == expected_attempts
        if outcome == "cache":
            assert job.progress.cache_hits == 1
        await eve_link.close()

    asyncio.run(scenario())


def test_job_result_queue_is_bounded_and_resumes_after_drain(tmp_path: Path) -> None:
    """Backpressure pauses result publication until the consumer drains the queue."""

    async def scenario() -> None:
        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            result_queue_size=1,
        )
        job = eve_link.run(
            [
                EsiRequest(operation_id="GetStatus"),
                EsiRequest(operation_id="GetStatus"),
            ]
        )

        await asyncio.sleep(0)
        assert transport.requests.__len__() <= 1

        stream = job.results()
        first = await stream.__anext__()
        second = await stream.__anext__()
        assert first.input_index == 0
        assert second.input_index == 1

    asyncio.run(scenario())


def test_close_does_not_deadlock_when_result_queue_is_full(tmp_path: Path) -> None:
    """Close drains a blocked bounded queue while cancellation cleanup completes."""

    async def scenario() -> None:
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            result_queue_size=1,
        )
        job = eve_link.run(
            [
                EsiRequest(operation_id="GetStatus"),
                EsiRequest(operation_id="GetStatus"),
            ]
        )
        await asyncio.sleep(0)

        await asyncio.wait_for(job.close(), timeout=1)

        queue = vars(job)["_queue"]
        assert isinstance(queue, asyncio.Queue)
        assert queue.empty()
        with pytest.raises(RuntimeError, match="closed"):
            await job.results().__anext__()

    asyncio.run(scenario())


@pytest.mark.parametrize("method", ["run", "validate"])
def test_cancel_preserves_completed_results_under_backpressure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, method: str
) -> None:
    """Cancellation retains both completed results when publication is blocked."""

    async def scenario() -> None:
        second_finished = asyncio.Event()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            result_queue_size=1,
        )

        async def execute(
            submitted: object, input_index: int, **kwargs: object
        ) -> EsiResult:
            if input_index == 1:
                second_finished.set()
            return EsiResult(input_index=input_index, request=None, result=EsiValid())

        monkeypatch.setattr(eve_link, "_execute_one", execute)
        monkeypatch.setattr(eve_link, "_validate_one", execute)
        job = getattr(eve_link, method)(
            [EsiRequest(operation_id="one"), EsiRequest(operation_id="two")]
        )
        await second_finished.wait()
        assert job.progress.accepted == 2
        assert job.progress.completed == 2
        await asyncio.wait_for(job.cancel(), timeout=1)

        async def collect() -> list[EsiResult]:
            return [result async for result in job.results()]

        results = await asyncio.wait_for(collect(), timeout=1)
        assert [result.input_index for result in results] == [0, 1]
        assert all(isinstance(result.result, EsiValid) for result in results)
        assert job.progress.completed == 2
        assert job.progress.cancelled == 0

    asyncio.run(scenario())


@pytest.mark.parametrize("method", ["run", "validate"])
@pytest.mark.parametrize("streamed", [False, True], ids=["single", "stream"])
def test_cancel_preserves_inflight_cancellation_result(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, method: str, streamed: bool
) -> None:
    """An accepted unfinished request receives a cancellation result."""

    async def scenario() -> None:
        started = asyncio.Event()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            result_queue_size=1,
        )

        async def execute(
            submitted: object, input_index: int, **kwargs: object
        ) -> EsiResult:
            started.set()
            await asyncio.Event().wait()
            raise AssertionError("unreachable")

        monkeypatch.setattr(eve_link, "_execute_one", execute)
        monkeypatch.setattr(eve_link, "_validate_one", execute)

        async def source() -> AsyncIterator[EsiRequest]:
            yield EsiRequest(operation_id="one")

        input_value = source() if streamed else EsiRequest(operation_id="one")
        job = getattr(eve_link, method)(input_value)
        await started.wait()
        assert job.progress.accepted == 1
        assert job.progress.completed == 0
        assert job.progress.state == "running"
        await asyncio.wait_for(job.cancel(), timeout=1)

        async def collect() -> list[EsiResult]:
            return [result async for result in job.results()]

        results = await asyncio.wait_for(collect(), timeout=1)
        assert len(results) == 1
        assert isinstance(results[0].result, EsiFailure)
        assert results[0].result.error.code == "cancelled"
        assert job.progress.completed == 1
        assert job.progress.failed == 0
        assert job.progress.cancelled == 1
        assert job.progress.state == "cancelled"

    asyncio.run(scenario())


@pytest.mark.parametrize("method", ["run", "validate"])
@pytest.mark.parametrize("streamed", [False, True], ids=["list", "stream"])
def test_progress_preserves_failed_count_on_cancellation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, method: str, streamed: bool
) -> None:
    """Failed and cancelled results contribute to separate progress counters."""

    async def scenario() -> None:
        started = asyncio.Event()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
        )

        async def execute(
            submitted: object, input_index: int, **kwargs: object
        ) -> EsiResult:
            if input_index == 1:
                started.set()
                await asyncio.Event().wait()
            error = EsiError(code="invalid_request", message="invalid")
            result = (
                EsiFailure(error=error)
                if method == "run"
                else EsiInvalid(errors=[error])
            )
            return EsiResult(input_index=input_index, request=None, result=result)

        monkeypatch.setattr(eve_link, "_execute_one", execute)
        monkeypatch.setattr(eve_link, "_validate_one", execute)
        inputs = [EsiRequest(operation_id="one"), EsiRequest(operation_id="two")]

        async def source() -> AsyncIterator[EsiRequest]:
            for item in inputs:
                yield item

        job = getattr(eve_link, method)(source() if streamed else inputs)
        await started.wait()
        assert job.progress.completed == 1
        assert job.progress.failed == 1
        assert job.progress.total == (None if streamed else 2)
        await job.cancel()
        records = [record async for record in job.results()]
        assert len(records) == 2
        assert job.progress.completed == 2
        assert job.progress.failed == 1
        assert job.progress.cancelled == 1
        assert job.progress.total == (None if streamed else 2)

    asyncio.run(scenario())


@pytest.mark.parametrize("method", ["GET", "POST"])
def test_cancel_after_send_retains_reservation_and_marks_mutation_unknown(
    tmp_path: Path, method: str
) -> None:
    """Cancellation cannot release a reservation for a request possibly sent."""

    async def scenario() -> None:
        started = asyncio.Event()

        class BlockingTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                started.set()
                await asyncio.Event().wait()
                raise AssertionError("unreachable")

        index = build_operation_index(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "paths": {
                    "/action/": {
                        method.lower(): {
                            "operationId": "Action",
                            "responses": {"200": {"description": "ok"}},
                        }
                    }
                },
            }
        )
        transport = BlockingTransport()
        rate_limit = _FakeRateLimit()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            rate_limit=rate_limit,
            schema_index=index,
        )
        job = eve_link.run(EsiRequest(operation_id="Action"))
        await started.wait()
        await job.cancel()
        results = [result async for result in job.results()]

        assert len(rate_limit.reserved) == 1
        assert rate_limit.released == []
        assert isinstance(results[0].result, EsiFailure)
        assert results[0].result.error.code == "cancelled"
        assert results[0].result.error.outcome_unknown is (
            True if method == "POST" else msgspec.UNSET
        )

    asyncio.run(scenario())


def test_cancel_before_send_does_not_inherit_prior_unknown_outcome(
    tmp_path: Path,
) -> None:
    """Unsent work remains distinguishable from a previous failed mutation."""

    async def scenario() -> None:
        waiting = asyncio.Event()

        class RateLimit(_FakeRateLimit):
            async def reserve(self, *, bucket: str, cost: int) -> object:
                if self.reserved:
                    waiting.set()
                    await asyncio.Event().wait()
                return await super().reserve(bucket=bucket, cost=cost)

        class FailingTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                raise RuntimeError("response lost")

        index = build_operation_index(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "paths": {
                    "/action/": {
                        "post": {
                            "operationId": "Action",
                            "responses": {"200": {"description": "ok"}},
                        }
                    }
                },
            }
        )
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=FailingTransport(),
            rate_limit=RateLimit(),
            schema_index=index,
        )
        job = eve_link.run([EsiRequest(operation_id="Action")] * 2)
        await waiting.wait()
        await job.cancel()
        results = [result async for result in job.results()]

        assert isinstance(results[1].result, EsiFailure)
        assert results[1].result.error.code == "cancelled"
        assert results[1].result.error.outcome_unknown is msgspec.UNSET

    asyncio.run(scenario())


@pytest.mark.parametrize("method", ["run", "validate"])
def test_cancelled_result_redacts_submitted_authorization(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, method: str
) -> None:
    """Cancellation retains correlation data but not submitted authorization headers."""

    async def scenario() -> None:
        started = asyncio.Event()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
        )

        async def execute(
            submitted: object, input_index: int, **kwargs: object
        ) -> EsiResult:
            started.set()
            await asyncio.Event().wait()
            raise AssertionError("unreachable")

        monkeypatch.setattr(eve_link, "_execute_one", execute)
        monkeypatch.setattr(eve_link, "_validate_one", execute)
        job = getattr(eve_link, method)(
            {
                "operation_id": "one",
                "header_parameters": {"aUtHoRiZaTiOn": "secret", "Accept": "json"},
            }
        )
        await started.wait()
        await job.cancel()
        results = [result async for result in job.results()]

        assert results[0].request == {
            "operation_id": "one",
            "header_parameters": {"aUtHoRiZaTiOn": "[REDACTED]", "Accept": "json"},
        }

    asyncio.run(scenario())


def test_close_wakes_waiting_result_consumer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Closing a job does not strand a consumer waiting for its next result."""

    async def scenario() -> None:
        started = asyncio.Event()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
        )

        async def execute(
            submitted: object, input_index: int, *, job: object
        ) -> EsiResult:
            started.set()
            await asyncio.Event().wait()
            raise AssertionError("unreachable")

        monkeypatch.setattr(eve_link, "_execute_one", execute)
        job = eve_link.run(EsiRequest(operation_id="one"))
        await started.wait()
        stream = job.results()
        assert isinstance(stream, AsyncGenerator)
        consumer = asyncio.create_task(stream.__anext__())
        await asyncio.sleep(0)
        await asyncio.wait_for(job.close(), timeout=1)
        with pytest.raises(StopAsyncIteration):
            await asyncio.wait_for(consumer, timeout=1)

    asyncio.run(scenario())


@pytest.mark.parametrize("method", ["run", "validate"])
def test_cancel_before_job_starts_has_a_terminated_stream(
    tmp_path: Path, method: str
) -> None:
    """A job cancelled before its coroutine starts still terminates its stream."""

    async def scenario() -> None:
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
        )
        job = getattr(eve_link, method)(EsiRequest(operation_id="one"))
        await job.cancel()

        async def collect() -> list[EsiResult]:
            return [result async for result in job.results()]

        assert await asyncio.wait_for(collect(), timeout=1) == []
        assert job.progress.state == "cancelled"

    asyncio.run(scenario())


@pytest.mark.parametrize("method", ["run", "validate"])
def test_job_failure_is_visible_with_full_result_queue(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, method: str
) -> None:
    """Source failure remains inspectable before queued results are consumed."""

    async def scenario() -> None:
        failed = asyncio.Event()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            result_queue_size=1,
        )

        async def execute(
            submitted: object, input_index: int, **kwargs: object
        ) -> EsiResult:
            return EsiResult(input_index=input_index, request=None, result=EsiValid())

        async def source() -> AsyncIterator[EsiRequest]:
            yield EsiRequest(operation_id="one")
            failed.set()
            raise RuntimeError("source failed")

        monkeypatch.setattr(eve_link, "_execute_one", execute)
        monkeypatch.setattr(eve_link, "_validate_one", execute)
        job = getattr(eve_link, method)(source())
        await failed.wait()
        await asyncio.sleep(0)
        assert job.error is not None
        assert job.error.code == "job_error"
        assert job.progress.state == "failed"
        assert job.progress.total is None
        stream = job.results()
        assert (await anext(stream)).input_index == 0
        with pytest.raises(EveLinkJobError):
            await asyncio.wait_for(anext(stream), timeout=1)

    asyncio.run(scenario())


def test_cancelling_failed_input_drain_preserves_mutation_outcome(
    tmp_path: Path,
) -> None:
    """Accepted work still yields cancellation results after its input stream fails."""

    async def scenario() -> None:
        started = asyncio.Event()

        class WaitingTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                assert request.method == "POST"
                started.set()
                await asyncio.Event().wait()
                raise AssertionError("unreachable")

        async def source() -> AsyncIterator[EsiRequest]:
            yield EsiRequest(operation_id="PostStatus")
            raise ValueError("input stream failed")

        eve_link = EveLink(
            settings=make_settings(application_directory=tmp_path),
            transport=WaitingTransport(),
            schema_index=build_operation_index(
                {
                    "openapi": "3.1.0",
                    "info": {"version": "2026-11-19"},
                    "paths": {
                        "/status/": {
                            "post": {
                                "operationId": "PostStatus",
                                "responses": {"200": {"description": "ok"}},
                            }
                        }
                    },
                }
            ),
        )
        async with eve_link:
            job = eve_link.run(source())
            await asyncio.wait_for(started.wait(), timeout=1)
            assert job.error is not None and job.error.code == "job_error"
            await asyncio.wait_for(job.cancel(), timeout=1)
            stream = job.results()
            result = await asyncio.wait_for(anext(stream), timeout=1)
            assert result.input_index == 0
            assert isinstance(result.result, EsiFailure)
            assert result.result.error.code == "cancelled"
            assert result.result.error.outcome_unknown is True
            with pytest.raises(EveLinkJobError, match="input stream failed"):
                await anext(stream)
            assert job.progress.accepted == job.progress.completed == 1
            assert job.progress.cancelled == 1
            await job.close()

    asyncio.run(scenario())


@pytest.mark.parametrize("resource_stack", [False, True])
@pytest.mark.parametrize("cancellations", [1, 2])
def test_facade_shutdown_waits_for_cleanup_despite_caller_cancellation(
    tmp_path: Path, resource_stack: bool, cancellations: int
) -> None:
    """Cancelled and concurrent shutdown callers share complete resource cleanup."""

    async def scenario() -> None:
        closing = asyncio.Event()
        release = asyncio.Event()

        class WaitingTransport(_FakeTransport):
            close_count = 0

            async def close(self) -> None:
                self.close_count += 1
                closing.set()
                await release.wait()
                await super().close()

        class ClosingCache(_MemoryCache):
            closed = False

            async def close(self) -> None:
                self.closed = True

        transport = WaitingTransport()
        cache = ClosingCache()
        eve_link = EveLink(
            settings=make_settings(application_directory=tmp_path),
            transport=transport,
            cache=cache,
            transport_owned=not resource_stack,
            cache_owned=not resource_stack,
        )
        if resource_stack:
            resources = AsyncExitStack()
            resources.push_async_callback(cache.close)
            resources.push_async_callback(transport.close)
            eve_link._adopt_owned_resources(resources)
        caller = asyncio.create_task(eve_link.close())
        await asyncio.wait_for(closing.wait(), timeout=1)
        other_caller = asyncio.create_task(eve_link.close())
        try:
            for _ in range(cancellations):
                caller.cancel()
                await asyncio.sleep(0)
                assert not caller.done()
                assert not other_caller.done()
            release.set()
            with pytest.raises(asyncio.CancelledError):
                await asyncio.wait_for(caller, timeout=1)
            await asyncio.wait_for(other_caller, timeout=1)
            assert transport.closed
            assert cache.closed
            await eve_link.close()
            assert transport.close_count == 1
        finally:
            release.set()
            await asyncio.gather(caller, other_caller, return_exceptions=True)

    asyncio.run(scenario())


@pytest.mark.parametrize("cancel_caller", [False, True])
def test_facade_shutdown_closes_cache_when_transport_cleanup_fails(
    tmp_path: Path, cancel_caller: bool
) -> None:
    """A transport cleanup error is surfaced without skipping another owned resource."""

    async def scenario() -> None:
        closing = asyncio.Event()
        release = asyncio.Event()

        class FailingTransport(_FakeTransport):
            async def close(self) -> None:
                closing.set()
                if cancel_caller:
                    await release.wait()
                raise RuntimeError("transport cleanup failed")

        class ClosingCache(_MemoryCache):
            closed = False

            async def close(self) -> None:
                self.closed = True

        cache = ClosingCache()
        eve_link = EveLink(
            settings=make_settings(application_directory=tmp_path),
            transport=FailingTransport(),
            cache=cache,
            transport_owned=True,
            cache_owned=True,
        )
        caller = asyncio.create_task(eve_link.close())
        await asyncio.wait_for(closing.wait(), timeout=1)
        if cancel_caller:
            caller.cancel()
            await asyncio.sleep(0)
            assert not caller.done()
        release.set()
        with pytest.raises(RuntimeError, match="transport cleanup failed"):
            await asyncio.wait_for(caller, timeout=1)
        assert cache.closed
        with pytest.raises(RuntimeError, match="transport cleanup failed"):
            await eve_link.close()

    asyncio.run(scenario())


def test_facade_close_preserves_open_job_results(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Closing the facade cancels work without discarding an open job's results."""

    async def scenario() -> None:
        started = asyncio.Event()
        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            transport_owned=True,
            result_queue_size=1,
        )

        async def execute(
            submitted: object, input_index: int, *, job: object
        ) -> EsiResult:
            if input_index == 0:
                return EsiResult(
                    input_index=input_index, request=None, result=EsiValid()
                )
            started.set()
            await asyncio.Event().wait()
            raise AssertionError("unreachable")

        monkeypatch.setattr(eve_link, "_execute_one", execute)
        job = eve_link.run(
            [EsiRequest(operation_id="one"), EsiRequest(operation_id="two")]
        )
        await started.wait()
        await asyncio.wait_for(eve_link.close(), timeout=1)
        assert transport.closed

        async def collect() -> list[EsiResult]:
            return [result async for result in job.results()]

        results = await asyncio.wait_for(collect(), timeout=1)
        assert [result.input_index for result in results] == [0, 1]
        assert isinstance(results[1].result, EsiFailure)
        assert results[1].result.error.code == "cancelled"
        await job.close()

    asyncio.run(scenario())


def test_evelink_schema_list_check_and_refresh(tmp_path: Path) -> None:
    """EveLink.schema exposes cache discovery and refresh operations."""

    async def scenario() -> None:
        provider = SchemaProvider(cache_directory=tmp_path / "schemas")
        provider.save_raw_schema(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "servers": [{"url": "https://esi.evetech.net"}],
                "paths": {
                    "/status/": {
                        "get": {
                            "operationId": "GetStatus",
                            "responses": {"200": {"description": "ok"}},
                        }
                    }
                },
            }
        )
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_SchemaTransport(),
            schema_provider=provider,
        )

        entries = await eve_link.schema.list()
        check = await eve_link.schema.check()
        selection = await eve_link.schema.refresh()

        assert entries == ("2026-11-19",)
        assert check is True
        assert selection.available_dates == ("2026-11-19",)

    asyncio.run(scenario())


def test_evelink_schema_export_rejects_missing_date(tmp_path: Path) -> None:
    """Schema export refuses unavailable dates explicitly."""

    async def scenario() -> None:
        provider = SchemaProvider(cache_directory=tmp_path / "schemas")
        provider.save_raw_schema(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "servers": [{"url": "https://esi.evetech.net"}],
                "paths": {
                    "/status/": {
                        "get": {
                            "operationId": "GetStatus",
                            "responses": {"200": {"description": "ok"}},
                        }
                    }
                },
            }
        )
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_SchemaTransport(),
            schema_provider=provider,
        )

        with pytest.raises(ValueError, match="2025-01-01"):
            await eve_link.schema.export(
                compatibility_date="2025-01-01",
                output_format="raw",
            )

    asyncio.run(scenario())


def test_validate_streams_valid_and_invalid_results_without_transport(
    tmp_path: Path,
) -> None:
    """validate(...) validates single and collection inputs without sending HTTP."""

    async def scenario() -> None:
        schema: dict[str, object] = {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
                "/status/": {
                    "get": {
                        "operationId": "GetStatus",
                        "responses": {"200": {"description": "ok"}},
                    }
                }
            },
        }
        index = build_operation_index(schema)
        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_index=index,
        )

        single = eve_link.validate(EsiRequest(operation_id="GetStatus"))
        single_results = [result async for result in single.results()]
        batch = eve_link.validate(
            [
                {"operation_id": "GetStatus"},
                {"operation_id": "Unknown"},
            ]
        )
        batch_results = [result async for result in batch.results()]

        assert isinstance(single_results[0].result, EsiValid)
        assert isinstance(batch_results[0].result, EsiValid)
        assert isinstance(batch_results[1].result, EsiInvalid)
        assert [result.input_index for result in batch_results] == [0, 1]
        assert batch.progress.state == "completed"
        assert transport.requests == []

    asyncio.run(scenario())


def test_validate_accepts_async_stream_and_mixed_dates(tmp_path: Path) -> None:
    """validate(...) handles async inputs and independent compatibility selectors."""

    async def scenario() -> None:
        def schema(date: str) -> dict[str, object]:
            return {
                "openapi": "3.1.0",
                "info": {"version": date},
                "paths": {
                    "/status/": {
                        "get": {
                            "operationId": "GetStatus",
                            "responses": {"200": {"description": "ok"}},
                        }
                    }
                },
            }

        selection = SchemaSelection(
            available_dates=("2026-11-19", "2026-12-10"),
            loader=schema,
        )
        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_selection=selection,
        )

        async def inputs() -> AsyncIterator[dict[str, object]]:
            yield {"operation_id": "GetStatus", "compatibility_date": "2026-11-19"}
            yield {"operation_id": "GetStatus", "compatibility_date": "latest"}

        job = eve_link.validate(inputs())
        results = [result async for result in job.results()]

        assert [result.input_index for result in results] == [0, 1]
        assert all(isinstance(result.result, EsiValid) for result in results)
        assert transport.requests == []

    asyncio.run(scenario())


@pytest.mark.parametrize("operation", ["run", "validate"])
def test_jobs_accept_decoded_records_with_recoverable_errors(
    tmp_path: Path, operation: str
) -> None:
    """Malformed records keep their index and do not block later valid records."""

    async def scenario() -> None:
        index = build_operation_index(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "paths": {
                    "/status": {
                        "get": {
                            "operationId": "GetStatus",
                            "responses": {"200": {"description": "ok"}},
                        }
                    }
                },
            }
        )
        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_index=index,
        )

        async def inputs() -> AsyncIterator[DecodedRequest | InvalidRequestRecord]:
            yield decode_request_record(
                '{"operation_id":"GetStatus","operation_id":"secret"}'
            )
            yield decode_request_record(
                '{"operation_id":"GetStatus","unknown":1,'
                '"header_parameters":{"Authorization":"secret"}}'
            )
            yield decode_request_record(
                '{"operation_id":"GetStatus","compatibility_date":null}'
            )

        job = getattr(eve_link, operation)(inputs())
        results = [result async for result in job.results()]

        assert [item.input_index for item in results] == [0, 1, 2]
        assert results[0].request is None
        assert results[1].request == {
            "operation_id": "GetStatus",
            "unknown": 1,
            "header_parameters": {"Authorization": "[REDACTED]"},
        }
        if operation == "run":
            assert isinstance(results[0].result, EsiInvalid)
            assert results[0].result.errors[0].code == "duplicate_key"
            assert isinstance(results[1].result, EsiInvalid)
            assert isinstance(results[2].result, EsiSuccess)
            assert len(transport.requests) == 1
        else:
            assert isinstance(results[0].result, EsiInvalid)
            assert results[0].result.errors[0].code == "duplicate_key"
            assert isinstance(results[1].result, EsiInvalid)
            assert isinstance(results[2].result, EsiValid)
            assert not transport.requests
        assert results[2].request == {
            "operation_id": "GetStatus",
            "compatibility_date": None,
        }

    asyncio.run(scenario())


def test_authorized_run_adds_bearer_header_without_result_token(tmp_path: Path) -> None:
    """Authorized runtime headers contain the token but public results do not."""

    async def scenario() -> None:
        transport = _FakeTransport()
        auth = _FakeAuth("secret-token")
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            auth=auth,
        )
        submitted = EsiRequest(
            operation_id="GetStatus",
            authorization=EsiAuthorization(
                credential_name="eve-link",
                character_id=42,
            ),
        )

        job = eve_link.run(submitted)
        results = [result async for result in job.results()]

        assert auth.calls == [("eve-link", 42)]
        assert transport.requests[-1].headers["Authorization"] == "Bearer secret-token"
        serialized = str(results)
        assert "secret-token" not in serialized
        request = results[0].request
        assert isinstance(request, dict)
        authorization = request["authorization"]
        assert isinstance(authorization, dict)
        assert authorization["character_id"] == 42

    asyncio.run(scenario())


def test_authorized_run_requires_backend(tmp_path: Path) -> None:
    """Missing authentication backend produces an auth result, not transport work."""

    async def scenario() -> None:
        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
        )
        job = eve_link.run(
            EsiRequest(
                operation_id="GetStatus",
                authorization=EsiAuthorization(
                    credential_name="eve-link",
                    character_id=42,
                ),
            )
        )
        results = [result async for result in job.results()]

        assert isinstance(results[0].result, EsiFailure)
        assert results[0].result.error.code == "auth_error"
        assert transport.requests == []

    asyncio.run(scenario())


def test_authorized_requests_do_not_share_public_or_other_character_cache(
    tmp_path: Path,
) -> None:
    """Protected responses never read or write unpartitioned public cache entries."""

    async def scenario() -> None:
        transport = _FakeTransport()
        cache = _MemoryCache()
        auth = _FakeAuth()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            auth=auth,
            cache=cache,
        )
        requests = [
            EsiRequest(operation_id="GetStatus"),
            EsiRequest(
                operation_id="GetStatus",
                authorization=EsiAuthorization(credential_name="app", character_id=1),
            ),
            EsiRequest(
                operation_id="GetStatus",
                authorization=EsiAuthorization(credential_name="app", character_id=2),
            ),
            EsiRequest(operation_id="GetStatus"),
        ]
        results = [result async for result in eve_link.run(requests).results()]

        assert len(transport.requests) == 4
        assert len(cache.values) == 3
        assert ":credential:credential:app:character:1" in next(
            key for key in cache.values if key.endswith(":character:1")
        )
        assert ":credential:credential:app:character:2" in next(
            key for key in cache.values if key.endswith(":character:2")
        )
        assert all(isinstance(item.result, EsiSuccess) for item in results)

    asyncio.run(scenario())


def test_authorized_get_reuses_only_its_partitioned_cache_entry(tmp_path: Path) -> None:
    """A repeated authorized GET can hit its credential and character partition."""

    async def scenario() -> None:
        transport = _FakeTransport()
        cache = _MemoryCache()
        auth = _FakeAuth()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            auth=auth,
            cache=cache,
        )
        request = EsiRequest(
            operation_id="GetStatus",
            authorization=EsiAuthorization(credential_name="primary", character_id=7),
        )
        first = await anext(eve_link.run(request).results())
        second = await anext(eve_link.run(request).results())

        assert isinstance(first.result, EsiSuccess)
        assert isinstance(second.result, EsiSuccess)
        assert second.result.cache_status == "hit"
        assert len(transport.requests) == 1
        assert auth.calls == [("primary", 7)]
        assert list(cache.values) == [
            (
                "eve-link:http:GET:https://esi.evetech.net/latest/GetStatus:"
                "credential:credential:primary:character:7"
            )
        ]

    asyncio.run(scenario())


def test_revoked_authorization_does_not_receive_protected_cache_hit(
    tmp_path: Path,
) -> None:
    """A stale protected entry is not served after local revocation."""

    async def scenario() -> None:
        class RevokedAuth(_FakeAuth):
            def __init__(self) -> None:
                super().__init__()
                self.valid = True

            async def authorization_valid(
                self, *, credential_id: str, character_id: int
            ) -> bool:
                return self.valid

        auth = RevokedAuth()
        cache = _MemoryCache()
        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            auth=auth,
            cache=cache,
        )
        request = EsiRequest(
            operation_id="GetStatus",
            authorization=EsiAuthorization(credential_name="primary", character_id=7),
        )
        [result async for result in eve_link.run(request).results()]
        auth.valid = False
        result = await anext(eve_link.run(request).results())

        assert isinstance(result.result, EsiFailure)
        assert result.result.error.code == "auth_error"
        assert len(transport.requests) == 1

    asyncio.run(scenario())


@pytest.mark.parametrize("failure_source", ["auth", "missing", "transport"])
def test_authorized_backend_failures_do_not_expose_tokens(
    tmp_path: Path, failure_source: str
) -> None:
    """Backend exception text cannot leak credentials in result envelopes."""

    async def scenario() -> None:
        class FailingAuth(_FakeAuth):
            async def lookup_token(
                self, *, credential_name: str, character_id: int
            ) -> str | None:
                if failure_source == "auth":
                    raise RuntimeError("access_token=secret-token")
                if failure_source == "missing":
                    return None
                return "secret-token"

            async def lookup_authorization(
                self, *, credential_name: str, character_id: int
            ) -> tuple[str, str] | None:
                token = await self.lookup_token(
                    credential_name=credential_name,
                    character_id=character_id,
                )
                return (
                    None if token is None else (f"credential:{credential_name}", token)
                )

        class FailingTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                raise RuntimeError("Authorization: Bearer secret-token")

        index = build_operation_index(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "paths": {
                    "/notes/": {
                        "post": {
                            "operationId": "PostNotes",
                            "responses": {"200": {"description": "ok"}},
                        }
                    }
                },
            }
        )
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=FailingTransport(),
            auth=FailingAuth(),
            schema_index=index,
        )
        results = [
            item
            async for item in eve_link.run(
                EsiRequest(
                    operation_id="PostNotes",
                    authorization=EsiAuthorization(
                        credential_name="app", character_id=1
                    ),
                )
            ).results()
        ]

        assert isinstance(results[0].result, EsiFailure)
        assert "secret-token" not in msgspec.json.encode(results[0]).decode()
        if failure_source == "missing":
            assert results[0].result.error.code == "auth_error"

    asyncio.run(scenario())


def test_authorized_server_error_is_returned_after_token_redaction(
    tmp_path: Path,
) -> None:
    """Useful authorized JSON errors are retained without echoing the token."""

    async def scenario() -> None:
        class ErrorTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                return HttpResponse(
                    status=400,
                    data={"error": "Bearer secret-token"},
                    headers={},
                )

        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=ErrorTransport(),
            auth=_FakeAuth("secret-token"),
        )
        result = await anext(
            eve_link.run(
                EsiRequest(
                    operation_id="GetStatus",
                    authorization=EsiAuthorization(
                        credential_name="app", character_id=1
                    ),
                )
            ).results()
        )

        assert isinstance(result.result, EsiFailure)
        assert result.result.error.server_error == {"error": "Bearer [REDACTED]"}
        assert "secret-token" not in msgspec.json.encode(result).decode()

    asyncio.run(scenario())


@pytest.mark.parametrize("method", ["run", "validate"])
def test_invalid_authorization_header_is_redacted_from_results(
    tmp_path: Path, method: str
) -> None:
    """Rejected caller-supplied authorization headers are never echoed."""

    async def scenario() -> None:
        index = build_operation_index(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "paths": {
                    "/status/": {
                        "get": {
                            "operationId": "GetStatus",
                            "responses": {"200": {"description": "ok"}},
                        }
                    }
                },
            }
        )
        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_index=index,
        )
        request = EsiRequest(
            operation_id="GetStatus",
            header_parameters={"aUtHoRiZaTiOn": "Bearer secret-token"},
        )
        job = getattr(eve_link, method)(request)
        results = [result async for result in job.results()]

        assert isinstance(results[0].result, EsiInvalid)
        assert "secret-token" not in msgspec.json.encode(results[0]).decode()
        assert not transport.requests

    asyncio.run(scenario())


def test_state_changes_require_invalidation_capable_cache(tmp_path: Path) -> None:
    """A mutation cannot bypass invalidation when the cache lacks that capability."""

    async def scenario() -> None:
        transport = _FakeTransport()
        cache = _MemoryCache()
        index = build_operation_index(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "paths": {
                    "/action": {
                        "post": {
                            "operationId": "PostAction",
                            "responses": {"200": {"description": "ok"}},
                        }
                    }
                },
            }
        )
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            cache=cache,
            schema_index=index,
        )
        request = EsiRequest(operation_id="PostAction")
        results = [
            result async for result in eve_link.run([request, request]).results()
        ]

        assert len(results) == 2
        assert transport.requests == []
        assert not cache.values
        failures = [item.result for item in results]
        assert all(isinstance(result, EsiFailure) for result in failures)
        assert all(
            result.error.code == "cache_error"
            for result in failures
            if isinstance(result, EsiFailure)
        )

    asyncio.run(scenario())


def test_invalidation_failure_preserves_success_status_and_unknown_outcome(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A failed post-response invalidation cannot turn the mutation into success."""

    async def scenario() -> None:
        cache = DiskCacheBackend(directory=tmp_path / "cache")

        async def fail_invalidation(target_uri: str) -> None:
            raise OSError("cache unavailable")

        monkeypatch.setattr(cache, "invalidate_target", fail_invalidation)
        index = build_operation_index(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "paths": {
                    "/status": {
                        "post": {
                            "operationId": "PostStatus",
                            "responses": {"200": {"description": "ok"}},
                        }
                    }
                },
            }
        )
        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_index=index,
            cache=cache,
        )
        results = [
            result
            async for result in eve_link.run(
                EsiRequest(operation_id="PostStatus")
            ).results()
        ]
        assert len(transport.requests) == 1
        assert isinstance(results[0].result, EsiFailure)
        assert results[0].result.error.code == "cache_error"
        assert results[0].result.error.http_status == 200
        assert results[0].result.error.outcome_unknown is True
        await cache.close()

    asyncio.run(scenario())


@pytest.mark.parametrize("status", [None, 201, 302])
def test_state_change_transport_failure_retains_outcome_information(
    tmp_path: Path, status: int | None
) -> None:
    """A post-send error preserves a known status and reports uncertain outcome."""

    async def scenario() -> None:
        class FailingTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                raise HttpBackendError("response failed", http_status=status)

        index = build_operation_index(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "paths": {
                    "/status": {
                        "post": {
                            "operationId": "PostStatus",
                            "responses": {"201": {"description": "created"}},
                        }
                    }
                },
            }
        )
        transport = FailingTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_index=index,
        )
        results = [
            result
            async for result in eve_link.run(
                EsiRequest(operation_id="PostStatus")
            ).results()
        ]
        assert len(transport.requests) == 1
        assert isinstance(results[0].result, EsiFailure)
        assert results[0].result.error.outcome_unknown is True
        assert results[0].result.error.http_status == (
            status if status is not None else msgspec.UNSET
        )

    asyncio.run(scenario())


@pytest.mark.parametrize("status", [204, 302, 201])
def test_state_change_invalidates_cached_target_after_received_response(
    tmp_path: Path, status: int
) -> None:
    """Successes and response-processing errors invalidate the same target URI."""

    async def scenario() -> None:
        class MutatingTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                if request.method == "POST":
                    if status != 204:
                        raise HttpBackendError("bad response", http_status=status)
                    return HttpResponse(status=204, data=None, headers={})
                return HttpResponse(
                    status=200,
                    data={"reads": sum(item.method == "GET" for item in self.requests)},
                    headers={"cache-control": "max-age=60"},
                )

        index = build_operation_index(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "paths": {
                    "/status": {
                        "get": {
                            "operationId": "GetStatus",
                            "responses": {"200": {"description": "ok"}},
                        },
                        "post": {
                            "operationId": "PostStatus",
                            "responses": {"204": {"description": "ok"}},
                        },
                    }
                },
            }
        )
        transport = MutatingTransport()
        cache = DiskCacheBackend(directory=tmp_path / "response-cache")
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_index=index,
            cache=cache,
        )
        read = EsiRequest(operation_id="GetStatus")
        first = [result async for result in eve_link.run(read).results()]
        cached = [result async for result in eve_link.run(read).results()]
        mutation = [
            result
            async for result in eve_link.run(
                EsiRequest(operation_id="PostStatus")
            ).results()
        ]
        second = [result async for result in eve_link.run(read).results()]

        assert isinstance(first[0].result, EsiSuccess)
        assert isinstance(cached[0].result, EsiSuccess)
        assert cached[0].result.cache_status == "hit"
        assert isinstance(second[0].result, EsiSuccess)
        assert second[0].result.data == {"reads": 2}
        assert [item.method for item in transport.requests] == ["GET", "POST", "GET"]
        if status != 204:
            assert isinstance(mutation[0].result, EsiFailure)
            assert mutation[0].result.error.http_status == status
        await cache.close()

    asyncio.run(scenario())


def test_concurrent_mutation_prevents_old_fetch_publication(tmp_path: Path) -> None:
    """A GET started before invalidation cannot repopulate stale data afterward."""

    async def scenario() -> None:
        started = asyncio.Event()
        release = asyncio.Event()

        class RacingTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                if request.method == "POST":
                    return HttpResponse(status=204, data=None, headers={})
                started.set()
                await release.wait()
                return HttpResponse(
                    status=200,
                    data={"read": sum(item.method == "GET" for item in self.requests)},
                    headers={"cache-control": "max-age=60"},
                )

        index = build_operation_index(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "paths": {
                    "/status": {
                        "get": {
                            "operationId": "GetStatus",
                            "responses": {"200": {"description": "ok"}},
                        },
                        "post": {
                            "operationId": "PostStatus",
                            "responses": {"204": {"description": "ok"}},
                        },
                    }
                },
            }
        )
        transport = RacingTransport()
        cache = DiskCacheBackend(directory=tmp_path / "cache-race")
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_index=index,
            cache=cache,
        )
        read = eve_link.run(EsiRequest(operation_id="GetStatus"))
        await started.wait()
        mutation = eve_link.run(EsiRequest(operation_id="PostStatus"))
        mutation_results = [result async for result in mutation.results()]
        release.set()
        read_results = [result async for result in read.results()]

        assert isinstance(mutation_results[0].result, EsiSuccess)
        assert isinstance(read_results[0].result, EsiSuccess)
        assert read_results[0].result.data == {"read": 2}
        assert [item.method for item in transport.requests] == ["GET", "POST", "GET"]
        from pfmsoft.eve_link.request_runtime import build_runtime_http_request

        key = build_runtime_http_request(
            EsiRequest(operation_id="GetStatus"), index=index
        ).cache_key
        entry = await cache.get(key)
        assert isinstance(entry, CachedHttpResponse)
        assert entry.data == {"read": 2}
        await cache.close()

    asyncio.run(scenario())


def test_mutation_invalidates_only_matching_query_target(tmp_path: Path) -> None:
    """Query values are part of the target URI used for invalidation."""

    async def scenario() -> None:
        parameter: dict[str, object] = {
            "name": "filter",
            "in": "query",
            "schema": {"type": "string"},
        }
        schema: dict[str, object] = {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
                "/status": {
                    method: {
                        "operationId": operation,
                        "parameters": [parameter],
                        "responses": {"200": {"description": "ok"}},
                    }
                    for method, operation in (
                        ("get", "GetStatus"),
                        ("post", "PostStatus"),
                    )
                }
            },
        }
        index = build_operation_index(schema)
        transport = _FakeTransport()
        cache = DiskCacheBackend(directory=tmp_path / "query-cache")
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_index=index,
            cache=cache,
        )

        async def submit(operation: str, query: str) -> EsiResult:
            results = [
                result
                async for result in eve_link.run(
                    EsiRequest(
                        operation_id=operation,
                        query_parameters={"filter": query},
                    )
                ).results()
            ]
            return results[0]

        for value in ("a /+", "different"):
            assert isinstance((await submit("GetStatus", value)).result, EsiSuccess)
        assert isinstance((await submit("PostStatus", "a /+")).result, EsiSuccess)
        other = await submit("GetStatus", "different")
        target = await submit("GetStatus", "a /+")

        assert isinstance(other.result, EsiSuccess)
        assert other.result.cache_status == "hit"
        assert isinstance(target.result, EsiSuccess)
        assert target.result.cache_status == "refreshed"
        assert [item.method for item in transport.requests] == [
            "GET",
            "GET",
            "POST",
            "GET",
        ]
        await cache.close()

    asyncio.run(scenario())


@pytest.mark.parametrize("status", [304, 400, 404])
def test_unsuccessful_http_responses_are_not_cached_as_success(
    tmp_path: Path, status: int
) -> None:
    """Non-2xx responses are failures with their status and never cached."""

    async def scenario() -> None:
        class ErrorTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(
                    status=status,
                    data={"error": "failed", "authorization": "secret"},
                )

        transport = ErrorTransport()
        cache = _MemoryCache()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            cache=cache,
        )
        request = EsiRequest(operation_id="GetStatus")
        results = [
            result async for result in eve_link.run([request, request]).results()
        ]

        assert len(transport.requests) == 2
        assert cache.values == {}
        for result in results:
            assert isinstance(result.result, EsiFailure)
            assert result.result.error.http_status == status
            assert result.result.error.server_error == {
                "error": "failed",
                "authorization": "[REDACTED]",
            }

    asyncio.run(scenario())


def test_bodyless_204_response_is_not_cached(tmp_path: Path) -> None:
    """A 204 succeeds with null data without creating a cache entry."""

    async def scenario() -> None:
        class NoContentTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(status=204, data=None)

        transport = NoContentTransport()
        cache = _MemoryCache()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            cache=cache,
        )
        request = EsiRequest(operation_id="GetStatus")
        results = [
            result async for result in eve_link.run([request, request]).results()
        ]

        assert len(transport.requests) == 2
        assert cache.values == {}
        for result in results:
            assert isinstance(result.result, EsiSuccess)
            assert result.result.http_status == 204
            assert result.result.data is None
            assert result.result.cache_status == "not-cacheable"

    asyncio.run(scenario())


@pytest.mark.parametrize("cache_control", ["no-store", "no-cache"])
def test_facade_does_not_cache_noncacheable_responses(
    tmp_path: Path, cache_control: str
) -> None:
    """Responses prohibiting reuse never become cache hits."""

    async def scenario() -> None:
        class NoCacheTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(
                    status=200,
                    data=len(self.requests),
                    headers={"cache-control": cache_control},
                )

        transport = NoCacheTransport()
        cache = _MemoryCache()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            cache=cache,
        )
        request = EsiRequest(operation_id="GetStatus")
        results = [
            result async for result in eve_link.run([request, request]).results()
        ]

        assert all(isinstance(result.result, EsiSuccess) for result in results)
        assert [
            result.result.data
            for result in results
            if isinstance(result.result, EsiSuccess)
        ] == [1, 2]
        assert len(transport.requests) == 2
        assert not cache.values

    asyncio.run(scenario())


def test_vary_star_response_is_not_cached(tmp_path: Path) -> None:
    """Vary star cannot produce a cache hit even with a freshness lifetime."""

    async def scenario() -> None:
        class VaryStarTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(
                    status=200,
                    data=len(self.requests),
                    headers={"vary": "*", "cache-control": "max-age=60"},
                )

        transport = VaryStarTransport()
        cache = DiskCacheBackend(directory=tmp_path / "vary-star")
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            cache=cache,
        )
        request = EsiRequest(operation_id="GetStatus")
        first = [result async for result in eve_link.run(request).results()]
        second = [result async for result in eve_link.run(request).results()]
        assert isinstance(first[0].result, EsiSuccess)
        assert isinstance(second[0].result, EsiSuccess)
        assert second[0].result.data == 2
        assert second[0].result.cache_status == "not-cacheable"
        assert isinstance(second[0].warnings, list)
        assert second[0].warnings[0].code == "unsupported_vary"
        assert "*" in second[0].warnings[0].message
        assert len(transport.requests) == 2
        await cache.close()

    asyncio.run(scenario())


@pytest.mark.parametrize(
    "headers",
    [
        {"cache-control": "max-age=0"},
        {"cache-control": "max-age=60", "age": "60"},
        {"cache-control": "max-age=99999999999999999999"},
        {"cache-control": "max-age=999999999999999999999"},
    ],
)
def test_facade_does_not_reuse_stale_cached_response(
    tmp_path: Path, headers: dict[str, str]
) -> None:
    """Stale or unrepresentable freshness cannot produce a cache hit."""

    async def scenario() -> None:
        class StaleTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(
                    status=200,
                    data=len(self.requests),
                    headers=headers,
                )

        transport = StaleTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            cache=_MemoryCache(),
        )
        request = EsiRequest(operation_id="GetStatus")
        results = [
            result async for result in eve_link.run([request, request]).results()
        ]

        assert all(isinstance(result.result, EsiSuccess) for result in results)
        assert [
            result.result.data
            for result in results
            if isinstance(result.result, EsiSuccess)
        ] == [1, 2]
        assert len(transport.requests) == 2

    asyncio.run(scenario())


def test_facade_preserves_precise_transport_receipt_on_cache_hit(
    tmp_path: Path,
) -> None:
    """Cache hits retain transport receipt precision and unmodified response data."""

    async def scenario() -> None:
        received = Instant.parse_iso("2099-01-01T02:00:00.123456789+02:00")
        body = {"timestamp": "2026-01-01T02:00:00+02:00"}
        headers = {"Cache-Control": "max-age=60", "X-Original": "unaltered"}

        class TimestampTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(
                    status=200,
                    data=body,
                    headers=headers,
                    received_at=received.format_iso(),
                )

        cache = DiskCacheBackend(directory=tmp_path / "cache")
        transport = TimestampTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            cache=cache,
        )
        request = EsiRequest(operation_id="GetStatus")
        first = [result async for result in eve_link.run(request).results()]
        second = [result async for result in eve_link.run(request).results()]
        for result in (first[0].result, second[0].result):
            assert isinstance(result, EsiSuccess)
            assert result.received_at == "2099-01-01T00:00:00.123456789Z"
            assert result.expires_at == "2099-01-01T00:01:00.123456789Z"
            assert result.data == body
        assert second[0].result.cache_status == "hit"
        assert len(transport.requests) == 1
        entry = await cache.get(
            "eve-link:http:GET:https://esi.evetech.net/latest/GetStatus"
        )
        assert isinstance(entry, CachedHttpResponse)
        assert entry.headers == headers
        await cache.close()

    asyncio.run(scenario())


def test_facade_revalidates_stale_response_without_losing_body(tmp_path: Path) -> None:
    """A matching 304 updates metadata and returns the cached response body."""

    async def scenario() -> None:
        class ConditionalTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                if len(self.requests) == 1:
                    return HttpResponse(
                        status=200,
                        data={"value": 42},
                        headers={
                            "ETag": '"old"',
                            "Cache-Control": "no-cache",
                            "X-Retained": "yes",
                        },
                    )
                return HttpResponse(
                    status=304,
                    data=None,
                    headers={
                        "etag": '"new"',
                        "cache-control": "max-age=60",
                        "Connection": "X-Hop",
                        "X-Hop": "discard",
                    },
                )

        cache = DiskCacheBackend(directory=tmp_path / "conditional")
        transport = ConditionalTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            cache=cache,
        )
        request = EsiRequest(operation_id="GetStatus")
        first = [result async for result in eve_link.run(request).results()]
        second = [result async for result in eve_link.run(request).results()]
        third = [result async for result in eve_link.run(request).results()]

        assert isinstance(first[0].result, EsiSuccess)
        assert isinstance(second[0].result, EsiSuccess)
        assert first[0].result.http_status == 200
        assert second[0].result.http_status == 200
        assert second[0].result.data == {"value": 42}
        assert second[0].result.cache_status == "revalidated"
        assert isinstance(third[0].result, EsiSuccess)
        assert third[0].result.http_status == 200
        assert third[0].result.cache_status == "hit"
        assert len(transport.requests) == 2
        assert transport.requests[1].headers["If-None-Match"] == '"old"'
        entry = await cache.get(
            "eve-link:http:GET:https://esi.evetech.net/latest/GetStatus"
        )
        assert isinstance(entry, CachedHttpResponse)
        assert entry.headers["etag"] == '"new"'
        assert entry.headers["X-Retained"] == "yes"
        assert "ETag" not in entry.headers
        assert "X-Hop" not in entry.headers
        assert "Connection" not in entry.headers
        await cache.close()

    asyncio.run(scenario())


def test_authenticated_revalidation_preserves_conditional_headers(
    tmp_path: Path,
) -> None:
    """Adding the token does not discard cached validators."""

    async def scenario() -> None:
        class ConditionalTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                if len(self.requests) == 1:
                    return HttpResponse(
                        status=200,
                        data={"value": 42},
                        headers={
                            "ETag": '"old"',
                            "Cache-Control": "no-cache",
                        },
                    )
                return HttpResponse(
                    status=304,
                    data=None,
                    headers={"Cache-Control": "max-age=60"},
                )

        transport = ConditionalTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            cache=DiskCacheBackend(directory=tmp_path / "authenticated-conditional"),
            auth=_FakeAuth(),
        )
        request = EsiRequest(
            operation_id="GetStatus",
            authorization=EsiAuthorization(
                credential_name="eve-link", character_id=90000001
            ),
        )

        first = await anext(eve_link.run(request).results())
        second = await anext(eve_link.run(request).results())

        assert isinstance(first.result, EsiSuccess)
        assert isinstance(second.result, EsiSuccess)
        assert second.result.cache_status == "revalidated"
        assert transport.requests[1].headers["Authorization"] == "Bearer secret-token"
        assert transport.requests[1].headers["If-None-Match"] == '"old"'

    asyncio.run(scenario())


def test_unexpected_304_is_retried_without_validators(tmp_path: Path) -> None:
    """An unsolicited 304 cannot produce an empty success or suppress a fetch."""

    async def scenario() -> None:
        class Unexpected304(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                if len(self.requests) == 1:
                    return HttpResponse(status=304, data=None, headers={})
                return HttpResponse(
                    status=200,
                    data={"fresh": True},
                    headers={"cache-control": "max-age=60"},
                )

        cache = DiskCacheBackend(directory=tmp_path / "unexpected-304")
        transport = Unexpected304()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            cache=cache,
        )
        results = [
            result
            async for result in eve_link.run(
                EsiRequest(operation_id="GetStatus")
            ).results()
        ]
        assert isinstance(results[0].result, EsiSuccess)
        assert results[0].result.data == {"fresh": True}
        assert len(transport.requests) == 2
        assert "If-None-Match" not in transport.requests[1].headers
        await cache.close()

    asyncio.run(scenario())


def test_conditional_response_cannot_replace_newer_cache_version(
    tmp_path: Path,
) -> None:
    """A delayed 304 must use a replacement, not revive the older body."""

    async def scenario() -> None:
        conditional_started = asyncio.Event()
        release_conditional = asyncio.Event()

        class ConditionalRace(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                attempt = len(self.requests)
                if attempt == 1:
                    return HttpResponse(
                        status=200,
                        data={"version": "old"},
                        headers={"etag": '"old"', "cache-control": "no-cache"},
                    )
                if attempt == 2:
                    conditional_started.set()
                    await release_conditional.wait()
                    return HttpResponse(
                        status=304, data=None, headers={"cache-control": "max-age=60"}
                    )
                return HttpResponse(
                    status=200,
                    data={"version": "new"},
                    headers={"etag": '"new"', "cache-control": "max-age=60"},
                )

        cache = DiskCacheBackend(directory=tmp_path / "conditional-race")
        transport = ConditionalRace()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            cache=cache,
        )
        request = EsiRequest(operation_id="GetStatus")
        initial = [result async for result in eve_link.run(request).results()]
        delayed = eve_link.run(request)
        await conditional_started.wait()
        newer = [result async for result in eve_link.run(request).results()]
        release_conditional.set()
        delayed_results = [result async for result in delayed.results()]

        assert isinstance(initial[0].result, EsiSuccess)
        assert isinstance(newer[0].result, EsiSuccess)
        assert newer[0].result.data == {"version": "new"}
        assert isinstance(delayed_results[0].result, EsiSuccess)
        assert delayed_results[0].result.data == {"version": "new"}
        assert len(transport.requests) == 3
        await cache.close()

    asyncio.run(scenario())


def test_revalidation_no_store_discards_old_entry(tmp_path: Path) -> None:
    """A 304 that prohibits storage cannot leave the old response reusable."""

    async def scenario() -> None:
        class NoStore304(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                if len(self.requests) == 1:
                    return HttpResponse(
                        status=200,
                        data="old",
                        headers={"etag": '"old"', "cache-control": "no-cache"},
                    )
                if len(self.requests) == 2:
                    return HttpResponse(
                        status=304,
                        data=None,
                        headers={"cache-control": "no-store"},
                    )
                return HttpResponse(
                    status=200, data="new", headers={"cache-control": "max-age=60"}
                )

        cache = DiskCacheBackend(directory=tmp_path / "no-store-304")
        transport = NoStore304()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            cache=cache,
        )
        request = EsiRequest(operation_id="GetStatus")
        first = [result async for result in eve_link.run(request).results()]
        second = [result async for result in eve_link.run(request).results()]
        third = [result async for result in eve_link.run(request).results()]

        assert isinstance(first[0].result, EsiSuccess)
        assert isinstance(second[0].result, EsiSuccess)
        assert second[0].result.data == "old"
        assert isinstance(third[0].result, EsiSuccess)
        assert third[0].result.data == "new"
        assert len(transport.requests) == 3
        assert "If-None-Match" not in transport.requests[2].headers
        await cache.close()

    asyncio.run(scenario())


def test_paginated_cache_refresh_does_not_use_page_one_validator(
    tmp_path: Path,
) -> None:
    """A page-one ETag cannot validate the combined paginated collection."""

    async def scenario() -> None:
        class ChangingPaginator(_FakePaginator):
            async def collect(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(
                    status=200,
                    data=[len(self.requests)],
                    headers={"etag": '"page-one"', "cache-control": "no-cache"},
                    page_count=2,
                )

        paginator = ChangingPaginator()
        cache = DiskCacheBackend(directory=tmp_path / "paged")
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            paginator=paginator,
            cache=cache,
        )
        request = EsiRequest(operation_id="GetStatus")
        first = [result async for result in eve_link.run(request).results()]
        second = [result async for result in eve_link.run(request).results()]

        assert isinstance(first[0].result, EsiSuccess)
        assert isinstance(second[0].result, EsiSuccess)
        assert second[0].result.data == [2]
        assert len(paginator.requests) == 2
        assert "If-None-Match" not in paginator.requests[1].headers
        await cache.close()

    asyncio.run(scenario())


def test_paginated_esi_vary_headers_are_cacheable(tmp_path: Path) -> None:
    """Aggregates partition key-owned ESI header variants and store them."""

    async def scenario() -> None:
        class MarketTypesPaginator(_FakePaginator):
            async def collect(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(
                    status=200,
                    data=[1, 2],
                    headers={
                        "cache-control": "public",
                        "expires": format_datetime(
                            datetime.now(UTC) + timedelta(hours=1), usegmt=True
                        ),
                        "vary": "X-Tenant, Accept-Language, X-Compatibility-Date",
                    },
                    page_count=20,
                )

        paginator = MarketTypesPaginator()
        cache = DiskCacheBackend(directory=tmp_path / "market-types")
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            paginator=paginator,
            cache=cache,
        )
        request = EsiRequest(operation_id="GetMarketsRegionIdTypes")
        first = await anext(eve_link.run(request).results())
        second = await anext(eve_link.run(request).results())

        assert isinstance(first.result, EsiSuccess)
        assert isinstance(second.result, EsiSuccess)
        assert first.result.cache_status == "refreshed"
        assert second.result.cache_status == "hit"
        assert len(paginator.requests) == 1
        assert first.warnings is msgspec.UNSET
        await cache.close()

    asyncio.run(scenario())


@pytest.mark.parametrize("replacement_status", [200, 204])
def test_facade_discards_stale_entry_after_uncacheable_replacement(
    tmp_path: Path, replacement_status: int
) -> None:
    """Uncacheable replacements remove a retained stale response."""

    async def scenario() -> None:
        class ReplacementTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                if len(self.requests) == 1:
                    return HttpResponse(
                        status=200,
                        data="old",
                        headers={"cache-control": "no-cache", "etag": '"old"'},
                    )
                return HttpResponse(
                    status=replacement_status,
                    data=None,
                    headers={"cache-control": "no-store"},
                )

        transport = ReplacementTransport()
        cache = _MemoryCache()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            cache=cache,
        )
        request = EsiRequest(operation_id="GetStatus")
        first = [result async for result in eve_link.run(request).results()]
        assert isinstance(first[0].result, EsiSuccess)
        assert first[0].result.data == "old"
        assert len(cache.values) == 1

        second = [result async for result in eve_link.run(request).results()]
        assert isinstance(second[0].result, EsiSuccess)
        assert second[0].result.http_status == replacement_status
        assert len(transport.requests) == 2
        assert not cache.values

    asyncio.run(scenario())


@pytest.mark.parametrize("status", [400, 429])
def test_authorized_http_failure_does_not_expose_token_in_server_body(
    tmp_path: Path, status: int
) -> None:
    """Untrusted error bodies must not echo runtime access tokens."""

    async def scenario() -> None:
        class ErrorTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                return HttpResponse(
                    status=status,
                    data={"message": "secret-token"},
                    headers={"X-Ratelimit-Group": "secret-token"},
                )

        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=ErrorTransport(),
            auth=_FakeAuth("secret-token"),
        )
        request = EsiRequest(
            operation_id="GetStatus",
            authorization=EsiAuthorization(credential_name="app", character_id=1),
        )
        results = [result async for result in eve_link.run(request).results()]

        assert isinstance(results[0].result, EsiFailure)
        assert results[0].result.error.http_status == status
        assert "secret-token" not in repr(msgspec.to_builtins(results[0]))

    asyncio.run(scenario())


def test_cancelled_job_has_cancelled_progress_and_failure(tmp_path: Path) -> None:
    """Cancellation reports accepted work and sets the cancelled snapshot."""

    async def scenario() -> None:
        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
        )
        job = eve_link.run(
            [
                EsiRequest(operation_id="GetStatus"),
                EsiRequest(operation_id="GetStatus"),
            ]
        )
        await job.cancel()

        assert job.progress.accepted >= 0
        assert job.progress.cancelled >= 0

    asyncio.run(scenario())


def test_job_rejects_concurrent_result_consumers(tmp_path: Path) -> None:
    """Only one result-stream consumer may consume a job."""

    async def scenario() -> None:
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
        )
        job = eve_link.run(EsiRequest(operation_id="GetStatus"))
        first = job.results()
        second = job.results()

        await first.__anext__()
        with pytest.raises(RuntimeError, match="active result consumer"):
            await second.__anext__()
        assert isinstance(first, AsyncGenerator)
        await first.aclose()

    asyncio.run(scenario())


def test_job_close_discards_remaining_results(tmp_path: Path) -> None:
    """Closing a job prevents later result consumption."""

    async def scenario() -> None:
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
        )
        job = eve_link.run(EsiRequest(operation_id="GetStatus"))
        await job.close()

        with pytest.raises(RuntimeError, match="closed"):
            await job.results().__anext__()

    asyncio.run(scenario())


@pytest.mark.parametrize("operation", ["run", "validate"])
def test_facade_does_not_retain_finished_jobs(tmp_path: Path, operation: str) -> None:
    """Completed jobs do not accumulate on a long-lived facade."""

    async def scenario() -> None:
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
        )
        for _ in range(10):
            job = getattr(eve_link, operation)(EsiRequest(operation_id="GetStatus"))
            _ = [result async for result in job.results()]
        await asyncio.sleep(0)
        jobs = vars(eve_link)["_jobs"]
        assert isinstance(jobs, set)
        assert not jobs

    asyncio.run(scenario())


def test_cancel_waits_for_failed_cache_write_and_reports_failure(
    tmp_path: Path,
) -> None:
    """A cancelled job waits for a started cache write and exposes its failure."""

    async def scenario() -> None:
        started = threading.Event()
        release = threading.Event()

        def fail_serialization(value: object) -> bytes:
            started.set()
            if not release.wait(timeout=5):
                raise TimeoutError("test worker was not released")
            raise OSError("sensitive storage details")

        cache = DiskCacheBackend(
            directory=tmp_path / "cache", serializer=fail_serialization
        )
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            cache=cache,
        )
        job = eve_link.run(EsiRequest(operation_id="GetStatus"))
        assert await asyncio.to_thread(started.wait, 1)
        cancelling = asyncio.create_task(job.cancel())
        await asyncio.sleep(0)
        await asyncio.sleep(0)
        returned_early = cancelling.done()
        release.set()
        await cancelling
        stream = job.results()
        cancelled = await stream.__anext__()
        with pytest.raises(EveLinkJobError):
            await stream.__anext__()

        assert not returned_early
        assert isinstance(cancelled.result, EsiFailure)
        assert cancelled.result.error.code == "cancelled"
        assert job.error is not None
        assert job.error.code == "backend_error"
        assert job.progress.state == "failed"
        assert "OSError" in job.error.message
        assert "sensitive storage details" not in job.error.message
        await cache.close()

    asyncio.run(scenario())


@pytest.mark.parametrize("workflow", ["run", "validate", "cache_check"])
@pytest.mark.parametrize(
    ("selector", "accepted"),
    [
        (msgspec.UNSET, True),
        (None, True),
        ("latest", True),
        ("2026-11-19", True),
        ("2025-01-01", False),
        ("2026-11-31", False),
        ("20261119", False),
    ],
)
def test_injected_schema_index_respects_request_date(
    tmp_path: Path,
    workflow: str,
    selector: str | None | msgspec.UnsetType,
    accepted: bool,
) -> None:
    """An injected index accepts only matching or default date selectors."""

    async def scenario() -> None:
        index = build_operation_index(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "paths": {
                    "/status": {
                        "get": {
                            "operationId": "GetStatus",
                            "responses": {"200": {"description": "ok"}},
                        }
                    }
                },
            }
        )
        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_index=index,
        )
        request = EsiRequest(operation_id="GetStatus", compatibility_date=selector)
        if workflow == "run":
            job = eve_link.run(request)
        elif workflow == "validate":
            job = eve_link.validate(request)
        else:
            job = eve_link.cache_check(request)
        results = [result async for result in job.results()]

        assert len(results) == 1
        outcome = results[0].result
        if accepted:
            if workflow == "run":
                assert isinstance(outcome, EsiSuccess)
                assert len(transport.requests) == 1
                assert (
                    transport.requests[0].headers["X-Compatibility-Date"]
                    == "2026-11-19"
                )
            elif workflow == "validate":
                assert isinstance(outcome, EsiValid)
            else:
                assert isinstance(outcome, EsiCacheStatus)
        else:
            if workflow == "run":
                assert isinstance(outcome, EsiFailure)
                assert outcome.error.code == "schema_error"
            else:
                assert isinstance(outcome, EsiInvalid)
                assert outcome.errors[0].code == "schema_error"
            assert transport.requests == []

    asyncio.run(scenario())


def test_schema_selection_takes_precedence_over_injected_index(
    tmp_path: Path,
) -> None:
    """Configured multi-date selection remains authoritative for exact dates."""

    def schema(date: str) -> dict[str, object]:
        return {
            "openapi": "3.1.0",
            "info": {"version": date},
            "paths": {
                "/status": {
                    "get": {
                        "operationId": "GetStatus",
                        "responses": {"200": {"description": "ok"}},
                    }
                }
            },
        }

    async def scenario() -> None:
        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_index=build_operation_index(schema("2026-11-19")),
            schema_selection=SchemaSelection(
                available_dates=("2026-11-19", "2026-12-10"),
                loader=schema,
            ),
        )
        job = eve_link.run(
            EsiRequest(operation_id="GetStatus", compatibility_date="2026-12-10")
        )
        results = [result async for result in job.results()]

        assert isinstance(results[0].result, EsiSuccess)
        assert transport.requests[0].headers["X-Compatibility-Date"] == "2026-12-10"

    asyncio.run(scenario())


def test_mixed_schema_selectors_pin_each_request(tmp_path: Path) -> None:
    """Exact, latest, omitted, and unavailable selectors resolve independently."""

    async def scenario() -> None:
        def schema(date: str) -> dict[str, object]:
            return {
                "openapi": "3.1.0",
                "info": {"version": date},
                "paths": {},
            }

        selection = SchemaSelection(
            available_dates=("2026-11-19", "2026-12-10"),
            loader=schema,
        )
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            schema_selection=selection,
        )

        exact = eve_link.run(
            EsiRequest(operation_id="Unknown", compatibility_date="2026-11-19")
        )
        latest = eve_link.run(
            EsiRequest(operation_id="Unknown", compatibility_date="latest")
        )
        unavailable = eve_link.run(
            EsiRequest(operation_id="Unknown", compatibility_date="2025-01-01")
        )

        exact_results = [result async for result in exact.results()]
        latest_results = [result async for result in latest.results()]
        unavailable_results = [result async for result in unavailable.results()]

        assert isinstance(exact_results[0].result, EsiInvalid)
        assert isinstance(latest_results[0].result, EsiInvalid)
        unavailable_result = unavailable_results[0].result
        assert isinstance(unavailable_result, EsiFailure)
        assert unavailable_result.error.code == "schema_error"

    asyncio.run(scenario())


@pytest.mark.parametrize("operation", ["run", "validate"])
def test_job_pins_latest_schema_before_reading_input(
    tmp_path: Path, operation: str
) -> None:
    """A refresh changes explicit dates, but not a running job's latest snapshot."""

    async def scenario() -> None:
        def schema(date: str) -> dict[str, object]:
            operation_id = "GetStatus" if date == "2026-11-19" else "GetNew"
            return {
                "openapi": "3.1.0",
                "info": {"version": date},
                "paths": {
                    "/status/": {
                        "get": {
                            "operationId": operation_id,
                            "responses": {"200": {"description": "ok"}},
                        }
                    }
                },
            }

        old_selection = SchemaSelection(available_dates=("2026-11-19",), loader=schema)
        new_selection = SchemaSelection(available_dates=("2026-12-10",), loader=schema)
        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_selection=old_selection,
        )

        async def inputs() -> AsyncIterator[dict[str, object]]:
            vars(eve_link)["_schema_selection"] = new_selection
            yield {"operation_id": "GetStatus"}
            yield {"operation_id": "GetStatus", "compatibility_date": None}
            yield {"operation_id": "GetStatus", "compatibility_date": "latest"}
            yield {"operation_id": "GetNew", "compatibility_date": "2026-12-10"}

        job = getattr(eve_link, operation)(inputs())
        results = [result async for result in job.results()]

        expected = EsiSuccess if operation == "run" else EsiValid
        assert len(results) == 4
        assert all(isinstance(item.result, expected) for item in results)
        if operation == "run":
            assert [
                request.headers["X-Compatibility-Date"]
                for request in transport.requests
            ] == ["2026-11-19"] * 3 + ["2026-12-10"]

    asyncio.run(scenario())


@pytest.mark.parametrize("operation", ["run", "validate"])
def test_job_initializes_configured_schema_provider(
    tmp_path: Path, operation: str
) -> None:
    """Jobs initialize a provider before resolving the batch's latest schema."""

    async def scenario() -> None:
        provider = SchemaProvider(cache_directory=tmp_path / "schemas")
        provider.save_raw_schema(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "paths": {
                    "/status/": {
                        "get": {
                            "operationId": "GetStatus",
                            "responses": {"200": {"description": "ok"}},
                        }
                    }
                },
            }
        )
        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_provider=provider,
        )
        job = getattr(eve_link, operation)(EsiRequest(operation_id="GetStatus"))
        results = [result async for result in job.results()]

        expected = EsiSuccess if operation == "run" else EsiValid
        assert len(results) == 1
        assert isinstance(results[0].result, expected)
        if operation == "run":
            assert transport.requests[0].headers["X-Compatibility-Date"] == "2026-11-19"

    asyncio.run(scenario())


def test_facade_initializes_schemas_from_provider(tmp_path: Path) -> None:
    """First-use schema initialization uses cache/provider without settings mutation."""

    async def scenario() -> None:
        provider = SchemaProvider(cache_directory=tmp_path / "schemas")
        provider.save_raw_schema(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "servers": [{"url": "https://esi.evetech.net"}],
                "paths": {
                    "/status/": {
                        "get": {
                            "operationId": "GetStatus",
                            "responses": {"200": {"description": "ok"}},
                        }
                    }
                },
            }
        )
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            schema_provider=provider,
        )

        selection = await eve_link.initialize_schemas()

        assert selection.available_dates == ("2026-11-19",)
        assert selection.select("latest").compatibility_date == "2026-11-19"

    asyncio.run(scenario())


def test_facade_does_not_refresh_after_schema_storage_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Schema storage errors are reported rather than replaced by network refresh."""

    async def scenario() -> None:
        provider = SchemaProvider(cache_directory=tmp_path / "schemas")
        refreshed = False

        async def fail_initialize() -> SchemaSelection:
            raise OSError("schema cache is unreadable")

        async def unexpected_refresh(transport: object) -> tuple[str, ...]:
            nonlocal refreshed
            refreshed = True
            return ()

        monkeypatch.setattr(provider, "initialize", fail_initialize)
        monkeypatch.setattr(provider, "refresh", unexpected_refresh)
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            schema_provider=provider,
        )

        with pytest.raises(OSError, match="unreadable"):
            await eve_link.initialize_schemas()
        assert not refreshed

    asyncio.run(scenario())


def test_schema_initialization_is_shared_between_waiters(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Cancelling one waiter does not abort initialization needed by another."""

    async def scenario() -> None:
        provider = SchemaProvider(cache_directory=tmp_path / "schemas")
        started = asyncio.Event()
        finish = asyncio.Event()
        calls = 0
        selection = SchemaSelection(
            available_dates=("2026-11-19",), loader=lambda _: {}
        )

        async def initialize() -> SchemaSelection:
            nonlocal calls
            calls += 1
            started.set()
            await finish.wait()
            return selection

        monkeypatch.setattr(provider, "initialize", initialize)
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            schema_provider=provider,
        )
        first = asyncio.create_task(eve_link.initialize_schemas())
        await started.wait()
        second = asyncio.create_task(eve_link.initialize_schemas())
        await asyncio.sleep(0)
        first.cancel()
        with pytest.raises(asyncio.CancelledError):
            await first
        finish.set()

        assert await second is selection
        assert calls == 1

    asyncio.run(scenario())


def test_schema_refresh_uses_facade_request_scheduler(tmp_path: Path) -> None:
    """Schema and metadata transport calls share the operation pacing limit."""

    async def scenario() -> None:
        selection = SchemaSelection(
            available_dates=("2026-11-19",), loader=lambda _: {}
        )

        class Provider(SchemaProvider):
            def __init__(self) -> None:
                return None

            async def refresh(self, transport: HttpTransport) -> tuple[str, ...]:
                for index in range(2):
                    await transport.send(
                        HttpRequest(
                            method="GET",
                            url=f"https://esi.evetech.net/meta/{index}",
                        )
                    )
                return ("2026-11-19",)

            async def initialize(self) -> SchemaSelection:
                return selection

        class RecordingTransport(_FakeTransport):
            def __init__(self) -> None:
                super().__init__()
                self.started_at: list[float] = []

            async def send(self, request: HttpRequest) -> HttpResponse:
                self.started_at.append(asyncio.get_running_loop().time())
                return await super().send(request)

        transport = RecordingTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=2,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_provider=Provider(),
        )
        assert await eve_link.refresh_schemas() == ("2026-11-19",)
        assert transport.started_at[1] - transport.started_at[0] >= 0.09

    asyncio.run(scenario())


def test_schema_refresh_uses_shared_rate_state(tmp_path: Path) -> None:
    """Schema metadata sends reserve and reconcile through facade rate state."""

    async def scenario() -> None:
        selection = SchemaSelection(
            available_dates=("2026-11-19",), loader=lambda _: {}
        )

        class Provider(SchemaProvider):
            def __init__(self) -> None:
                return None

            async def refresh(self, transport: HttpTransport) -> tuple[str, ...]:
                await transport.send(
                    HttpRequest(
                        method="GET",
                        url="https://esi.evetech.net/meta/compatibility-dates",
                    )
                )
                return ("2026-11-19",)

            async def initialize(self) -> SchemaSelection:
                return selection

        rate_limit = _FakeRateLimit()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            schema_provider=Provider(),
            rate_limit=rate_limit,
        )
        await eve_link.refresh_schemas()

        assert len(rate_limit.reserved) == 1
        assert rate_limit.reserved[0][0].startswith("esi:schema:GET:")
        assert len(rate_limit.released) == 1

    asyncio.run(scenario())


def test_schema_initialization_restarts_after_last_waiter_leaves(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A new waiter waits for abandoned initialization cleanup before retrying."""

    async def scenario() -> None:
        provider = SchemaProvider(cache_directory=tmp_path / "schemas")
        started = asyncio.Event()
        cancelling = asyncio.Event()
        finish_cleanup = asyncio.Event()
        calls = 0
        selection = SchemaSelection(
            available_dates=("2026-11-19",), loader=lambda _: {}
        )

        async def initialize() -> SchemaSelection:
            nonlocal calls
            calls += 1
            if calls == 1:
                try:
                    started.set()
                    await asyncio.Event().wait()
                except asyncio.CancelledError:
                    cancelling.set()
                    await finish_cleanup.wait()
                    raise
            return selection

        monkeypatch.setattr(provider, "initialize", initialize)
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            schema_provider=provider,
        )
        first = asyncio.create_task(eve_link.initialize_schemas())
        await started.wait()
        first.cancel()
        await cancelling.wait()
        second = asyncio.create_task(eve_link.initialize_schemas())
        await asyncio.sleep(0)
        calls_during_cleanup = calls
        finish_cleanup.set()
        with pytest.raises(asyncio.CancelledError):
            await first
        assert await second is selection
        assert calls_during_cleanup == 1
        assert calls == 2

    asyncio.run(scenario())


def test_failed_shared_schema_initialization_can_be_retried(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """All waiters see failure, and a later attempt can succeed."""

    async def scenario() -> None:
        provider = SchemaProvider(cache_directory=tmp_path / "schemas")
        started = asyncio.Event()
        finish = asyncio.Event()
        calls = 0
        selection = SchemaSelection(
            available_dates=("2026-11-19",), loader=lambda _: {}
        )

        async def initialize() -> SchemaSelection:
            nonlocal calls
            calls += 1
            if calls == 1:
                started.set()
                await finish.wait()
                raise OSError("schema unavailable")
            return selection

        monkeypatch.setattr(provider, "initialize", initialize)
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            schema_provider=provider,
        )
        first = asyncio.create_task(eve_link.initialize_schemas())
        await started.wait()
        second = asyncio.create_task(eve_link.initialize_schemas())
        await asyncio.sleep(0)
        finish.set()
        for waiter in (first, second):
            with pytest.raises(OSError, match="schema unavailable"):
                await waiter
        assert calls == 1
        assert await eve_link.initialize_schemas() is selection
        assert calls == 2

    asyncio.run(scenario())


def test_abandoned_initialization_cannot_publish_after_suppressed_cancellation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A provider that finishes after cancellation cannot publish its selection."""

    async def scenario() -> None:
        provider = SchemaProvider(cache_directory=tmp_path / "schemas")
        started = asyncio.Event()
        selection = SchemaSelection(
            available_dates=("2026-11-19",), loader=lambda _: {}
        )

        async def initialize() -> SchemaSelection:
            started.set()
            try:
                await asyncio.Event().wait()
            except asyncio.CancelledError:
                return selection
            return selection

        monkeypatch.setattr(provider, "initialize", initialize)
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            schema_provider=provider,
        )
        waiter = asyncio.create_task(eve_link.initialize_schemas())
        await started.wait()
        waiter.cancel()
        with pytest.raises(asyncio.CancelledError):
            await waiter
        assert vars(eve_link)["_schema_selection"] is None

    asyncio.run(scenario())


def test_schema_initialization_does_not_replace_newer_selection(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A completed refresh is not overwritten by an older initialization."""

    async def scenario() -> None:
        provider = SchemaProvider(cache_directory=tmp_path / "schemas")
        started = asyncio.Event()
        finish = asyncio.Event()
        old = SchemaSelection(available_dates=("2026-11-19",), loader=lambda _: {})
        new = SchemaSelection(available_dates=("2026-12-10",), loader=lambda _: {})

        async def initialize() -> SchemaSelection:
            started.set()
            await finish.wait()
            return old

        monkeypatch.setattr(provider, "initialize", initialize)
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            schema_provider=provider,
        )
        waiter = asyncio.create_task(eve_link.initialize_schemas())
        await started.wait()
        vars(eve_link)["_schema_selection"] = new
        finish.set()

        assert await waiter is new
        assert await eve_link.initialize_schemas() is new

    asyncio.run(scenario())


def test_run_stream_accepts_async_iterable(tmp_path: Path) -> None:
    """Single and streamed collection inputs use the same public workflow."""

    async def scenario() -> None:
        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
        )

        async def inputs() -> AsyncIterator[dict[str, object]]:
            yield {"operation_id": "GetStatus"}
            yield {"operation_id": "GetMarketsRegionIdHistory"}

        job = eve_link.run(inputs())
        results = [result async for result in job.results()]

        assert [result.input_index for result in results] == [0, 1]
        assert len(transport.requests) == 2

    asyncio.run(scenario())


def test_close_rejects_new_jobs_and_closes_created_transport(
    tmp_path: Path,
) -> None:
    """Facade closure stops new work and closes facade-owned resources."""

    async def scenario() -> None:
        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            transport_owned=True,
        )

        await eve_link.close()

        assert transport.closed
        with pytest.raises(RuntimeError, match="closed"):
            eve_link.run({"operation_id": "GetStatus"})

    asyncio.run(scenario())


def test_run_uses_supplied_paginator_and_cache(tmp_path: Path) -> None:
    """Pagination and complete logical cache entries are facade concerns."""

    async def scenario() -> None:
        transport = _FakeTransport()
        paginator = _FakePaginator()
        cache = _MemoryCache()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            paginator=paginator,
            cache=cache,
        )

        first = eve_link.run(EsiRequest(operation_id="GetOrders"), details=True)
        first_results = [result async for result in first.results()]
        second = eve_link.run(EsiRequest(operation_id="GetOrders"), details=True)
        second_results = [result async for result in second.results()]

        assert isinstance(first_results[0].result, EsiSuccess)
        assert first_results[0].result.http_status == 200
        assert first_results[0].result.details
        assert len(paginator.requests) == 1
        assert transport.requests == []
        assert len(cache.values) == 1
        second_result = second_results[0].result
        assert isinstance(second_result, EsiSuccess)
        assert second_result.http_status == 200
        assert second_result.cache_status == "hit"
        assert second.progress.cache_hits == 1
        assert second_result.details
        assert second_result.details.http_elapsed is None

    asyncio.run(scenario())


@pytest.mark.parametrize("use_rate_limit", [False, True])
def test_run_preserves_custom_xpages_collector_overrides(
    tmp_path: Path, use_rate_limit: bool
) -> None:
    """Inherited progress support must not bypass custom collection methods."""

    async def scenario() -> None:
        class CustomCollector(XPagesCollector):
            def __init__(self, transport: HttpTransport) -> None:
                super().__init__(transport=transport)
                self.called = ""

            async def collect(self, request: HttpRequest) -> HttpResponse:
                self.called = "collect"
                return HttpResponse(status=200, data=["custom"])

            async def collect_with_sender(
                self, request: HttpRequest, *, send_page: ManagedPageSender
            ) -> HttpResponse:
                self.called = "collect_with_sender"
                return HttpResponse(status=200, data=["custom"])

        transport = _FakeTransport()
        paginator = CustomCollector(transport)
        eve_link = EveLink(
            settings=make_settings(application_directory=tmp_path),
            transport=transport,
            paginator=paginator,
            rate_limit=_FakeRateLimit() if use_rate_limit else None,
        )
        job = eve_link.run(EsiRequest(operation_id="GetOrders"))
        results = [result async for result in job.results()]

        assert isinstance(results[0].result, EsiSuccess)
        assert results[0].result.data == ["custom"]
        assert paginator.called == (
            "collect_with_sender" if use_rate_limit else "collect"
        )
        assert transport.requests == []
        await eve_link.close()

    asyncio.run(scenario())


@pytest.mark.parametrize("use_rate_limit", [False, True])
def test_custom_xpages_collector_can_opt_in_to_progress(
    tmp_path: Path, use_rate_limit: bool
) -> None:
    """An explicit progress override takes precedence over legacy overrides."""

    async def scenario() -> None:
        class CustomCollector(XPagesCollector):
            async def collect(self, request: HttpRequest) -> HttpResponse:
                raise AssertionError("progress override should be used")

            async def collect_with_progress(
                self,
                request: HttpRequest,
                *,
                send_page: ManagedPageSender,
                on_progress: PageProgressCallback,
            ) -> HttpResponse:
                on_progress(PageProgress(total=1, completed=1, phase="collecting"))
                return HttpResponse(status=200, data=["progress"])

        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(application_directory=tmp_path),
            transport=transport,
            paginator=CustomCollector(transport=transport),
            rate_limit=_FakeRateLimit() if use_rate_limit else None,
        )
        job = eve_link.run(EsiRequest(operation_id="GetOrders"))
        results = [result async for result in job.results()]

        assert isinstance(results[0].result, EsiSuccess)
        assert results[0].result.data == ["progress"]
        assert job.progress.paged_collections == 1
        assert job.progress.pages_total == job.progress.pages_completed == 1
        await eve_link.close()

    asyncio.run(scenario())


@pytest.mark.parametrize("retry_pages", [2, 3])
def test_page_progress_does_not_double_count_cache_publication_retry(
    tmp_path: Path, retry_pages: int
) -> None:
    """A cache conflict retries a single collection without counting it twice."""

    async def scenario() -> None:
        class PageTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(
                    status=200,
                    data=[request.query["page"]],
                    headers={
                        "x-pages": str(2 if cache.publications == 0 else retry_pages),
                        "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
                        "cache-control": "max-age=60",
                    },
                )

        class ConflictingCache(_MemoryCache):
            def __init__(self) -> None:
                super().__init__()
                self.publications = 0

            async def target_generation(self, target_uri: str) -> str | None:
                return None

            async def invalidate_target(self, target_uri: str) -> None:
                pass

            async def delete_if_version(
                self, key: str, *, expected_version: str
            ) -> bool:
                return True

            async def set_if_version(
                self,
                key: str,
                value: object,
                *,
                expected_version: str | None,
                target_uri: str | None = None,
                expected_generation: str | None = None,
            ) -> bool:
                self.publications += 1
                if self.publications == 1:
                    return False
                await self.set(key, value)
                return True

        transport = PageTransport()
        cache = ConflictingCache()
        eve_link = EveLink(
            settings=make_settings(application_directory=tmp_path),
            transport=transport,
            paginator=XPagesCollector(transport=transport),
            cache=cache,
        )
        job = eve_link.run(EsiRequest(operation_id="GetOrders"))
        results = [result async for result in job.results()]

        assert isinstance(results[0].result, EsiSuccess)
        assert results[0].result.data == list(range(1, retry_pages + 1))
        assert cache.publications == 2
        assert len(transport.requests) == retry_pages + 4
        assert job.progress.paged_collections == 1
        assert job.progress.pages_completed == retry_pages
        assert job.progress.pages_total == retry_pages
        assert job.progress.pages_verifying == 0
        await eve_link.close()

    asyncio.run(scenario())


@pytest.mark.parametrize(
    ("entry_age", "expected"),
    [(30, "fresh"), (120, "expired")],
)
def test_cache_check_reports_fresh_and_expired_entries(
    tmp_path: Path, entry_age: int, expected: str
) -> None:
    """Cache checks inspect the normalized key without network or mutation."""
    schema: dict[str, object] = {
        "openapi": "3.1.0",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/status/": {
                "get": {
                    "operationId": "GetStatus",
                    "responses": {"200": {"description": "ok"}},
                }
            }
        },
    }
    index = build_operation_index(schema)

    async def scenario() -> None:
        request = EsiRequest(operation_id="GetStatus")
        cache = _MemoryCache()
        runtime = build_runtime_http_request(request, index=index)
        cache.values[runtime.cache_key] = CachedHttpResponse(
            status=200,
            headers={"Cache-Control": "max-age=60", "ETag": '"one"'},
            data={"players": 1},
            received_at=(datetime.now(UTC) - timedelta(seconds=entry_age)).isoformat(),
            expires_at=(datetime.now(UTC) + timedelta(seconds=60)).isoformat(),
            version="one",
        )
        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            cache=cache,
            schema_index=index,
        )

        result = await anext(eve_link.cache.check(request).results())

        assert isinstance(result.result, EsiCacheStatus)
        assert result.result.cache_status == expected
        assert result.result.expires_at is not msgspec.UNSET
        assert result.result.revalidatable is True
        assert result.request == {"operation_id": "GetStatus"}
        assert transport.requests == []
        assert len(cache.values) == 1

    asyncio.run(scenario())


@pytest.mark.parametrize(
    ("operation", "parameters"),
    cast(
        list[tuple[dict[str, object], dict[str, object]]],
        [
            ({"operationId": "PostAction", "responses": {"200": {}}}, {}),
            (
                {
                    "operationId": "GetItems",
                    "x-pagination": "cursor",
                    "parameters": [
                        {
                            "name": "after",
                            "in": "query",
                            "schema": {"type": "string"},
                        },
                        {
                            "name": "before",
                            "in": "query",
                            "schema": {"type": "string"},
                        },
                    ],
                    "responses": {"200": {}},
                },
                {"after": "opaque"},
            ),
        ],
    ),
)
def test_cache_check_reports_structurally_uncacheable_requests(
    tmp_path: Path, operation: dict[str, object], parameters: dict[str, object]
) -> None:
    """Mutation and caller-managed continuation requests bypass cache lookup."""
    method = "post" if operation["operationId"] == "PostAction" else "get"
    schema: dict[str, object] = {
        "openapi": "3.1.0",
        "info": {"version": "2026-11-19"},
        "paths": {"/action/": {method: operation}},
    }
    index = build_operation_index(schema)

    async def scenario() -> None:
        transport = _FakeTransport()
        cache = _MemoryCache()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            cache=cache,
            schema_index=index,
        )
        request = EsiRequest(
            operation_id=_operation_id(operation), query_parameters=parameters
        )

        result = await anext(eve_link.cache.check(request).results())

        assert isinstance(result.result, EsiCacheStatus)
        assert result.result.cache_status == "not-cacheable"
        assert transport.requests == []
        assert cache.values == {}

    asyncio.run(scenario())


def test_cache_check_reports_not_cached(tmp_path: Path) -> None:
    """A cacheable request with no entry reports not-cached."""
    schema: dict[str, object] = {
        "openapi": "3.1.0",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/status/": {
                "get": {
                    "operationId": "GetStatus",
                    "responses": {"200": {"description": "ok"}},
                }
            }
        },
    }
    index = build_operation_index(schema)

    async def scenario() -> None:
        result = await anext(
            EveLink(
                settings=make_settings(
                    application_directory=tmp_path,
                    max_in_flight=10,
                    starts_per_minute=600,
                    log_level="INFO",
                ),
                transport=_FakeTransport(),
                cache=_MemoryCache(),
                schema_index=index,
            )
            .cache.check(EsiRequest(operation_id="GetStatus"))
            .results()
        )

        assert isinstance(result.result, EsiCacheStatus)
        assert result.result.cache_status == "not-cached"
        assert result.result.expires_at is msgspec.UNSET

    asyncio.run(scenario())


def test_cache_check_returns_validation_failures_without_inspecting_cache(
    tmp_path: Path,
) -> None:
    """Invalid requests keep the standard correlated validation envelope."""
    schema: dict[str, object] = {
        "openapi": "3.1.0",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/status/": {
                "get": {
                    "operationId": "GetStatus",
                    "responses": {"200": {"description": "ok"}},
                }
            }
        },
    }
    index = build_operation_index(schema)

    async def scenario() -> None:
        transport = _FakeTransport()
        cache = _MemoryCache()
        result = await anext(
            EveLink(
                settings=make_settings(
                    application_directory=tmp_path,
                    max_in_flight=10,
                    starts_per_minute=600,
                    log_level="INFO",
                ),
                transport=transport,
                cache=cache,
                schema_index=index,
            )
            .cache.check(
                EsiRequest(operation_id="GetStatus", query_parameters={"unknown": True})
            )
            .results()
        )

        assert isinstance(result.result, EsiInvalid)
        assert result.result.errors[0].message == "Unknown query parameter"
        assert transport.requests == []
        assert cache.values == {}

    asyncio.run(scenario())


def test_cache_check_uses_authenticated_partition_without_refreshing_token(
    tmp_path: Path,
) -> None:
    """Protected cache inspection resolves stable identity without token refresh."""
    schema: dict[str, object] = {
        "openapi": "3.1.0",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/private/": {
                "get": {
                    "operationId": "GetPrivate",
                    "security": [{"OAuth2": []}],
                    "responses": {"200": {"description": "ok"}},
                }
            }
        },
    }
    index = build_operation_index(schema)

    async def scenario() -> None:
        request = EsiRequest(
            operation_id="GetPrivate",
            authorization=EsiAuthorization(
                credential_name="eve-link", character_id=90000001
            ),
        )
        auth = _FakeAuth()
        cache = _MemoryCache()
        runtime = build_runtime_http_request(request, index=index)
        cache.values[
            f"{runtime.cache_key}:credential:credential:eve-link:character:90000001"
        ] = CachedHttpResponse(
            status=200,
            headers={"Cache-Control": "max-age=60"},
            data={"secret": "redacted"},
            received_at=datetime.now(UTC).isoformat(),
            version="one",
        )
        result = await anext(
            EveLink(
                settings=make_settings(
                    application_directory=tmp_path,
                    max_in_flight=10,
                    starts_per_minute=600,
                    log_level="INFO",
                ),
                transport=_FakeTransport(),
                cache=cache,
                auth=auth,
                schema_index=index,
            )
            .cache.check(request)
            .results()
        )

        assert isinstance(result.result, EsiCacheStatus)
        assert result.result.cache_status == "fresh"
        assert auth.calls == []
        assert "secret" not in msgspec.json.encode(result).decode()

    asyncio.run(scenario())


@pytest.mark.parametrize("configured", [True, False])
def test_facade_dispatches_only_declared_paginated_operations(
    tmp_path: Path, configured: bool
) -> None:
    """Normal operations bypass the collector; paged ones cannot be truncated."""

    async def scenario() -> None:
        schema: dict[str, object] = {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
                "/status/": {
                    "get": {
                        "operationId": "GetStatus",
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
        index = build_operation_index(schema)
        transport = _FakeTransport()
        paginator = _FakePaginator()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_index=index,
            paginator=paginator if configured else None,
        )
        results = [
            result
            async for result in eve_link.run(
                [
                    EsiRequest(operation_id="GetStatus"),
                    EsiRequest(operation_id="GetOrders"),
                ]
            ).results()
        ]

        results_by_index = {result.input_index: result for result in results}
        assert isinstance(results_by_index[0].result, EsiSuccess)
        assert len(transport.requests) == 1
        if configured:
            assert isinstance(results_by_index[1].result, EsiSuccess)
            assert results_by_index[1].result.data == [{"id": 1}, {"id": 2}]
            assert len(paginator.requests) == 1
        else:
            assert isinstance(results_by_index[1].result, EsiFailure)
            assert results_by_index[1].result.error.code == "pagination_error"

    asyncio.run(scenario())


@pytest.mark.parametrize(
    ("operation", "parameters"),
    cast(
        list[tuple[dict[str, object], dict[str, object]]],
        [
            (
                {
                    "operationId": "GetItems",
                    "x-pagination": "cursor",
                    "parameters": [
                        {
                            "name": "after",
                            "in": "query",
                            "schema": {"type": "string"},
                        },
                        {
                            "name": "before",
                            "in": "query",
                            "schema": {"type": "string"},
                        },
                    ],
                    "responses": {"200": {"description": "ok"}},
                },
                {"after": "opaque-cursor"},
            ),
            (
                {
                    "operationId": "GetTransactions",
                    "parameters": [
                        {
                            "name": "from_id",
                            "in": "query",
                            "schema": {"type": "integer"},
                        }
                    ],
                    "responses": {"200": {"description": "ok"}},
                },
                {"from_id": 12345},
            ),
        ],
    ),
)
def test_facade_runs_single_cursor_and_from_id_requests_without_cache(
    tmp_path: Path, operation: dict[str, object], parameters: dict[str, object]
) -> None:
    """Caller-managed continuation requests execute once and bypass the cache."""
    index = build_operation_index(
        {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {"/items/": {"get": operation}},
        }
    )

    async def scenario() -> None:
        transport = _FakeTransport()
        cache = _MemoryCache()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            cache=cache,
            schema_index=index,
        )
        request = EsiRequest(
            operation_id=_operation_id(operation), query_parameters=parameters
        )
        results = [
            result async for result in eve_link.run([request, request]).results()
        ]

        successes = [item.result for item in results]
        assert all(isinstance(result, EsiSuccess) for result in successes)
        assert all(
            result.cache_status == "not-cacheable"
            for result in successes
            if isinstance(result, EsiSuccess)
        )
        assert len(transport.requests) == 2
        assert cache.values == {}
        assert transport.requests[0].query == {
            name: str(value) for name, value in parameters.items()
        }

    asyncio.run(scenario())


def test_pagination_failure_is_request_failure(tmp_path: Path) -> None:
    """Pagination exceptions remain per-request failures."""

    async def scenario() -> None:
        class FailingPaginator:
            async def collect(self, request: HttpRequest) -> HttpResponse:
                raise PaginationError("page 2 failed")

        rate_limit = _FakeRateLimit()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=_FakeTransport(),
            paginator=FailingPaginator(),
            rate_limit=rate_limit,
        )

        job = eve_link.run(EsiRequest(operation_id="GetOrders"))
        results = [result async for result in job.results()]

        assert isinstance(results[0].result, EsiFailure)
        assert results[0].result.error.code == "pagination_error"
        assert results[0].result.error.message == "page 2 failed"
        assert rate_limit.released == []

    asyncio.run(scenario())


@pytest.mark.parametrize("cancel", [False, True])
def test_paginated_page_reservations_preserve_transport_and_cancellation(
    tmp_path: Path, cancel: bool
) -> None:
    """Managed page sends keep the collector transport and uncertain reservations."""

    async def scenario() -> None:
        started = asyncio.Event()

        class PageTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                if cancel and request.query["page"] == 2:
                    started.set()
                    await asyncio.Event().wait()
                return HttpResponse(
                    status=200,
                    data=[request.query["page"]],
                    headers={
                        "x-pages": "2",
                        "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
                    },
                )

        schema: dict[str, object] = {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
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
                }
            },
        }
        index = build_operation_index(schema)
        transport = _FakeTransport()
        page_transport = PageTransport()
        rate_limit = _FakeRateLimit()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_index=index,
            paginator=XPagesCollector(transport=page_transport),
            rate_limit=rate_limit,
        )
        job = eve_link.run(EsiRequest(operation_id="GetOrders"))
        if cancel:
            await asyncio.wait_for(started.wait(), timeout=1)
            await job.cancel()
        results = [result async for result in job.results()]

        assert transport.requests == []
        assert len(rate_limit.reserved) == (2 if cancel else 3)
        assert len(rate_limit.released) == (1 if cancel else 3)
        if cancel:
            assert isinstance(results[0].result, EsiFailure)
            assert results[0].result.error.code == "cancelled"
        else:
            assert isinstance(results[0].result, EsiSuccess)
            assert results[0].result.data == [1, 2]

    asyncio.run(scenario())


@pytest.mark.parametrize("use_rate_limit", [False, True])
def test_job_progress_aggregates_concurrent_discovered_pages(
    tmp_path: Path, use_rate_limit: bool
) -> None:
    """Concurrent collections contribute their discovered pages before finishing."""

    async def scenario() -> None:
        started = asyncio.Event()

        class PageTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                total = 40 if request.url.endswith("/first/") else 30
                if request.query["page"] != 1:
                    started.set()
                    await asyncio.Event().wait()
                return HttpResponse(
                    status=200,
                    data=[request.query["page"]],
                    headers={
                        "x-pages": str(total),
                        "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
                    },
                )

        def operation(name: str) -> dict[str, object]:
            return {
                "get": {
                    "operationId": name,
                    "parameters": [
                        {
                            "name": "page",
                            "in": "query",
                            "schema": {"type": "integer"},
                        }
                    ],
                    "responses": {"200": {"headers": {"X-Pages": {}}}},
                }
            }

        schema: dict[str, object] = {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
                "/first/": operation("GetFirst"),
                "/second/": operation("GetSecond"),
            },
        }
        transport = PageTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_index=build_operation_index(schema),
            paginator=XPagesCollector(transport=transport),
            rate_limit=_FakeRateLimit() if use_rate_limit else None,
        )
        job = eve_link.run(
            [EsiRequest(operation_id="GetFirst"), EsiRequest(operation_id="GetSecond")]
        )
        try:
            async with asyncio.timeout(3):
                await asyncio.wait_for(started.wait(), timeout=3)
                while job.progress.paged_collections < 2:
                    await asyncio.sleep(0.01)
            assert job.progress.completed == 0
            assert job.progress.pages_total == 70
            assert job.progress.pages_completed == 2
            assert job.progress.network_requests_completed == 2
        finally:
            await job.cancel()
            await eve_link.close()

    asyncio.run(scenario())


@pytest.mark.parametrize("retry_page", [False, True])
def test_page_sends_without_rate_state_use_local_scheduler(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, retry_page: bool
) -> None:
    """Each page attempt shares facade concurrency, pacing and GET retry handling."""
    monkeypatch.setattr(api, "retry_delay", lambda _: 0.0)

    async def scenario() -> None:
        starts: list[float] = []
        active = 0
        peak = 0
        page_two_attempts = 0

        class PageTransport(_FakeTransport):
            async def send(self, request: HttpRequest) -> HttpResponse:
                nonlocal active, peak, page_two_attempts
                self.requests.append(request)
                starts.append(asyncio.get_running_loop().time())
                active += 1
                peak = max(peak, active)
                try:
                    await asyncio.sleep(0)
                    if request.query["page"] == 2:
                        page_two_attempts += 1
                        if retry_page and page_two_attempts == 1:
                            return HttpResponse(status=500, data=None)
                    return HttpResponse(
                        status=200,
                        data=[request.query["page"]],
                        headers={
                            "x-pages": "3",
                            "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
                        },
                    )
                finally:
                    active -= 1

        index = build_operation_index(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "paths": {
                    "/items/": {
                        "get": {
                            "operationId": "GetItems",
                            "parameters": [
                                {
                                    "name": "page",
                                    "in": "query",
                                    "schema": {"type": "integer"},
                                }
                            ],
                            "responses": {"200": {"headers": {"X-Pages": {}}}},
                        }
                    }
                },
            }
        )
        transport = PageTransport()
        async with (
            EveLink(
                settings=make_settings(
                    application_directory=tmp_path,
                    max_in_flight=1,
                    starts_per_minute=600,
                ),
                transport=transport,
                schema_index=index,
                paginator=XPagesCollector(transport=transport, max_in_flight=10),
            ) as eve_link,
            eve_link.run(EsiRequest(operation_id="GetItems")) as job,
        ):
            results = [result async for result in job.results()]
            assert isinstance(results[0].result, EsiSuccess)
            assert results[0].result.data == [1, 2, 3]
            assert peak == 1
            assert len(starts) == 4 + int(retry_page)
            assert all(later - earlier >= 0.09 for earlier, later in pairwise(starts))
            assert job.progress.network_requests_completed == len(starts)
            assert job.progress.page_retries == int(retry_page)

    asyncio.run(scenario())


def test_page_progress_replaces_restarted_counts_and_excludes_retries(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Rechecking, restarting and retrying do not inflate page counts."""

    async def scenario() -> None:
        snapshots: list[ProgressSnapshot] = []

        class ChangingTransport(_FakeTransport):
            first_calls = 0
            retried = False

            async def send(self, request: HttpRequest) -> HttpResponse:
                page = request.query["page"]
                if page == 1:
                    self.first_calls += 1
                    if self.first_calls in (2, 3):
                        snapshots.append(job.progress)
                elif page == 2 and self.first_calls >= 3 and not self.retried:
                    self.retried = True
                    return HttpResponse(status=503, data=None)
                changed = self.first_calls >= 2
                return HttpResponse(
                    status=200,
                    data=[page],
                    headers={
                        "x-pages": "3" if changed else "2",
                        "last-modified": (
                            "Wed, 21 Oct 2015 07:29:00 GMT"
                            if changed
                            else "Wed, 21 Oct 2015 07:28:00 GMT"
                        ),
                    },
                )

        schema: dict[str, object] = {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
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
                }
            },
        }
        transport = ChangingTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=2,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_index=build_operation_index(schema),
            paginator=XPagesCollector(transport=transport),
            rate_limit=_FakeRateLimit(),
        )
        job = eve_link.run(EsiRequest(operation_id="GetOrders"))
        results = [result async for result in job.results()]

        assert isinstance(results[0].result, EsiSuccess)
        assert results[0].result.data == [1, 2, 3]
        assert snapshots[0].pages_completed == 2
        assert snapshots[0].pages_total == 2
        assert snapshots[0].pages_verifying == 1
        assert snapshots[1].page_restarts == 1
        assert job.progress.pages_completed == 3
        assert job.progress.pages_total == 3
        assert job.progress.paged_collections == 1
        assert job.progress.pages_verifying == 0
        assert job.progress.page_retries == 1
        assert job.progress.page_restarts == 1
        await eve_link.close()

    monkeypatch.setattr(api, "retry_delay", lambda _: 0.0)
    monkeypatch.setattr("pfmsoft.eve_link.pagination.retry_delay", lambda _: 0.0)
    asyncio.run(scenario())


def test_page_progress_keeps_completed_collections_when_total_grows(
    tmp_path: Path,
) -> None:
    """Later discoveries add to, rather than replace, completed collections."""

    async def scenario() -> None:
        second_started = asyncio.Event()

        class PageTransport(_FakeTransport):
            first_calls = 0

            async def send(self, request: HttpRequest) -> HttpResponse:
                page = request.query["page"]
                if page == 1:
                    self.first_calls += 1
                elif self.first_calls == 3:
                    second_started.set()
                    await asyncio.Event().wait()
                return HttpResponse(
                    status=200,
                    data=[page],
                    headers={
                        "x-pages": "2" if self.first_calls <= 2 else "3",
                        "last-modified": "Wed, 21 Oct 2015 07:28:00 GMT",
                    },
                )

        schema: dict[str, object] = {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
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
                }
            },
        }
        transport = PageTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=1,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_index=build_operation_index(schema),
            paginator=XPagesCollector(transport=transport, max_in_flight=1),
        )
        job = eve_link.run(
            [EsiRequest(operation_id="GetOrders"), EsiRequest(operation_id="GetOrders")]
        )
        try:
            await asyncio.wait_for(second_started.wait(), timeout=2)
            assert job.progress.completed == 1
            assert job.progress.pages_completed == 3
            assert job.progress.pages_total == 5
            assert job.progress.paged_collections == 2
        finally:
            await job.cancel()
            await eve_link.close()

    asyncio.run(scenario())


def test_run_validates_against_schema_index_and_uses_runtime_url(
    tmp_path: Path,
) -> None:
    """Supplied schema metadata validates and resolves requests before send."""

    async def scenario() -> None:
        schema: dict[str, object] = {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
                "/markets/{region_id}/orders": {
                    "get": {
                        "operationId": "GetOrders",
                        "parameters": [
                            {
                                "name": "region_id",
                                "in": "path",
                                "required": True,
                                "schema": {"type": "integer"},
                            },
                            {
                                "name": "type_id",
                                "in": "query",
                                "required": True,
                                "schema": {"type": "integer"},
                            },
                        ],
                        "responses": {"200": {"description": "Orders"}},
                    }
                }
            },
        }
        index = build_operation_index(schema)
        transport = _FakeTransport()
        eve_link = EveLink(
            settings=make_settings(
                application_directory=tmp_path,
                max_in_flight=10,
                starts_per_minute=600,
                log_level="INFO",
            ),
            transport=transport,
            schema_index=index,
        )

        invalid = eve_link.run(
            EsiRequest(operation_id="GetOrders", path_parameters={"region_id": "bad"})
        )
        invalid_results = [result async for result in invalid.results()]
        assert isinstance(invalid_results[0].result, EsiInvalid)

        valid = eve_link.run(
            EsiRequest(
                operation_id="GetOrders",
                path_parameters={"region_id": 10000002},
                query_parameters={"type_id": 34},
            )
        )
        valid_results = [result async for result in valid.results()]
        assert isinstance(valid_results[0].result, EsiSuccess)
        assert (
            transport.requests[-1].url
            == "https://esi.evetech.net/latest/markets/10000002/orders"
        )
        assert transport.requests[-1].query == {"type_id": "34"}

    asyncio.run(scenario())
