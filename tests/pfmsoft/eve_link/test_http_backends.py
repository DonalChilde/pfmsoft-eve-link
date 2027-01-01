"""Tests for rewrite HTTP and cache backend adapters."""

import asyncio
import email.utils
import hashlib
import multiprocessing
import threading
from datetime import UTC, datetime, timedelta
from multiprocessing.queues import Queue
from multiprocessing.synchronize import Event
from pathlib import Path
from typing import ClassVar

import msgspec
import pytest
from diskcache_oxide import Cache, Timeout
from httpx2 import Response
from whenever import Instant

from pfmsoft.eve_link._timestamps import as_instant, receipt_instant
from pfmsoft.eve_link.http import (
    CacheBackendError,
    CachedHttpResponse,
    DiskCacheBackend,
    HttpBackendError,
    HttpTransportAdapter,
    RevalidatingHttpCache,
    evaluate_http_cache_policy,
    unsupported_vary,
)
from pfmsoft.eve_link.protocols import HttpRequest, HttpResponse


def test_timestamp_conversion_preserves_precision_and_rejects_naive_values() -> None:
    """Timestamp boundaries normalize offsets and require a timezone."""
    expected = Instant.parse_iso("2026-01-01T00:00:00.123456789Z")
    assert as_instant(expected) == expected
    assert as_instant("2026-01-01T02:00:00.123456789+02:00") == expected
    assert as_instant(datetime(2026, 1, 1, tzinfo=UTC)) == Instant.parse_iso(
        "2026-01-01T00:00:00Z"
    )
    with pytest.raises(ValueError, match="timezone"):
        as_instant(datetime(2026, 1, 1))
    with pytest.raises(TypeError, match="receipt timestamp"):
        receipt_instant(42)
    before = Instant.now()
    received = receipt_instant(None)
    assert before <= received <= Instant.now()


def test_disk_cache_round_trips_serialized_cached_value(tmp_path: Path) -> None:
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


def test_cache_set_offloads_serialization_and_waits_on_cancel(tmp_path: Path) -> None:
    """A cancelled set waits for its serialization and write worker to finish."""

    async def scenario() -> None:
        started = threading.Event()
        release = threading.Event()

        def serialize(value: object) -> bytes:
            started.set()
            if not release.wait(timeout=2):
                raise TimeoutError("test serializer was not released")
            return b"serialized"

        cache = DiskCacheBackend(directory=tmp_path / "cache", serializer=serialize)
        task = asyncio.create_task(cache.set("key", "value"))
        await asyncio.sleep(0)
        assert await asyncio.to_thread(started.wait, 1)
        task.cancel()
        await asyncio.sleep(0)
        returned_early = task.done()
        release.set()
        with pytest.raises(asyncio.CancelledError):
            await task
        assert not returned_early
        await cache.close()

    asyncio.run(scenario())


def test_unusable_304_retries_once_without_conditions() -> None:
    """A 304 with no cache entry triggers one unconditional retry."""

    async def scenario() -> None:
        cache = _MemoryCache()
        transport = _RevalidationTransport(
            [
                HttpResponse(status=304, data=None, headers={}),
                HttpResponse(status=200, data={"fresh": True}, headers={}),
            ]
        )
        revalidating = RevalidatingHttpCache(
            transport=transport,
            cache=cache,
        )

        response = await revalidating.send(
            HttpRequest(
                method="GET",
                url="https://esi.evetech.net/status",
                headers={
                    "If-None-Match": '"old"',
                    "X-Compatibility-Date": "2026-11-19",
                },
            )
        )

        assert response.status == 200
        assert response.data == {"fresh": True}
        assert len(transport.requests) == 2
        assert transport.requests[1].headers == {"X-Compatibility-Date": "2026-11-19"}

    asyncio.run(scenario())


def test_retry_after_seconds_and_http_date_parse_to_utc() -> None:
    """Retry-After supports seconds and HTTP-date forms."""
    from pfmsoft.eve_link.http import parse_retry_after

    seconds = parse_retry_after("30")
    http_date = parse_retry_after("Wed, 21 Oct 2015 07:28:00 GMT")

    assert seconds is not None
    assert seconds > Instant.now()
    assert http_date is not None
    assert http_date == Instant.parse_iso("2015-10-21T07:28:00Z")


