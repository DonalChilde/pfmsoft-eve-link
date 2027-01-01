"""Tests for persistent rewrite rate-limit state."""

import asyncio
import multiprocessing
import threading
from datetime import UTC, datetime, timedelta
from multiprocessing.queues import Queue
from pathlib import Path
from types import TracebackType
from typing import Protocol, cast

import pytest
from diskcache_oxide import Cache
from whenever import Instant

from pfmsoft.eve_link.rate_limit import (
    GLOBAL_ERROR_LIMIT_BUCKET,
    PersistentRateLimitState,
    RateLimitCapacityError,
    RateLimitReconciliation,
    RateLimitReservation,
    RateLimitStateError,
    _store_expiry,
)


class _CacheTransaction(Protocol):
    def __enter__(self) -> Cache: ...

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
        /,
    ) -> bool: ...


def test_bucket_capacity_counts_reservations_and_released_usage(tmp_path: Path) -> None:
    """A configured window admits only requests fitting its local headroom."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "rate")
        await state.configure_bucket(
            bucket="esi-test",
            max_tokens=10,
            window=timedelta(minutes=15),
        )
        first = await state.reserve(bucket="esi-test", cost=2)
        second = await state.reserve(bucket="esi-test", cost=2)
        with pytest.raises(RateLimitCapacityError, match="capacity"):
            await state.reserve(bucket="esi-test", cost=6)
        assert await state.release(first)
        assert await state.release(second)
        with pytest.raises(RateLimitCapacityError, match="capacity"):
            await state.reserve(bucket="esi-test", cost=6)
        await state.close()

    asyncio.run(scenario())


def test_bucket_policy_rejects_impossible_request_without_waiting(
    tmp_path: Path,
) -> None:
    """A request larger than usable capacity is a policy error."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "rate")
        await state.configure_bucket(
            bucket="esi-test",
            max_tokens=5,
            window=timedelta(minutes=15),
        )
        with pytest.raises(RateLimitStateError, match="usable capacity"):
            await state.reserve(bucket="esi-test", cost=5)
        await state.close()

    asyncio.run(scenario())


def test_bucket_capacity_is_shared_between_handles(tmp_path: Path) -> None:
    """One process cannot bypass capacity reserved by another handle."""

    async def scenario() -> None:
        directory = tmp_path / "rate"
        first = PersistentRateLimitState(directory=directory)
        second = PersistentRateLimitState(directory=directory)
        await first.configure_bucket(
            bucket="esi-test",
            max_tokens=10,
            window=timedelta(minutes=15),
        )
        reservation = await first.reserve(bucket="esi-test", cost=5)
        with pytest.raises(RateLimitCapacityError, match="capacity"):
            await second.reserve(bucket="esi-test", cost=5)
        assert await second.release(reservation)
        await first.close()
        await second.close()

    asyncio.run(scenario())


def test_multi_bucket_reservation_is_atomic_on_failure(tmp_path: Path) -> None:
    """No group is reserved when another applicable group lacks capacity."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "rate")
        for bucket in ("esi:group:schema:public", "esi:group:observed:public"):
            await state.configure_bucket(
                bucket=bucket,
                max_tokens=10,
                window=timedelta(minutes=15),
            )
        blocker = await state.reserve(bucket="esi:group:observed:public", cost=9)
        with pytest.raises(RateLimitCapacityError):
            await state.reserve_many(
                buckets=("esi:group:schema:public", "esi:group:observed:public"),
                cost=5,
            )
        schema_reservation = await state.reserve(
            bucket="esi:group:schema:public", cost=5
        )
        assert await state.release(schema_reservation)
        assert await state.release(blocker)
        await state.close()

    asyncio.run(scenario())


def test_multi_bucket_release_is_atomic_on_missing_reservation(
    tmp_path: Path,
) -> None:
    """A failed group release rolls back every other reconciliation."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "rate")
        reservations = await state.reserve_many(
            buckets=("esi:group:schema:public", "esi:group:observed:public"),
            cost=5,
        )
        missing = RateLimitReservation(
            reservation_id="missing",
            bucket=reservations[1].bucket,
            cost=reservations[1].cost,
            admitted_at=reservations[1].admitted_at,
            deadline=reservations[1].deadline,
        )
        with pytest.raises(RateLimitStateError, match="missing"):
            await state.release_many(
                (
                    RateLimitReconciliation(reservation=reservations[0], used=2),
                    RateLimitReconciliation(reservation=missing, used=2),
                )
            )
        assert await state.release(reservations[0])
        assert await state.release(reservations[1])
        await state.close()

    asyncio.run(scenario())


