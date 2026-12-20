"""Tests for persistent rewrite rate-limit state."""

import asyncio
import multiprocessing
import threading
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from pfmsoft.eve_link.rate_limit import (
    GLOBAL_ERROR_LIMIT_BUCKET,
    PersistentRateLimitState,
    RateLimitReservation,
    RateLimitStateError,
)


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
        assert state._cache.get(f"eve-link:rate-limit:ledger:{bucket}") is None
        await state.close()

    asyncio.run(scenario())


def _reserve_process(directory: str, output: multiprocessing.Queue) -> None:
    state = PersistentRateLimitState(directory=directory)
    reservation = asyncio.run(state.reserve(bucket="esi-test", cost=1))
    output.put(reservation.reservation_id)


def test_reserve_is_restart_safe_and_explicit(tmp_path: Path) -> None:
    """Reservations have UTC deadlines and release cleanly."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "rate-limit")
        reservation = await state.reserve(bucket="esi-test", cost=1)

        assert isinstance(reservation, RateLimitReservation)
        assert reservation.deadline > datetime.now(UTC)
        assert reservation.deadline.tzinfo is not None
        assert await state.release(reservation) is True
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


def test_invalid_backend_arguments_fail_explicitly(tmp_path: Path) -> None:
    """The protocol boundary rejects invalid reservation and cooldown values."""

    async def scenario() -> None:
        state = PersistentRateLimitState(directory=tmp_path / "rate-limit")
        with pytest.raises(RateLimitStateError, match="reservation"):
            await state.release("not-a-reservation")
        with pytest.raises(RateLimitStateError, match="timezone-aware"):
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
        state._cache.set("eve-link:rate-limit:cooldown:esi-test", corrupt)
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
        original_cache = first._cache
        entered = threading.Event()
        release = threading.Event()

        class PausedCache:
            def __getattr__(self, name: str) -> Any:
                return getattr(original_cache, name)

            def get(self, key: str, default: object = None) -> object:
                result = original_cache.get(key, default)
                entered.set()
                if not release.wait(timeout=5):
                    raise TimeoutError("test did not release cooldown transaction")
                return result

        monkeypatch.setattr(first, "_cache", PausedCache())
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
        monkeypatch.setattr(first, "_cache", original_cache)
        await first.close()
        await second.close()

    asyncio.run(scenario())


def test_cross_process_reservations_are_serialized(tmp_path: Path) -> None:
    """Separate processes can write reservations to the same compatible cache."""
    ctx = multiprocessing.get_context("spawn")
    output: multiprocessing.Queue = ctx.Queue()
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
        original_cache = first._cache

        class PausedCache:
            def __getattr__(self, name: str) -> Any:
                return getattr(original_cache, name)

            def get(self, key: str, default: object = None) -> object:
                result = original_cache.get(key, default)
                started.set()
                if not release.wait(timeout=5):
                    raise TimeoutError("test did not release first ledger update")
                return result

        monkeypatch.setattr(first, "_cache", PausedCache())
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
        monkeypatch.setattr(first, "_cache", original_cache)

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
        state._cache.set("eve-link:rate-limit:ledger:esi-test", corrupt)
        with pytest.raises(RateLimitStateError, match="ledger"):
            if operation == "reserve":
                await state.reserve(bucket="esi-test", cost=1)
            else:
                await state.release(reservation)
        await state.close()

    asyncio.run(scenario())
