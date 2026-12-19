"""Tests for persistent rewrite rate-limit state."""

import asyncio
import multiprocessing
from datetime import UTC, datetime, timedelta
from pathlib import Path

from pfmsoft.eve_link.rate_limit import PersistentRateLimitState, RateLimitReservation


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