def test_server_remaining_constrains_subsequent_reservations(tmp_path: Path) -> None:
    """A valid remaining-token observation caps later local admission."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "rate")
        await state.configure_bucket(
            bucket="esi-test",
            max_tokens=10,
            window=timedelta(minutes=15),
        )
        reservation = await state.reserve(bucket="esi-test", cost=5)
        assert await state.release(reservation, used=2, remaining=3)
        assert await state.release(await state.reserve(bucket="esi-test", cost=3))
        with pytest.raises(RateLimitCapacityError, match="capacity"):
            await state.reserve(bucket="esi-test", cost=1)
        await state.close()

    asyncio.run(scenario())


@pytest.mark.parametrize("remaining", [-1, True, 1.5, "3"])
def test_invalid_server_remaining_fails_closed(
    tmp_path: Path, remaining: object
) -> None:
    """Malformed response observations cannot be stored as valid capacity."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "rate")
        reservation = await state.reserve(bucket="esi-test", cost=1)
        with pytest.raises(RateLimitStateError, match="remaining"):
            await state.release(reservation, remaining=remaining)
        await state.close()

    asyncio.run(scenario())


def test_unreleased_reservation_retains_full_bucket_window(tmp_path: Path) -> None:
    """A potentially sent request remains conservative beyond its HTTP deadline."""

    async def scenario() -> None:
        state = PersistentRateLimitState(
            directory=tmp_path / "rate", attempt_timeout_seconds=0.1
        )
        await state.configure_bucket(
            bucket="esi-test",
            max_tokens=10,
            window=timedelta(seconds=1),
        )
        reservation = await state.reserve(bucket="esi-test", cost=5)
        await asyncio.sleep(0.12)
        with pytest.raises(RateLimitCapacityError) as caught:
            await state.reserve(bucket="esi-test", cost=5)
        assert caught.value.available_at > reservation.deadline.add(seconds=0.5)
        await state.close()

    asyncio.run(scenario())


def test_response_learns_group_for_future_route_admission(tmp_path: Path) -> None:
    """A route without schema metadata reuses its valid response group."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "rate")
        reservation = await state.reserve(bucket="esi:public:GetUnknown", cost=5)
        assert await state.release(
            reservation,
            used=2,
            remaining=8,
            target_bucket="esi:group:market:public",
            max_tokens=10,
            window=timedelta(minutes=15),
        )
        assert await state.resolve_bucket("esi:public:GetUnknown") == (
            "esi:group:market:public",
            10,
            timedelta(minutes=15).total_seconds(),
        )
        with pytest.raises(RateLimitCapacityError, match="capacity"):
            await state.reserve(bucket="esi:group:market:public", cost=9)
        await state.close()

    asyncio.run(scenario())


def test_learned_policy_cannot_expand_existing_group_capacity(tmp_path: Path) -> None:
    """Response learning preserves an already stricter group policy."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "rate")
        await state.configure_bucket(
            bucket="esi:group:market:public",
            max_tokens=10,
            window=timedelta(minutes=30),
        )
        reservation = await state.reserve(bucket="esi:public:GetUnknown", cost=5)
        assert await state.release(
            reservation,
            used=2,
            remaining=8,
            target_bucket="esi:group:market:public",
            max_tokens=20,
            window=timedelta(minutes=15),
        )
        blocked = await state.reserve(bucket="esi:group:market:public", cost=7)
        with pytest.raises(RateLimitCapacityError):
            await state.reserve(bucket="esi:group:market:public", cost=1)
        assert await state.release(blocked)
        await state.close()

    asyncio.run(scenario())


