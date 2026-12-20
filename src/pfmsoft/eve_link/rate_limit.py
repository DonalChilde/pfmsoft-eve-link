"""Persistent, protocol-oriented ESI rate-limit state."""

import math
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import cast

from diskcache_oxide import Cache

from pfmsoft.eve_link.blocking import run_blocking
from pfmsoft.eve_link.errors import EveLinkError

GLOBAL_ERROR_LIMIT_BUCKET = "esi:global:error-limit"


class RateLimitStateError(EveLinkError):
    """Report unavailable or invalid persistent rate-limit state."""


class RateLimitOperationError(RateLimitStateError):
    """Report a rate-limit operation failure with any received HTTP status."""

    def __init__(self, message: str, *, http_status: int | None = None) -> None:
        """Retain the status when reservation cleanup follows a response."""
        super().__init__(message)
        self.http_status = http_status


@dataclass(frozen=True, slots=True, kw_only=True)
class RateLimitReservation:
    """One restart-safe request reservation."""

    reservation_id: str
    bucket: str
    cost: int
    deadline: datetime


def _validated_cooldown(value: object, *, bucket: str) -> datetime:
    if not isinstance(value, str):
        raise RateLimitStateError(f"Invalid cooldown deadline for '{bucket}'")
    try:
        deadline = datetime.fromisoformat(value)
    except ValueError as error:
        raise RateLimitStateError(
            f"Invalid cooldown deadline for '{bucket}'"
        ) from error
    if deadline.utcoffset() is None:
        raise RateLimitStateError(f"Invalid cooldown deadline for '{bucket}'")
    return deadline.astimezone(UTC)


def _validated_ledger(value: object, *, bucket: str) -> dict[str, str]:
    if not isinstance(value, dict):
        raise RateLimitStateError(f"Invalid reservation ledger for '{bucket}'")
    reservations: dict[str, str] = {}
    for key, deadline in cast(dict[object, object], value).items():
        if not isinstance(key, str) or not isinstance(deadline, str):
            raise RateLimitStateError(f"Invalid reservation ledger for '{bucket}'")
        try:
            parsed = datetime.fromisoformat(deadline)
        except ValueError as error:
            raise RateLimitStateError(
                f"Invalid reservation ledger for '{bucket}'"
            ) from error
        if parsed.utcoffset() is None:
            raise RateLimitStateError(f"Invalid reservation ledger for '{bucket}'")
        reservations[key] = deadline
    return reservations


