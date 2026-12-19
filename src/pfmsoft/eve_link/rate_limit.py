"""Persistent, protocol-oriented ESI rate-limit state."""

import asyncio
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

from diskcache_oxide import Cache

from pfmsoft.eve_link.errors import EveLinkError


class RateLimitStateError(EveLinkError):
    """Report unavailable or invalid persistent rate-limit state."""


@dataclass(frozen=True, slots=True, kw_only=True)
class RateLimitReservation:
    """One restart-safe request reservation."""

    reservation_id: str
    bucket: str
    cost: int
    deadline: datetime


class PersistentRateLimitState:
    """A separate diskcache-oxide ledger for shared rate-limit state."""

    def __init__(
        self,
        *,
        directory: str | Path,
        lock_timeout: float = 1.0,
        attempt_timeout_seconds: float = 60.0,
    ) -> None:
        """Open one persistent state handle."""
        path = Path(directory)
        path.mkdir(parents=True, exist_ok=True)
        self._attempt_timeout_seconds = attempt_timeout_seconds
        try:
            self._cache = Cache(
                str(path),
                timeout=lock_timeout,
                size_limit=None,
                eviction_policy="none",
                pickle=False,
                on_decode_error="raise",
                durable=False,
            )
        except Exception as error:
            raise RateLimitStateError(
                f"Unable to open rate-limit state '{path}': {error}"
            ) from error

    async def reserve(
        self,
        *,
        bucket: str,
        cost: int,
    ) -> RateLimitReservation:
        """Persist a reservation and return its restart-safe deadline."""
        if cost <= 0:
            raise RateLimitStateError("Rate-limit reservation cost must be positive")

        def reserve_sync() -> RateLimitReservation:
            now = datetime.now(UTC)
            reservation_id = str(uuid.uuid4())
            deadline = now + timedelta(seconds=self._attempt_timeout_seconds)
            ledger_key = f"eve-link:rate-limit:ledger:{bucket}"
            ledger = self._cache.get(ledger_key, {})
            reservations = ledger if isinstance(ledger, dict) else {}
            reservations = {
                key: value
                for key, value in reservations.items()
                if isinstance(value, str) and datetime.fromisoformat(value) > now
            }
            reservations[reservation_id] = deadline.isoformat()
            try:
                self._cache.set(
                    ledger_key,
                    reservations,
                    expire=int(self._attempt_timeout_seconds),
                )
            except Exception as error:
                raise RateLimitStateError(
                    f"Unable to reserve rate-limit bucket '{bucket}': {error}"
                ) from error
            return RateLimitReservation(
                reservation_id=reservation_id,
                bucket=bucket,
                cost=cost,
                deadline=deadline,
            )

        try:
            return await asyncio.to_thread(reserve_sync)
        except RateLimitStateError:
            raise
        except Exception as error:
            raise RateLimitStateError(
                f"Unable to reserve rate-limit bucket '{bucket}': {error}"
            ) from error

    async def release(
        self,
        reservation: RateLimitReservation,
    ) -> bool:
        """Release one reservation atomically."""

        def release_sync() -> bool:
            ledger_key = f"eve-link:rate-limit:ledger:{reservation.bucket}"
            ledger = self._cache.get(ledger_key, {})
            if not isinstance(ledger, dict):
                return False
            if reservation.reservation_id not in ledger:
                return False
            del ledger[reservation.reservation_id]
            self._cache.set(
                ledger_key,
                ledger,
                expire=int(self._attempt_timeout_seconds),
            )
            return True

        try:
            return await asyncio.to_thread(release_sync)
        except Exception as error:
            raise RateLimitStateError(
                f"Unable to release reservation '{reservation.reservation_id}': {error}"
            ) from error

    async def set_cooldown(
        self,
        *,
        bucket: str,
        deadline: datetime,
    ) -> None:
        """Persist a UTC cooldown deadline."""
        if deadline.tzinfo is None:
            raise RateLimitStateError("Cooldown deadline must be timezone-aware")
        key = f"eve-link:rate-limit:cooldown:{bucket}"
        seconds = max(
            0, int((deadline.astimezone(UTC) - datetime.now(UTC)).total_seconds())
        )
        try:
            await asyncio.to_thread(
                self._cache.set,
                key,
                deadline.astimezone(UTC).isoformat(),
                expire=seconds,
            )
        except Exception as error:
            raise RateLimitStateError(
                f"Unable to persist cooldown for '{bucket}': {error}"
            ) from error

    async def remaining_cooldown(
        self,
        *,
        bucket: str,
    ) -> timedelta | None:
        """Return remaining cooldown for a bucket."""
        key = f"eve-link:rate-limit:cooldown:{bucket}"
        try:
            value = await asyncio.to_thread(self._cache.get, key, None)
        except Exception as error:
            raise RateLimitStateError(
                f"Unable to read cooldown for '{bucket}': {error}"
            ) from error
        if not isinstance(value, str):
            return None
        try:
            deadline = datetime.fromisoformat(value)
        except ValueError as error:
            raise RateLimitStateError(
                f"Invalid cooldown deadline for '{bucket}'"
            ) from error
        remaining = deadline.astimezone(UTC) - datetime.now(UTC)
        return remaining if remaining > timedelta(0) else None

    async def close(self) -> None:
        """Close the persistent state handle."""
        await asyncio.to_thread(self._cache.close)