def test_confirmed_route_replaces_stale_group_assignment(tmp_path: Path) -> None:
    """A fresh schema/response agreement updates future route admission."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "rate")
        old = await state.reserve(bucket="esi:public:GetStatus", cost=5)
        assert await state.release(
            old,
            used=2,
            target_bucket="esi:group:old:public",
            max_tokens=10,
            window=timedelta(minutes=15),
        )
        await state.confirm_bucket(
            route_bucket="esi:public:GetStatus",
            target_bucket="esi:group:new:public",
            max_tokens=10,
            window=timedelta(minutes=15),
        )
        assert await state.resolve_bucket("esi:public:GetStatus") == (
            "esi:group:new:public",
            10,
            900.0,
        )
        await state.close()

    asyncio.run(scenario())


@pytest.mark.parametrize(
    ("max_tokens", "window"),
    [
        (0, timedelta(minutes=1)),
        (True, timedelta(minutes=1)),
        (1.5, timedelta(minutes=1)),
        (10, timedelta(0)),
        (10, "15m"),
    ],
)
def test_bucket_policy_rejects_invalid_limits(
    tmp_path: Path, max_tokens: object, window: object
) -> None:
    """Bucket limits must be positive integers and supported durations."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "rate")
        with pytest.raises(RateLimitStateError, match="bucket limit"):
            await state.configure_bucket(
                bucket="esi-test", max_tokens=max_tokens, window=window
            )
        await state.close()

    asyncio.run(scenario())


def test_more_restrictive_bucket_policy_replaces_known_limit(tmp_path: Path) -> None:
    """A newer compatible policy can reduce tokens or extend the window."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "rate")
        await state.configure_bucket(
            bucket="esi-test",
            max_tokens=20,
            window=timedelta(minutes=15),
        )
        await state.configure_bucket(
            bucket="esi-test",
            max_tokens=10,
            window=timedelta(minutes=30),
        )
        await state.reserve(bucket="esi-test", cost=9)
        with pytest.raises(RateLimitCapacityError):
            await state.reserve(bucket="esi-test", cost=1)
        await state.close()

    asyncio.run(scenario())


def test_more_permissive_bucket_policy_cannot_expand_capacity(
    tmp_path: Path,
) -> None:
    """A stale or optimistic observation retains the stricter known policy."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "rate")
        await state.configure_bucket(
            bucket="esi-test",
            max_tokens=10,
            window=timedelta(minutes=30),
        )
        await state.configure_bucket(
            bucket="esi-test",
            max_tokens=20,
            window=timedelta(minutes=15),
        )
        reservation = await state.reserve(bucket="esi-test", cost=9)
        with pytest.raises(RateLimitCapacityError):
            await state.reserve(bucket="esi-test", cost=1)
        assert await state.release(reservation)
        await state.close()

    asyncio.run(scenario())


def test_incomparable_bucket_policies_are_combined_conservatively(
    tmp_path: Path,
) -> None:
    """Different windows keep the lower capacity and longer retention."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "rate")
        await state.configure_bucket(
            bucket="esi-test",
            max_tokens=10,
            window=timedelta(minutes=15),
        )
        await state.configure_bucket(
            bucket="esi-test",
            max_tokens=20,
            window=timedelta(minutes=30),
        )
        reservation = await state.reserve(bucket="esi-test", cost=9)
        with pytest.raises(RateLimitCapacityError):
            await state.reserve(bucket="esi-test", cost=1)
        assert await state.release(reservation)
        await state.close()

    asyncio.run(scenario())


@pytest.mark.parametrize("scope", ["route", "global"])
def test_reservation_rejects_active_cooldown(tmp_path: Path, scope: str) -> None:
    """Admission checks the route and shared 420 cooldown before reservation."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "cooldowns")
        bucket = "esi:public:GetStatus"
        cooldown = bucket if scope == "route" else GLOBAL_ERROR_LIMIT_BUCKET
        await state.set_cooldown(
            bucket=cooldown, deadline=datetime.now(UTC) + timedelta(seconds=30)
        )
        with pytest.raises(RateLimitStateError, match="cooldown"):
            await state.reserve(bucket=bucket, cost=1)
        storage = vars(state)["_cache"]
        assert isinstance(storage, Cache)
        assert storage.get(f"eve-link:rate-limit:ledger:{bucket}") is None
        await state.close()

    asyncio.run(scenario())