def test_undecodable_429_error_reports_retry_after(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A 429 with a non-JSON body still reports the status and wait time."""

    async def scenario() -> None:
        adapter = HttpTransportAdapter(user_agent="test")

        async def respond(*args: object, **kwargs: object) -> Response:
            return Response(429, content=b"slow down", headers={"Retry-After": "30"})

        monkeypatch.setattr(adapter._client, "request", respond)
        try:
            with pytest.raises(
                HttpBackendError, match=r"HTTP 429; retry after 30 seconds"
            ):
                await adapter.send(HttpRequest(method="GET", url="https://esi.test/"))
        finally:
            await adapter.close()

    asyncio.run(scenario())


def test_error_limit_reset_rejects_negative_values() -> None:
    """Invalid error-limit reset values do not create cooldown deadlines."""
    from pfmsoft.eve_link.http import parse_error_limit_reset

    assert parse_error_limit_reset("30") is not None
    assert parse_error_limit_reset("-1") is None
    assert parse_error_limit_reset("invalid") is None


@pytest.mark.parametrize("label", ["ConStopSpamming", "MailStopSpamming"])
def test_documented_monolith_throttle_is_parsed(label: str) -> None:
    """Known 520 labels convert 100-nanosecond ticks without evaluation."""
    from pfmsoft.eve_link.http import parse_monolith_throttle

    before = Instant.now()
    parsed = parse_monolith_throttle(
        {
            "error": (
                f"{{'error_label': '{label}', "
                "'error_dict': {'remainingTime': 50000000L}}"
            )
        }
    )
    assert parsed is not None
    parsed_label, deadline = parsed
    assert parsed_label == label
    assert (
        deadline.timestamp(unit="nanosecond") - before.timestamp(unit="nanosecond")
    ) / 1_000_000_000 >= 4.9


@pytest.mark.parametrize(
    "data",
    [
        None,
        {"error": "not python"},
        {"error": "{'error_label': 'Unknown', 'error_dict': {'remainingTime': 1L}}"},
        {
            "error": "{'error_label': 'MailStopSpamming', 'error_dict': {'remainingTime': -1L}}"
        },
    ],
)
def test_unrecognized_monolith_payload_is_not_a_cooldown(data: object) -> None:
    """Unknown 520 bodies remain ordinary server errors."""
    from pfmsoft.eve_link.http import parse_monolith_throttle

    assert parse_monolith_throttle(data) is None


def test_oversized_rate_limit_delays_remain_conservative() -> None:
    """Unrepresentable delays must not crash or permit an early retry."""
    from pfmsoft.eve_link.http import parse_error_limit_reset, parse_retry_after

    maximum = Instant.parse_iso("9999-12-31T23:59:59.999999Z")
    for parser in (parse_retry_after, parse_error_limit_reset):
        assert parser("9" * 5000) == maximum
        assert parser("99999999999999999999") == maximum


def test_zero_padded_delay_remains_zero() -> None:
    """A long zero delay is valid and must not saturate to an infinite wait."""
    from pfmsoft.eve_link.http import parse_error_limit_reset, parse_retry_after

    before = Instant.now()
    for parser in (parse_retry_after, parse_error_limit_reset):
        deadline = parser("0" * 5000)
        assert deadline is not None
        assert before <= deadline <= Instant.now()


@pytest.mark.parametrize("value", ["-0", "+5", "1_0", "\u0661", "1.5"])
def test_rate_limit_delays_reject_non_http_integers(value: str) -> None:
    """Malformed delay fields cannot create an early cooldown deadline."""
    from pfmsoft.eve_link.http import parse_error_limit_reset, parse_retry_after

    assert parse_error_limit_reset(value) is None
    assert parse_retry_after(value) is None


@pytest.mark.parametrize(
    ("vary", "control"),
    [
        ("*", "max-age=60"),
        ("*", "no-cache"),
        ("X-Unknown", "no-cache"),
        ("Accept, X-Unknown", "max-age=60"),
    ],
)
def test_unsupported_vary_is_never_cacheable(vary: str, control: str) -> None:
    """Unsupported Vary values override freshness and validator directives."""
    now = datetime.now(UTC)
    cacheable, _, _ = evaluate_http_cache_policy(
        {"vary": vary, "cache-control": control, "etag": '"version"'},
        received_at=now,
        now=now,
    )
    assert not cacheable


@pytest.mark.parametrize(
    "vary",
    [
        "Accept, Accept-Encoding",
        "X-Tenant, X-Compatibility-Date, Accept-Language",
    ],
)
def test_supported_vary_header_list_remains_cacheable(vary: str) -> None:
    """Multiple supported Vary names do not unnecessarily disable caching."""
    now = datetime.now(UTC)
    cacheable, _, revalidate = evaluate_http_cache_policy(
        {"vary": vary, "cache-control": "max-age=60"},
        received_at=now,
        now=now,
    )
    assert cacheable
    assert not revalidate


def test_malformed_vary_warning_does_not_echo_header_values() -> None:
    """Malformed field names are identified without copying arbitrary contents."""
    assert unsupported_vary({"Vary": "Bad: Bearer secret"}) == ("<invalid>",)


@pytest.mark.parametrize(
    "control",
    [
        "max-age=60oops",
        "max-age=60.5",
        "max-age=60, max-age=120",
        'extension="value, max-age=60, more"',
    ],
)
def test_invalid_max_age_never_creates_freshness(control: str) -> None:
    """Malformed or ambiguous max-age directives cannot create a fresh cache hit."""
    now = datetime.now(UTC)
    cacheable, expiry, revalidate = evaluate_http_cache_policy(
        {"cache-control": control}, received_at=now, now=now
    )
    assert not cacheable
    assert expiry is None
    assert revalidate


def test_quoted_max_age_is_accepted() -> None:
    """A quoted HTTP delta-seconds value remains a valid freshness lifetime."""
    now = datetime.now(UTC)
    cacheable, expiry, revalidate = evaluate_http_cache_policy(
        {"cache-control": 'max-age="60"'}, received_at=now, now=now
    )
    assert cacheable
    assert expiry is not None
    assert expiry == Instant.parse_iso(now.isoformat()).add(seconds=60)
    assert not revalidate


@pytest.mark.parametrize(
    ("header", "expected"),
    [
        ("Sun, 06 Nov 1994 08:49:37 GMT", "1994-11-06T08:49:37Z"),
        ("Sunday, 06-Nov-94 08:49:37 GMT", "1994-11-06T08:49:37Z"),
        ("Sun Nov  6 08:49:37 1994", None),
        ("not-a-date", None),
    ],
)
def test_http_date_freshness_preserves_existing_formats(
    header: str, expected: str | None
) -> None:
    """HTTP-date parsing retains supported obsolete forms and rejects naive dates."""
    cacheable, expiry, _ = evaluate_http_cache_policy(
        {"Expires": header},
        received_at=Instant.parse_iso("1994-11-06T08:00:00Z"),
        now=Instant.parse_iso("1994-11-06T08:00:00Z"),
    )
    assert cacheable is (expected is not None)
    assert (expiry.format_iso() if expiry is not None else None) == expected


@pytest.mark.parametrize(
    ("max_age", "expires_offset", "expected_revalidate"),
    [("0", 60, True), ("60", -60, False)],
)
def test_max_age_takes_precedence_over_expires(
    max_age: str, expires_offset: int, expected_revalidate: bool
) -> None:
    """Cache-Control freshness overrides a conflicting Expires value."""
    now = datetime.now(UTC)
    expires = email.utils.format_datetime(
        now + timedelta(seconds=expires_offset), usegmt=True
    )
    cacheable, expiry, revalidate = evaluate_http_cache_policy(
        {"Cache-Control": f"max-age={max_age}", "Expires": expires},
        received_at=now,
        now=now,
    )

    assert cacheable
    assert expiry is not None
    assert revalidate is expected_revalidate


def test_invalid_max_age_does_not_fall_back_to_expires() -> None:
    """Malformed Cache-Control freshness fails closed despite valid Expires."""
    now = datetime.now(UTC)
    cacheable, expiry, revalidate = evaluate_http_cache_policy(
        {
            "Cache-Control": "max-age=invalid",
            "Expires": email.utils.format_datetime(
                now + timedelta(seconds=60), usegmt=True
            ),
        },
        received_at=now,
        now=now,
    )

    assert not cacheable
    assert expiry is None
    assert revalidate


def test_invalidate_target_removes_only_exact_uri(tmp_path: Path) -> None:
    """Target invalidation leaves unrelated cache keys untouched."""

    async def scenario() -> None:
        cache = DiskCacheBackend(directory=tmp_path / "invalidate")
        target = "https://esi.evetech.net/status"
        other = "https://esi.evetech.net/markets"
        variant_key = f"http:GET:example-variant:{target}"
        await cache.set(
            f"http:GET:{target}",
            CachedHttpResponse(
                status=200,
                headers={},
                data={"target": True},
                received_at=datetime.now(UTC).isoformat(),
            ),
        )
        await cache.set(
            f"http:GET:{other}",
            CachedHttpResponse(
                status=200,
                headers={},
                data={"other": True},
                received_at=datetime.now(UTC).isoformat(),
            ),
        )
        await cache.set(
            variant_key,
            CachedHttpResponse(
                status=200,
                headers={},
                data={"variant": True},
                received_at=datetime.now(UTC).isoformat(),
            ),
        )

        await cache.invalidate_target(target)

        assert await cache.get(f"http:GET:{target}") is None
        assert await cache.get(variant_key) is None
        assert await cache.get(f"http:GET:{other}") is not None
        await cache.close()

    asyncio.run(scenario())


def _invalidate_cache_target(directory: str, target_uri: str) -> None:
    async def invalidate() -> None:
        cache = DiskCacheBackend(directory=directory)
        try:
            await cache.invalidate_target(target_uri)
        finally:
            await cache.close()

    asyncio.run(invalidate())


def test_target_invalidation_fences_cross_process_cache_misses(tmp_path: Path) -> None:
    """A fetch started before invalidation cannot publish an absent entry."""

    async def scenario() -> None:
        directory = tmp_path / "target-fence"
        cache = DiskCacheBackend(directory=directory)
        target = "https://esi.evetech.net/status?datasource=tranquility"
        old_generation = await cache.target_generation(target)
        context = multiprocessing.get_context("spawn")
        worker = context.Process(
            target=_invalidate_cache_target, args=(str(directory), target)
        )
        worker.start()
        worker.join(timeout=10)
        assert worker.exitcode == 0
        response = CachedHttpResponse(
            status=200,
            headers={},
            data={"stale": True},
            received_at=datetime.now(UTC).isoformat(),
            version="old-fetch",
        )
        assert not await cache.set_if_version(
            "logical-key",
            response,
            expected_version=None,
            target_uri=target,
            expected_generation=old_generation,
        )
        assert await cache.get("logical-key") is None
        await cache.close()

    asyncio.run(scenario())


def test_target_invalidation_removes_indexed_variants_only(tmp_path: Path) -> None:
    """An exact URI invalidates its variants, not different query targets."""

    async def scenario() -> None:
        cache = DiskCacheBackend(directory=tmp_path / "target-variants")
        target = "https://esi.evetech.net/status?language=en"
        other = "https://esi.evetech.net/status?language=de"
        entry = CachedHttpResponse(
            status=200,
            headers={},
            data={"fresh": True},
            received_at=datetime.now(UTC).isoformat(),
            version="first",
        )
        for key, uri in (
            ("variant-a", target),
            ("variant-b", target),
            ("other", other),
        ):
            generation = await cache.target_generation(uri)
            assert await cache.set_if_version(
                key,
                entry,
                expected_version=None,
                target_uri=uri,
                expected_generation=generation,
            )
        generation_before = await cache.target_generation(target)
        await cache.invalidate_target(target)

        assert await cache.target_generation(target) != generation_before
        assert await cache.get("variant-a") is None
        assert await cache.get("variant-b") is None
        assert await cache.get("other") is not None
        await cache.close()

    asyncio.run(scenario())


def test_target_invalidation_does_not_delete_reassigned_key(tmp_path: Path) -> None:
    """A stale target index cannot remove a key reassigned to another target."""

    async def scenario() -> None:
        cache = DiskCacheBackend(directory=tmp_path / "reassigned")
        entry = CachedHttpResponse(
            status=200,
            headers={},
            data={},
            received_at=datetime.now(UTC).isoformat(),
            version="old",
        )
        assert await cache.set_if_version(
            "key", entry, expected_version=None, target_uri="first"
        )
        replacement = msgspec.structs.replace(entry, version="new")
        assert await cache.set_if_version(
            "key", replacement, expected_version="old", target_uri="second"
        )
        await cache.invalidate_target("first")
        assert await cache.get("key") == replacement
        await cache.invalidate_target("second")
        assert await cache.get("key") is None
        await cache.close()

    asyncio.run(scenario())


def test_fenced_publication_rejects_unversioned_cache_entries(tmp_path: Path) -> None:
    """An existing entry without a version cannot be confused with a miss."""

    async def scenario() -> None:
        cache = DiskCacheBackend(directory=tmp_path / "unversioned")
        entry = CachedHttpResponse(
            status=200, headers={}, data={}, received_at=datetime.now(UTC).isoformat()
        )
        await cache.set("key", entry)
        replacement = msgspec.structs.replace(entry, version="replacement")
        with pytest.raises(CacheBackendError, match="version"):
            await cache.set_if_version(
                "key", replacement, expected_version=None, target_uri="target"
            )
        assert await cache.get("key") == entry
        await cache.close()

    asyncio.run(scenario())


def test_target_invalidation_rolls_back_on_invalid_index(tmp_path: Path) -> None:
    """A broken index cannot leave an invalidation half-applied."""

    async def scenario() -> None:
        cache = DiskCacheBackend(directory=tmp_path / "rollback")
        target = "https://esi.evetech.net/status"
        entry = CachedHttpResponse(
            status=200,
            headers={},
            data={},
            received_at=datetime.now(UTC).isoformat(),
            version="old",
        )
        assert await cache.set_if_version(
            "key", entry, expected_version=None, target_uri=target
        )
        digest = hashlib.sha256(target.encode()).hexdigest()
        storage = vars(cache)["_cache"]
        assert isinstance(storage, Cache)
        storage.set(f"eve-link:target:{digest}:invalid", 123)
        with pytest.raises(CacheBackendError, match="index"):
            await cache.invalidate_target(target)
        assert await cache.target_generation(target) is None
        assert await cache.get("key") == entry
        await cache.close()

    asyncio.run(scenario())


def _replace_cache_entry(directory: str, key: str) -> None:
    cache = DiskCacheBackend(directory=directory)
    asyncio.run(
        cache.set(
            key,
            CachedHttpResponse(
                status=200,
                headers={"etag": '"other"'},
                data={"worker": "B"},
                received_at=datetime.now(UTC).isoformat(),
                version="replacement",
            ),
        )
    )


def _hold_versioned_write(
    directory: str, started: Event, release: Event, result_queue: Queue[bool]
) -> None:
    class PausedCache(DiskCacheBackend):
        def _decode(self, value: object) -> object:
            decoded = super()._decode(value)
            started.set()
            if not release.wait(timeout=5):
                raise TimeoutError("test did not release first writer")
            return decoded

    async def write() -> None:
        cache = PausedCache(directory=directory, lock_timeout=2)
        try:
            published = await cache.set_if_version(
                "esi:race",
                CachedHttpResponse(
                    status=200,
                    headers={},
                    data={"worker": "first"},
                    received_at=datetime.now(UTC).isoformat(),
                    version="first",
                ),
                expected_version="old",
            )
            result_queue.put(published)
        finally:
            await cache.close()

    asyncio.run(write())


def test_cross_process_stale_publication_is_rejected(tmp_path: Path) -> None:
    """A worker cannot publish over an entry replaced by another process."""

    async def scenario() -> bool:
        cache = DiskCacheBackend(directory=tmp_path / "cross-process")
        key = "esi:cross-process"
        old = CachedHttpResponse(
            status=200,
            headers={"etag": '"old"'},
            data={"worker": "A"},
            received_at=datetime.now(UTC).isoformat(),
            version="old",
        )
        await cache.set(key, old)
        ctx = multiprocessing.get_context("spawn")
        process = ctx.Process(
            target=_replace_cache_entry,
            args=(str(tmp_path / "cross-process"), key),
        )
        process.start()
        process.join(timeout=10)
        assert process.exitcode == 0
        stale = CachedHttpResponse(
            status=200,
            headers={"etag": '"stale"'},
            data={"worker": "A-stale"},
            received_at=datetime.now(UTC).isoformat(),
            version="stale",
        )
        published = await cache.set_if_version(
            key,
            stale,
            expected_version="old",
        )
        await cache.close()
        return published

    assert asyncio.run(scenario()) is False


def test_cross_process_versioned_publication_is_atomic(tmp_path: Path) -> None:
    """A competing process cannot publish between the version check and write."""

    async def scenario() -> None:
        directory = tmp_path / "process-race"
        cache = DiskCacheBackend(directory=directory, lock_timeout=2)
        await cache.set(
            "esi:race",
            CachedHttpResponse(
                status=200,
                headers={},
                data={"worker": "old"},
                received_at=datetime.now(UTC).isoformat(),
                version="old",
            ),
        )
        context = multiprocessing.get_context("spawn")
        started = context.Event()
        release = context.Event()
        result_queue = context.Queue()
        worker = context.Process(
            target=_hold_versioned_write,
            args=(str(directory), started, release, result_queue),
        )
        worker.start()
        try:
            assert await asyncio.to_thread(started.wait, 5)
            competing = asyncio.create_task(
                cache.set_if_version(
                    "esi:race",
                    CachedHttpResponse(
                        status=200,
                        headers={},
                        data={"worker": "second"},
                        received_at=datetime.now(UTC).isoformat(),
                        version="second",
                    ),
                    expected_version="old",
                )
            )
            await asyncio.sleep(0.1)
            competing_was_blocked = not competing.done()
            release.set()
            competing_result = await competing
            await asyncio.to_thread(worker.join, 5)
            assert worker.exitcode == 0
            assert result_queue.get(timeout=1) is True
            assert competing_was_blocked
            assert competing_result is False
        finally:
            release.set()
            if worker.is_alive():
                await asyncio.to_thread(worker.join, 5)
            await cache.close()
            result_queue.close()

    asyncio.run(scenario())


def test_disk_cache_set_if_version_rejects_replacement(tmp_path: Path) -> None:
    """A changed entry version prevents stale in-flight publication."""

    async def scenario() -> None:
        cache = DiskCacheBackend(directory=tmp_path / "race")
        old = CachedHttpResponse(
            status=200,
            headers={"etag": '"old"'},
            data={"old": True},
            received_at=datetime.now(UTC).isoformat(),
            version="old-version",
        )
        replacement = CachedHttpResponse(
            status=200,
            headers={"etag": '"new"'},
            data={"new": True},
            received_at=datetime.now(UTC).isoformat(),
            version="new-version",
        )
        await cache.set("esi:status", old)
        await cache.set("esi:status", replacement)
        stale = CachedHttpResponse(
            status=200,
            headers={"etag": '"stale"'},
            data={"stale": True},
            received_at=datetime.now(UTC).isoformat(),
            version="stale-version",
        )

        published = await cache.set_if_version(
            "esi:status",
            stale,
            expected_version="old-version",
        )
        assert published is False
        current = await cache.get("esi:status")
        assert isinstance(current, CachedHttpResponse)
        assert current.version == "new-version"
        await cache.close()

    asyncio.run(scenario())


@pytest.mark.parametrize("operation", ["set", "delete"])
def test_version_comparison_and_update_are_atomic(
    tmp_path: Path, operation: str
) -> None:
    """Concurrent handles cannot both update the same version."""

    async def scenario() -> None:
        read_started = threading.Event()
        continue_first = threading.Event()

        class PausedCache(DiskCacheBackend):
            def _decode(self, value: object) -> object:
                decoded = super()._decode(value)
                read_started.set()
                if not continue_first.wait(timeout=5):
                    raise TimeoutError("test did not release first update")
                return decoded

        first = PausedCache(directory=tmp_path / "atomic", lock_timeout=2)
        second = DiskCacheBackend(directory=tmp_path / "atomic", lock_timeout=2)
        key = "esi:atomic"

        def entry(version: str) -> CachedHttpResponse:
            return CachedHttpResponse(
                status=200,
                headers={},
                data={"version": version},
                received_at=datetime.now(UTC).isoformat(),
                version=version,
            )

        await first.set(key, entry("old"))
        if operation == "set":
            first_task = asyncio.create_task(
                first.set_if_version(key, entry("first"), expected_version="old")
            )
        else:
            first_task = asyncio.create_task(
                first.delete_if_version(key, expected_version="old")
            )
        assert await asyncio.to_thread(read_started.wait, 1)
        second_task = asyncio.create_task(
            second.set_if_version(key, entry("second"), expected_version="old")
        )
        await asyncio.sleep(0.1)
        second_was_blocked = not second_task.done()
        continue_first.set()
        first_result, second_result = await asyncio.gather(first_task, second_task)
        await first.close()
        await second.close()

        assert second_was_blocked
        assert first_result is True
        assert second_result is False

    asyncio.run(scenario())


def test_http_adapter_send_uses_async_client(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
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
        headers: ClassVar[dict[str, str]] = {"content-type": "application/json"}

        def json(self) -> object:
            return {"status": "ok"}

    monkeypatch.setattr("pfmsoft.eve_link.http.AsyncClient", _FakeAsyncClient)

    async def scenario() -> None:
        transport = HttpTransportAdapter(
            timeout_seconds=60,
            user_agent="eve-link/1.0 (https://example.com)",
        )
        before = Instant.now()
        response = await transport.send(
            HttpRequest(method="GET", url="https://esi.evetech.net/status")
        )

        assert response.status == 200
        assert response.data == {"status": "ok"}
        assert response.received_at is not None
        assert before <= Instant.parse_iso(response.received_at) <= Instant.now()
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
            assert error.http_status == 302
        else:
            raise AssertionError("302 redirect was not reported")
        bodyless = await transport.send(
            HttpRequest(method="DELETE", url="https://esi.evetech.net/status")
        )
        assert bodyless.status == 204
        assert bodyless.data is None
        await transport.close()

    asyncio.run(scenario())


def test_http_adapter_preserves_status_for_malformed_response(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Malformed response bodies still retain the received HTTP status."""

    class _FakeResponse:
        status_code = 201
        headers: ClassVar[dict[str, str]] = {}

        def json(self) -> object:
            raise ValueError("not JSON")

    class _FakeAsyncClient:
        def __init__(self, **kwargs: object) -> None:
            pass

        async def request(self, method: str, url: str, **kwargs: object) -> object:
            return _FakeResponse()

        async def aclose(self) -> None:
            pass

    monkeypatch.setattr("pfmsoft.eve_link.http.AsyncClient", _FakeAsyncClient)

    async def scenario() -> None:
        transport = HttpTransportAdapter(user_agent="test")
        with pytest.raises(HttpBackendError) as caught:
            await transport.send(
                HttpRequest(method="POST", url="https://esi.evetech.net/status")
            )
        assert caught.value.http_status == 201
        await transport.close()

    asyncio.run(scenario())


def test_http_adapter_preserves_cooldown_for_malformed_response(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Malformed bodies do not discard rate-limit headers."""

    class _FakeResponse:
        status_code = 429
        headers: ClassVar[dict[str, str]] = {"Retry-After": "60"}

        def json(self) -> object:
            raise ValueError("not JSON")

    class _FakeAsyncClient:
        def __init__(self, **kwargs: object) -> None:
            pass

        async def request(self, method: str, url: str, **kwargs: object) -> object:
            return _FakeResponse()

        async def aclose(self) -> None:
            pass

    monkeypatch.setattr("pfmsoft.eve_link.http.AsyncClient", _FakeAsyncClient)

    async def scenario() -> None:
        transport = HttpTransportAdapter(user_agent="test")
        before = Instant.now()
        with pytest.raises(HttpBackendError) as caught:
            await transport.send(
                HttpRequest(method="GET", url="https://esi.evetech.net/status")
            )
        assert caught.value.http_status == 429
        assert caught.value.retry_after is not None
        assert (
            caught.value.retry_after.timestamp(unit="nanosecond")
            - before.timestamp(unit="nanosecond")
        ) / 1_000_000_000 >= 59
        await transport.close()

    asyncio.run(scenario())


def test_http_adapter_enforces_total_network_deadline(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A slow request cannot exceed the attempt's total network timeout."""
    stopped = False

    class _SlowClient:
        def __init__(self, **kwargs: object) -> None:
            pass

        async def request(self, method: str, url: str, **kwargs: object) -> object:
            nonlocal stopped
            try:
                await asyncio.sleep(0.05)
            finally:
                stopped = True
            return _BodylessResponse()

        async def aclose(self) -> None:
            pass

    class _BodylessResponse:
        status_code = 204
        headers: ClassVar[dict[str, str]] = {}

    monkeypatch.setattr("pfmsoft.eve_link.http.AsyncClient", _SlowClient)

    async def scenario() -> None:
        transport = HttpTransportAdapter(timeout_seconds=0.01, user_agent="test")
        with pytest.raises(HttpBackendError, match="deadline"):
            await transport.send(
                HttpRequest(method="GET", url="https://esi.evetech.net/status")
            )
        assert stopped
        await transport.close()

    asyncio.run(scenario())


def test_http_adapter_preserves_caller_cancellation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Caller cancellation is not reported as an attempt timeout."""
    started = asyncio.Event()

    class _WaitingClient:
        def __init__(self, **kwargs: object) -> None:
            pass

        async def request(self, method: str, url: str, **kwargs: object) -> object:
            started.set()
            await asyncio.Event().wait()

        async def aclose(self) -> None:
            pass

    monkeypatch.setattr("pfmsoft.eve_link.http.AsyncClient", _WaitingClient)

    async def scenario() -> None:
        transport = HttpTransportAdapter(user_agent="test")
        task = asyncio.create_task(
            transport.send(
                HttpRequest(method="GET", url="https://esi.evetech.net/status")
            )
        )
        await started.wait()
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        await transport.close()

    asyncio.run(scenario())


def test_typed_cached_response_round_trips_through_msgspec() -> None:
    """Cached metadata normalizes offsets without changing body timestamps."""
    entry = CachedHttpResponse(
        status=200,
        headers={"etag": '"123"'},
        data={"timestamp": "2026-12-19T02:00:00+02:00"},
        received_at="2026-12-19T02:00:00.123456789+02:00",
    )

    decoded = msgspec.json.decode(msgspec.json.encode(entry), type=CachedHttpResponse)

    assert decoded == entry
    assert decoded.received_at == "2026-12-19T00:00:00.123456789Z"
    assert decoded.data == {"timestamp": "2026-12-19T02:00:00+02:00"}


def test_http_response_timestamp_remains_decodable() -> None:
    """Transport responses normalize receipt times and remain decodable."""
    timestamp = "2026-12-19T02:00:00.123456789+02:00"
    response = msgspec.convert(
        {
            "status": 200,
            "data": None,
            "received_at": timestamp,
            "retry_after": timestamp,
            "error_limit_reset": timestamp,
            "monolith_retry_after": timestamp,
        },
        type=HttpResponse,
    )
    serialized = msgspec.json.decode(msgspec.json.encode(response))
    for field in (
        "received_at",
        "retry_after",
        "error_limit_reset",
        "monolith_retry_after",
    ):
        assert serialized[field] == "2026-12-19T00:00:00.123456789Z"


def test_disk_cache_round_trips_typed_cached_response(tmp_path: Path) -> None:
    """Disk storage restores the exact CachedHttpResponse type."""

    async def scenario() -> None:
        directory = tmp_path / "typed-cache"
        cache = DiskCacheBackend(directory=directory)
        entry = CachedHttpResponse(
            status=200,
            headers={"etag": '"typed"', "cache-control": "max-age=60"},
            data={"status": "ok"},
            received_at="2026-12-19T02:00:00.123456789+02:00",
            expires_at="2026-12-19T02:01:00.123456789+02:00",
        )
        await cache.set("esi:typed", entry)
        await cache.close()
        cache = DiskCacheBackend(directory=directory)
        restored = await cache.get("esi:typed")

        assert isinstance(restored, CachedHttpResponse)
        assert restored.headers["etag"] == '"typed"'
        assert restored.data == {"status": "ok"}
        assert restored.received_at == "2026-12-19T00:00:00.123456789Z"
        assert restored.expires_at == "2026-12-19T00:01:00.123456789Z"
        await cache.close()

    asyncio.run(scenario())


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


class _MemoryCache(DiskCacheBackend):
    def __init__(self) -> None:
        self.values: dict[str, object] = {}
        self.deleted: list[str] = []
        self.closed = False

    async def get(self, key: str) -> object | None:
        return self.values.get(key)

    async def set(self, key: str, value: object) -> None:
        self.values[key] = value

    async def delete(self, key: str) -> None:
        self.deleted.append(key)
        self.values.pop(key, None)

    async def set_if_version(
        self,
        key: str,
        value: object,
        *,
        expected_version: str | None,
        target_uri: str | None = None,
        expected_generation: str | None = None,
    ) -> bool:
        current = self.values.get(key)
        current_version = (
            current.version if isinstance(current, CachedHttpResponse) else None
        )
        if current_version != expected_version:
            return False
        self.values[key] = value
        return True

    async def delete_if_version(
        self,
        key: str,
        *,
        expected_version: str | None,
    ) -> bool:
        current = self.values.get(key)
        current_version = (
            current.version if isinstance(current, CachedHttpResponse) else None
        )
        if current_version != expected_version:
            return False
        self.deleted.append(key)
        self.values.pop(key, None)
        return True

    async def target_generation(self, target_uri: str) -> str | None:
        return None

    async def invalidate_target(self, target_uri: str) -> None:
        return None

    async def close(self) -> None:
        self.closed = True


class _RevalidationTransport(HttpTransportAdapter):
    def __init__(self, responses: list[HttpResponse]) -> None:
        self.responses = iter(responses)
        self.requests: list[HttpRequest] = []

    async def send(self, request: HttpRequest) -> HttpResponse:
        self.requests.append(request)
        return next(self.responses)

    async def close(self) -> None:
        return None


def test_revalidation_cache_separates_query_and_header_variants() -> None:
    """Cached responses cannot cross query, language, or compatibility dates."""

    async def scenario() -> None:
        class VariantTransport(HttpTransportAdapter):
            def __init__(self) -> None:
                self.requests: list[HttpRequest] = []

            async def send(self, request: HttpRequest) -> HttpResponse:
                self.requests.append(request)
                return HttpResponse(
                    status=200,
                    data=len(self.requests),
                    headers={"cache-control": "max-age=3600"},
                )

            async def close(self) -> None:
                return None

        transport = VariantTransport()
        cache = _MemoryCache()
        adapter = RevalidatingHttpCache(
            transport=transport,
            cache=cache,
        )
        url = "https://esi.evetech.net/status"
        requests = [
            HttpRequest(method="GET", url=url, query={"page": 1}),
            HttpRequest(method="GET", url=url, query={"page": 2}),
            HttpRequest(method="GET", url=url, headers={"Accept-Language": "fr"}),
            HttpRequest(
                method="GET", url=url, headers={"X-Compatibility-Date": "2026-11-19"}
            ),
        ]
        results = [await adapter.send(request) for request in requests]
        repeated = await adapter.send(requests[0])

        assert [response.data for response in results] == [1, 2, 3, 4]
        assert repeated.data == 1
        assert repeated.cache_status == "hit"
        assert len(transport.requests) == 4

    asyncio.run(scenario())


@pytest.mark.parametrize(
    ("method", "headers"),
    [
        ("POST", {}),
        ("GET", {"authorization": "Bearer token"}),
    ],
)
def test_revalidation_cache_skips_unsafe_requests(
    method: str, headers: dict[str, str]
) -> None:
    """Mutations and unpartitioned authorized requests are never reused."""

    async def scenario() -> None:
        cache = _MemoryCache()
        transport = _RevalidationTransport(
            [
                HttpResponse(
                    status=200, data=1, headers={"cache-control": "max-age=3600"}
                ),
                HttpResponse(
                    status=200, data=2, headers={"cache-control": "max-age=3600"}
                ),
            ]
        )
        adapter = RevalidatingHttpCache(
            transport=transport,
            cache=cache,
        )
        request = HttpRequest(
            method=method, url="https://esi.evetech.net/status", headers=headers
        )

        assert (await adapter.send(request)).data == 1
        assert (await adapter.send(request)).data == 2
        assert cache.values == {}

    asyncio.run(scenario())


def test_revalidation_cache_does_not_store_204() -> None:
    """Bodyless responses remain non-cacheable even with freshness headers."""

    async def scenario() -> None:
        cache = _MemoryCache()
        transport = _RevalidationTransport(
            [
                HttpResponse(
                    status=204, data=None, headers={"cache-control": "max-age=3600"}
                ),
                HttpResponse(
                    status=204, data=None, headers={"cache-control": "max-age=3600"}
                ),
            ]
        )
        adapter = RevalidatingHttpCache(
            transport=transport,
            cache=cache,
        )
        request = HttpRequest(method="GET", url="https://esi.evetech.net/status")

        assert (await adapter.send(request)).cache_status == "not-cacheable"
        assert (await adapter.send(request)).status == 204
        assert cache.values == {}
        assert len(transport.requests) == 2

    asyncio.run(scenario())


def test_stale_entry_sends_conditional_headers_and_accepts_304() -> None:
    """A 304 retains the cached body and refreshes retained metadata."""

    async def scenario() -> None:
        cache = _MemoryCache()
        transport = _RevalidationTransport(
            [
                HttpResponse(
                    status=200,
                    headers={"etag": '"tag-1"', "cache-control": "max-age=0"},
                    data={"status": "ok"},
                ),
                HttpResponse(status=304, data=None, headers={"etag": '"tag-2"'}),
            ]
        )
        revalidating = RevalidatingHttpCache(
            transport=transport,
            cache=cache,
        )

        request = HttpRequest(method="GET", url="https://esi.evetech.net/status")
        await revalidating.send(request)
        key = next(iter(cache.values))
        response = await revalidating.send(request)

        assert transport.requests[1].headers["If-None-Match"] == '"tag-1"'
        assert response.status == 200
        assert response.data == {"status": "ok"}
        assert response.cache_status == "revalidated"
        refreshed = cache.values[key]
        assert isinstance(refreshed, CachedHttpResponse)
        assert refreshed.headers["etag"] == '"tag-2"'

    asyncio.run(scenario())


def test_unusable_304_falls_back_to_full_response() -> None:
    """A 304 with no cache entry retries once and can return a full 200."""

    async def scenario() -> None:
        cache = _MemoryCache()
        transport = _RevalidationTransport(
            [
                HttpResponse(status=304, data=None, headers={}),
                HttpResponse(status=200, data={"fresh": True}, headers={}),
            ]
        )
        revalidating = RevalidatingHttpCache(
            transport=transport,
            cache=cache,
        )

        response = await revalidating.send(
            HttpRequest(method="GET", url="https://esi.evetech.net/status")
        )
        assert response.status == 200
        assert response.data == {"fresh": True}

    asyncio.run(scenario())


def test_no_store_refresh_removes_existing_entry() -> None:
    """A successful no-store refresh removes and does not reuse the old entry."""

    async def scenario() -> None:
        cache = _MemoryCache()
        transport = _RevalidationTransport(
            [
                HttpResponse(
                    status=200,
                    headers={"etag": '"old"', "cache-control": "max-age=0"},
                    data={"old": True},
                ),
                HttpResponse(
                    status=200,
                    data={"new": True},
                    headers={"cache-control": "no-store"},
                ),
            ]
        )
        revalidating = RevalidatingHttpCache(
            transport=transport,
            cache=cache,
        )

        request = HttpRequest(method="GET", url="https://esi.evetech.net/status")
        await revalidating.send(request)
        key = next(iter(cache.values))
        response = await revalidating.send(request)

        assert response.cache_status == "not-cacheable"
        assert key in cache.deleted
        assert key not in cache.values

    asyncio.run(scenario())