class PersistentRateLimitState:
    """A separate diskcache-oxide ledger for shared rate-limit state."""

    def __init__(
        self,
        *,
        directory: str | Path,
        lock_timeout: float = 1.0,
        attempt_timeout_seconds: float = 60.0,
    ) -> None:
        """Open one persistent state handle with a finite, positive timeout."""
        if (
            type(attempt_timeout_seconds) not in (int, float)
            or (
                isinstance(attempt_timeout_seconds, float)
                and not math.isfinite(attempt_timeout_seconds)
            )
            or attempt_timeout_seconds <= 0
        ):
            raise RateLimitStateError("Attempt timeout must be finite and positive")
        try:
            attempt_timeout = timedelta(seconds=attempt_timeout_seconds)
        except OverflowError as error:
            raise RateLimitStateError("Attempt timeout is out of range") from error
        if attempt_timeout <= timedelta(0):
            raise RateLimitStateError("Attempt timeout is too short to represent")
        if attempt_timeout > datetime.max.replace(tzinfo=UTC) - datetime.now(UTC):
            raise RateLimitStateError("Attempt timeout is out of range")
        path = Path(directory)
        path.mkdir(parents=True, exist_ok=True)
        self._attempt_timeout = attempt_timeout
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
        if type(cost) is not int or cost <= 0:
            raise RateLimitStateError(
                "Rate-limit reservation cost must be a positive integer"
            )

        def reserve_sync() -> RateLimitReservation:
            reservation_id = str(uuid.uuid4())
            ledger_key = f"eve-link:rate-limit:ledger:{bucket}"
            deadline: datetime | None = None
            with self._cache.transact():
                now = datetime.now(UTC)
                missing = object()
                for cooldown_bucket in (GLOBAL_ERROR_LIMIT_BUCKET, bucket):
                    cooldown_key = f"eve-link:rate-limit:cooldown:{cooldown_bucket}"
                    value = self._cache.get(cooldown_key, missing)
                    if (
                        value is not missing
                        and _validated_cooldown(value, bucket=cooldown_bucket) > now
                    ):
                        raise RateLimitStateError(
                            f"Rate-limit cooldown active for '{cooldown_bucket}'"
                        )
                candidate_deadline = now + self._attempt_timeout
                reservations = _validated_ledger(
                    self._cache.get(ledger_key, {}), bucket=bucket
                )
                reservations = {
                    key: value
                    for key, value in reservations.items()
                    if datetime.fromisoformat(value) > now
                }
                reservations[reservation_id] = candidate_deadline.isoformat()
                expiry = max(
                    datetime.fromisoformat(value) for value in reservations.values()
                )
                self._cache.set(
                    ledger_key,
                    reservations,
                    expire=(expiry - now).total_seconds(),
                )
                deadline = candidate_deadline
            if deadline is None:
                raise RateLimitStateError(
                    f"Reservation transaction did not complete for '{bucket}'"
                )
            return RateLimitReservation(
                reservation_id=reservation_id,
                bucket=bucket,
                cost=cost,
                deadline=deadline,
            )

        try:
            return await run_blocking("reserving rate-limit capacity", reserve_sync)
        except RateLimitStateError:
            raise
        except Exception as error:
            raise RateLimitStateError(
                f"Unable to reserve rate-limit bucket '{bucket}': {error}"
            ) from error

    async def release(
        self,
        reservation: object,
    ) -> bool:
        """Release one reservation atomically."""
        if not isinstance(reservation, RateLimitReservation):
            raise RateLimitStateError("Invalid rate-limit reservation")

        def release_sync() -> bool:
            ledger_key = f"eve-link:rate-limit:ledger:{reservation.bucket}"
            result: bool | None = None
            with self._cache.transact():
                ledger = _validated_ledger(
                    self._cache.get(ledger_key, {}), bucket=reservation.bucket
                )
                present = reservation.reservation_id in ledger
                if present:
                    del ledger[reservation.reservation_id]
                    now = datetime.now(UTC)
                    live = {
                        key: value
                        for key, value in ledger.items()
                        if datetime.fromisoformat(value) > now
                    }
                    if live:
                        expiry = max(
                            datetime.fromisoformat(value) for value in live.values()
                        )
                        self._cache.set(
                            ledger_key, live, expire=(expiry - now).total_seconds()
                        )
                    else:
                        self._cache.delete(ledger_key)
                result = present
            if result is None:
                raise RateLimitStateError(
                    f"Release transaction did not complete for '{reservation.bucket}'"
                )
            return result

        try:
            return await run_blocking(
                "releasing a rate-limit reservation", release_sync
            )
        except Exception as error:
            raise RateLimitStateError(
                f"Unable to release reservation '{reservation.reservation_id}': {error}"
            ) from error

    async def set_cooldown(
        self,
        *,
        bucket: str,
        deadline: object,
    ) -> None:
        """Persist a UTC cooldown deadline."""
        if not isinstance(deadline, datetime) or deadline.utcoffset() is None:
            raise RateLimitStateError("Cooldown deadline must be timezone-aware")
        key = f"eve-link:rate-limit:cooldown:{bucket}"
        deadline = deadline.astimezone(UTC)

        def persist_cooldown() -> None:
            completed = False
            missing = object()
            with self._cache.transact():
                current = self._cache.get(key, missing)
                if current is not missing:
                    existing = _validated_cooldown(current, bucket=bucket)
                    if existing >= deadline:
                        completed = True
                if not completed:
                    seconds = (deadline - datetime.now(UTC)).total_seconds()
                    if seconds > 0:
                        self._cache.set(key, deadline.isoformat(), expire=seconds)
                    completed = True
            if not completed:
                raise RateLimitStateError(
                    f"Cooldown transaction did not complete for '{bucket}'"
                )

        try:
            await run_blocking("writing a rate-limit cooldown", persist_cooldown)
        except RateLimitStateError:
            raise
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
        missing = object()
        try:
            value = await run_blocking(
                "reading a rate-limit cooldown", self._cache.get, key, missing
            )
        except Exception as error:
            raise RateLimitStateError(
                f"Unable to read cooldown for '{bucket}': {error}"
            ) from error
        if value is missing:
            return None
        deadline = _validated_cooldown(value, bucket=bucket)
        remaining = deadline - datetime.now(UTC)
        return remaining if remaining > timedelta(0) else None

    async def close(self) -> None:
        """Close the persistent state handle."""
        await run_blocking("closing rate-limit state", self._cache.close)