def _reserve_process(directory: str, output: Queue[str]) -> None:
    state = PersistentRateLimitState(directory=directory)
    reservation = asyncio.run(state.reserve(bucket="esi-test", cost=1))
    output.put(reservation.reservation_id)


def test_reserve_is_restart_safe_and_explicit(tmp_path: Path) -> None:
    """Reservations have UTC deadlines and release cleanly."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "rate-limit")
        reservation = await state.reserve(bucket="esi-test", cost=1)

        assert isinstance(reservation, RateLimitReservation)
        assert reservation.deadline > Instant.now()
        assert reservation.deadline.format_iso().endswith("Z")
        assert await state.release(reservation) is True
        await state.close()

    asyncio.run(scenario())


@pytest.mark.parametrize("multiple", [False, True])
def test_persisted_rate_limit_timestamps_use_utc_iso_strings(
    tmp_path: Path, multiple: bool
) -> None:
    """Reservation, usage, observation, and cooldown timestamps use UTC ISO."""

    def assert_timestamp(value: object) -> None:
        assert isinstance(value, str)
        assert value == Instant.parse_iso(value).format_iso()

    async def scenario() -> None:
        directory = tmp_path / "rate"
        state = PersistentRateLimitState(directory=directory)
        bucket = "esi-test"
        await state.configure_bucket(
            bucket=bucket, max_tokens=10, window=timedelta(minutes=15)
        )
        reservations = (
            await state.reserve_many(buckets=(bucket,), cost=1)
            if multiple
            else (await state.reserve(bucket=bucket, cost=1),)
        )
        storage = vars(state)["_cache"]
        assert isinstance(storage, Cache)
        ledger = storage.get(f"eve-link:rate-limit:ledger:{bucket}")
        assert isinstance(ledger, dict)
        for deadline, _ in ledger.values():
            assert_timestamp(deadline)

        if multiple:
            await state.release_many(
                (
                    RateLimitReconciliation(
                        reservation=reservations[0], used=1, remaining=5
                    ),
                )
            )
        else:
            await state.release(reservations[0], used=1, remaining=5)

        usage = storage.get(f"eve-link:rate-limit:usage:{bucket}")
        remaining = storage.get(f"eve-link:rate-limit:remaining:{bucket}")
        assert isinstance(usage, list)
        assert isinstance(remaining, tuple)
        assert_timestamp(usage[0][0])
        assert_timestamp(remaining[0])

        deadline = datetime.now(UTC) + timedelta(seconds=30)
        await state.set_cooldown(bucket="cooldown", deadline=deadline)
        assert_timestamp(storage.get("eve-link:rate-limit:cooldown:cooldown"))
        await state.close()

        reopened = PersistentRateLimitState(directory=directory)
        assert await reopened.remaining_cooldown(bucket="cooldown") is not None
        await reopened.close()

    asyncio.run(scenario())


def test_fractional_attempt_timeout_preserves_reservation(tmp_path: Path) -> None:
    """A subsecond reservation remains visible to another cache handle."""

    async def scenario() -> None:
        directory = tmp_path / "rate"
        first = PersistentRateLimitState(
            directory=directory, attempt_timeout_seconds=0.8
        )
        second = PersistentRateLimitState(
            directory=directory, attempt_timeout_seconds=0.8
        )
        reservation = await first.reserve(bucket="esi-test", cost=1)
        assert await second.release(reservation)
        await first.close()
        await second.close()

    asyncio.run(scenario())


def test_shorter_handle_does_not_expire_other_reservations(tmp_path: Path) -> None:
    """Reserve and release cannot shorten another handle's live deadline."""

    async def scenario() -> None:
        directory = tmp_path / "rate"
        long_state = PersistentRateLimitState(
            directory=directory, attempt_timeout_seconds=60
        )
        short_state = PersistentRateLimitState(
            directory=directory, attempt_timeout_seconds=5
        )
        long_reservation = await long_state.reserve(bucket="esi-test", cost=1)
        short_reservation = await short_state.reserve(bucket="esi-test", cost=1)
        key = "eve-link:rate-limit:ledger:esi-test"
        storage = vars(long_state)["_cache"]
        assert isinstance(storage, Cache)
        _, expiry = storage.get(key, expire_time=True)
        assert isinstance(expiry, float)
        assert expiry >= long_reservation.deadline.timestamp(unit="second") - 0.01
        assert await short_state.release(short_reservation)
        _, expiry = storage.get(key, expire_time=True)
        assert isinstance(expiry, float)
        assert expiry >= long_reservation.deadline.timestamp(unit="second") - 0.01
        assert await long_state.release(long_reservation)
        await long_state.close()
        await short_state.close()

    asyncio.run(scenario())


@pytest.mark.parametrize(
    "timeout", [0, -1, True, float("inf"), float("nan"), 1e-12, 1e300, 10**400, "1"]
)
def test_invalid_attempt_timeout_fails_before_opening_state(
    tmp_path: Path, timeout: object
) -> None:
    """Invalid attempt deadlines fail explicitly before creating state."""
    directory = tmp_path / "rate"
    with pytest.raises(RateLimitStateError, match="timeout"):
        PersistentRateLimitState(
            directory=directory, attempt_timeout_seconds=cast(float, timeout)
        )
    assert not directory.exists()


@pytest.mark.parametrize("cost", [0, -1, True, 1.5])
def test_invalid_reservation_cost_is_rejected(tmp_path: Path, cost: object) -> None:
    """Reservations require a positive integer token cost."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "rate")
        with pytest.raises(RateLimitStateError, match="cost"):
            await state.reserve(bucket="esi-test", cost=cast(int, cost))
        await state.close()

    asyncio.run(scenario())


def test_cooldown_blocks_until_deadline(tmp_path: Path) -> None:
    """A persisted cooldown prevents new reservations until expiry."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "rate-limit")
        deadline = datetime.now(UTC) + timedelta(seconds=30)
        await state.set_cooldown(bucket="esi-test", deadline=deadline)

        remaining = await state.remaining_cooldown(bucket="esi-test")

        assert remaining is not None
        assert remaining > timedelta(0)
        await state.close()

    asyncio.run(scenario())


def test_submicrosecond_cooldown_rounds_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A positive submicrosecond cooldown cannot be reported as expired."""
    now = Instant.now()

    class FrozenInstant:
        @staticmethod
        def now() -> Instant:
            return now

        @staticmethod
        def parse_iso(value: str) -> Instant:
            return Instant.parse_iso(value)

    monkeypatch.setattr("pfmsoft.eve_link.rate_limit.Instant", FrozenInstant)

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "rate")
        storage = vars(state)["_cache"]
        assert isinstance(storage, Cache)
        storage.set(
            "eve-link:rate-limit:cooldown:esi-test",
            now.add(nanoseconds=1).format_iso(),
        )
        assert await state.remaining_cooldown(bucket="esi-test") == timedelta(
            microseconds=1
        )
        await state.close()

    asyncio.run(scenario())


def test_rate_limit_retention_preserves_nanoseconds(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Reservation retention uses the full persisted timestamp precision."""
    now = Instant.parse_iso("2027-01-01T00:00:00Z")

    class FrozenInstant:
        @staticmethod
        def now() -> Instant:
            return now

        @staticmethod
        def parse_iso(value: str) -> Instant:
            return Instant.parse_iso(value)

    monkeypatch.setattr("pfmsoft.eve_link.rate_limit.Instant", FrozenInstant)
    expiry = _store_expiry(
        reservations={"reservation": ("2027-01-01T00:00:01.000000001Z", 1)},
        usage=[],
        window_seconds=None,
    )
    assert expiry == pytest.approx(1.000000001, abs=1e-12)


def test_invalid_backend_arguments_fail_explicitly(tmp_path: Path) -> None:
    """The protocol boundary rejects invalid reservation and cooldown values."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "rate-limit")
        with pytest.raises(RateLimitStateError, match="reservation"):
            await state.release("not-a-reservation")
        with pytest.raises(RateLimitStateError, match="Cooldown deadline"):
            await state.set_cooldown(bucket="esi-test", deadline="not-a-date")
        await state.close()

    asyncio.run(scenario())


@pytest.mark.parametrize("action", ["read", "write", "reserve"])
@pytest.mark.parametrize("corrupt", [None, 123, "invalid", "2026-01-01T00:00:00"])
def test_corrupt_cooldown_does_not_allow_new_requests(
    tmp_path: Path, corrupt: object, action: str
) -> None:
    """Malformed persisted cooldowns fail closed rather than becoming misses."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "rate-limit")
        storage = vars(state)["_cache"]
        assert isinstance(storage, Cache)
        storage.set("eve-link:rate-limit:cooldown:esi-test", corrupt)
        with pytest.raises(RateLimitStateError, match="cooldown"):
            if action == "read":
                await state.remaining_cooldown(bucket="esi-test")
            elif action == "write":
                await state.set_cooldown(
                    bucket="esi-test", deadline=datetime.now(UTC) + timedelta(seconds=1)
                )
            else:
                await state.reserve(bucket="esi-test", cost=1)
        await state.close()

    asyncio.run(scenario())


def test_global_cooldown_and_admission_share_transaction(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A competing admission cannot pass a cooldown being committed."""

    async def scenario() -> None:
        first = PersistentRateLimitState(directory=tmp_path / "rate", lock_timeout=2)
        second = PersistentRateLimitState(directory=tmp_path / "rate", lock_timeout=2)
        original_cache_value = vars(first)["_cache"]
        assert isinstance(original_cache_value, Cache)
        original_cache = original_cache_value
        entered = threading.Event()
        release = threading.Event()

        class PausedCache:
            def get(self, key: str, default: object = None) -> object:
                result = original_cache.get(key, default)
                entered.set()
                if not release.wait(timeout=5):
                    raise TimeoutError("test did not release cooldown transaction")
                return result

            def set(
                self, key: str, value: object, *, expire: float | None = None
            ) -> None:
                original_cache.set(key, value, expire=expire)

            def delete(self, key: str) -> None:
                original_cache.delete(key)

            def transact(self) -> _CacheTransaction:
                return original_cache.transact()

            def close(self) -> None:
                original_cache.close()

        monkeypatch.setitem(vars(first), "_cache", PausedCache())
        writer = asyncio.create_task(
            first.set_cooldown(
                bucket=GLOBAL_ERROR_LIMIT_BUCKET,
                deadline=datetime.now(UTC) + timedelta(seconds=30),
            )
        )
        try:
            assert await asyncio.to_thread(entered.wait, 1)
            reservation = asyncio.create_task(
                second.reserve(bucket="esi:public:another-route", cost=1)
            )
            await asyncio.sleep(0.1)
            assert not reservation.done()
        finally:
            release.set()
        await writer
        with pytest.raises(RateLimitStateError, match="cooldown"):
            await reservation
        await first.close()
        await second.close()

    asyncio.run(scenario())


def test_cross_process_reservations_are_serialized(tmp_path: Path) -> None:
    """Separate processes can write reservations to the same compatible cache."""
    ctx = multiprocessing.get_context("spawn")
    output: Queue[str] = ctx.Queue()
    process = ctx.Process(
        target=_reserve_process,
        args=(str(tmp_path / "rate-limit"), output),
    )
    process.start()
    process.join(timeout=10)

    assert process.exitcode == 0
    reservation_id = output.get(timeout=10)
    assert isinstance(reservation_id, str)


@pytest.mark.parametrize("operation", ["reserve", "release"])
def test_ledger_updates_are_atomic_across_handles(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, operation: str
) -> None:
    """Concurrent ledger updates preserve every unfinished reservation."""

    async def scenario() -> None:
        first = PersistentRateLimitState(directory=tmp_path / "ledger", lock_timeout=2)
        second = PersistentRateLimitState(directory=tmp_path / "ledger", lock_timeout=2)
        existing = await first.reserve(bucket="esi-test", cost=1)
        started = threading.Event()
        release = threading.Event()
        original_cache_value = vars(first)["_cache"]
        assert isinstance(original_cache_value, Cache)
        original_cache = original_cache_value

        class PausedCache:
            def get(self, key: str, default: object = None) -> object:
                result = original_cache.get(key, default)
                started.set()
                if not release.wait(timeout=5):
                    raise TimeoutError("test did not release first ledger update")
                return result

            def set(
                self, key: str, value: object, *, expire: float | None = None
            ) -> None:
                original_cache.set(key, value, expire=expire)

            def delete(self, key: str) -> None:
                original_cache.delete(key)

            def transact(self) -> _CacheTransaction:
                return original_cache.transact()

            def close(self) -> None:
                original_cache.close()

        monkeypatch.setitem(vars(first), "_cache", PausedCache())
        if operation == "reserve":
            first_task = asyncio.create_task(first.reserve(bucket="esi-test", cost=1))
        else:
            first_task = asyncio.create_task(first.release(existing))
        assert await asyncio.to_thread(started.wait, 1)
        second_task = asyncio.create_task(second.reserve(bucket="esi-test", cost=1))
        await asyncio.sleep(0.1)
        second_was_blocked = not second_task.done()
        release.set()
        first_result, second_result = await asyncio.gather(first_task, second_task)
        assert second_was_blocked
        assert await second.release(second_result)
        if isinstance(first_result, RateLimitReservation):
            assert await first.release(first_result)
            assert await first.release(existing)
        else:
            assert first_result is True
        await first.close()
        await second.close()

    asyncio.run(scenario())


def test_cooldown_never_shortens_and_keeps_fractional_seconds(tmp_path: Path) -> None:
    """An older response cannot replace a longer cooldown or expire it early."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "cooldowns")
        now = datetime.now(UTC)
        await state.set_cooldown(
            bucket="esi-test", deadline=now + timedelta(seconds=30)
        )
        await state.set_cooldown(bucket="esi-test", deadline=now + timedelta(seconds=1))
        remaining = await state.remaining_cooldown(bucket="esi-test")
        assert remaining is not None
        assert remaining > timedelta(seconds=25)

        await state.set_cooldown(
            bucket="short", deadline=datetime.now(UTC) + timedelta(milliseconds=500)
        )
        assert await state.remaining_cooldown(bucket="short") is not None
        await state.close()

    asyncio.run(scenario())


@pytest.mark.parametrize("operation", ["reserve", "release"])
@pytest.mark.parametrize("corrupt", ["corrupt", {"a": 123}, {"a": "2026-01-01"}])
def test_corrupt_ledger_fails_instead_of_discarding_reservations(
    tmp_path: Path, operation: str, corrupt: object
) -> None:
    """Malformed persisted state cannot be treated as an empty ledger."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "corrupt")
        reservation = await state.reserve(bucket="esi-test", cost=1)
        storage = vars(state)["_cache"]
        assert isinstance(storage, Cache)
        storage.set("eve-link:rate-limit:ledger:esi-test", corrupt)
        with pytest.raises(RateLimitStateError, match="ledger"):
            if operation == "reserve":
                await state.reserve(bucket="esi-test", cost=1)
            else:
                await state.release(reservation)
        await state.close()

    asyncio.run(scenario())
