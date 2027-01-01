"""Persistent, protocol-oriented ESI rate-limit state."""

import math
import uuid
from dataclasses import dataclass
from datetime import timedelta
from pathlib import Path
from typing import cast

from diskcache_oxide import Cache
from whenever import Instant

from pfmsoft.eve_link._timestamps import as_instant
from pfmsoft.eve_link.blocking import run_blocking
from pfmsoft.eve_link.errors import EveLinkError
from pfmsoft.eve_link.protocols import RateLimitReconciliation

GLOBAL_ERROR_LIMIT_BUCKET = "esi:global:error-limit"


class RateLimitStateError(EveLinkError):
    """Report unavailable or invalid persistent rate-limit state."""


class RateLimitOperationError(RateLimitStateError):
    """Report a rate-limit operation failure with any received HTTP status."""

    def __init__(self, message: str, *, http_status: int | None = None) -> None:
        """Retain the status when reservation cleanup follows a response."""
        super().__init__(message)
        self.http_status = http_status


class RateLimitCapacityError(RateLimitStateError):
    """Report temporary bucket exhaustion with its next known opportunity."""

    def __init__(self, message: str, *, available_at: object) -> None:
        """Retain the earliest UTC deadline that may release capacity."""
        super().__init__(message)
        try:
            available_at_instant = as_instant(available_at)
        except (TypeError, ValueError) as error:
            raise RateLimitStateError(
                "Rate-limit availability deadline must identify an instant"
            ) from error
        self.available_at: Instant = available_at_instant


@dataclass(frozen=True, slots=True, kw_only=True)
class RateLimitReservation:
    """One restart-safe request reservation."""

    reservation_id: str
    bucket: str
    cost: int
    admitted_at: Instant
    deadline: Instant


def _format_timestamp(value: object) -> str:
    return as_instant(value).format_iso()


def _validated_cooldown(value: object, *, bucket: str) -> Instant:
    if not isinstance(value, str):
        raise RateLimitStateError(f"Invalid cooldown deadline for '{bucket}'")
    try:
        deadline = Instant.parse_iso(value)
    except ValueError as error:
        raise RateLimitStateError(
            f"Invalid cooldown deadline for '{bucket}'"
        ) from error
    return deadline


def _validated_instant(value: object, *, label: str) -> Instant:
    if not isinstance(value, str):
        raise RateLimitStateError(f"Invalid {label}")
    try:
        return Instant.parse_iso(value)
    except ValueError as error:
        raise RateLimitStateError(f"Invalid {label}") from error


def _validated_ledger(value: object, *, bucket: str) -> dict[str, tuple[str, int]]:
    if not isinstance(value, dict):
        raise RateLimitStateError(f"Invalid reservation ledger for '{bucket}'")
    reservations: dict[str, tuple[str, int]] = {}
    for key, record in cast(dict[object, object], value).items():
        if not isinstance(key, str):
            raise RateLimitStateError(f"Invalid reservation ledger for '{bucket}'")
        if isinstance(record, str):
            deadline, cost = record, 1
        elif isinstance(record, (list, tuple)):
            record_items = cast(list[object] | tuple[object, ...], record)
            if (
                len(record_items) != 2
                or not isinstance(record_items[0], str)
                or type(record_items[1]) is not int
                or record_items[1] <= 0
            ):
                raise RateLimitStateError(f"Invalid reservation ledger for '{bucket}'")
            deadline = record_items[0]
            cost = record_items[1]
        else:
            raise RateLimitStateError(f"Invalid reservation ledger for '{bucket}'")
        _validated_instant(deadline, label=f"reservation ledger for '{bucket}'")
        reservations[key] = (deadline, cost)
    return reservations


def _validated_usage(value: object, *, bucket: str) -> list[tuple[str, int]]:
    if not isinstance(value, (list, tuple)):
        raise RateLimitStateError(f"Invalid usage ledger for '{bucket}'")
    usage: list[tuple[str, int]] = []
    for item in cast(list[object] | tuple[object, ...], value):
        if not isinstance(item, (list, tuple)):
            raise RateLimitStateError(f"Invalid usage ledger for '{bucket}'")
        item_values = cast(list[object] | tuple[object, ...], item)
        if (
            len(item_values) != 2
            or not isinstance(item_values[0], str)
            or type(item_values[1]) is not int
            or item_values[1] <= 0
        ):
            raise RateLimitStateError(f"Invalid usage ledger for '{bucket}'")
        timestamp = item_values[0]
        cost = item_values[1]
        _validated_instant(timestamp, label=f"usage ledger for '{bucket}'")
        usage.append((timestamp, cost))
    return usage


def _validated_policy_record(value: object, *, bucket: str) -> tuple[int, float]:
    if not isinstance(value, (list, tuple)):
        raise RateLimitStateError(f"Invalid bucket limit for '{bucket}'")
    values = cast(list[object] | tuple[object, ...], value)
    if (
        len(values) != 2
        or type(values[0]) is not int
        or type(values[1]) not in (int, float)
    ):
        raise RateLimitStateError(f"Invalid bucket limit for '{bucket}'")
    max_tokens = values[0]
    window = cast(int | float, values[1])
    if max_tokens <= 0 or not math.isfinite(window) or window <= 0:
        raise RateLimitStateError(f"Invalid bucket limit for '{bucket}'")
    return max_tokens, float(window)


def _validated_policies(value: object, *, bucket: str) -> tuple[tuple[int, float], ...]:
    if not isinstance(value, (list, tuple)):
        raise RateLimitStateError(f"Invalid bucket limit for '{bucket}'")
    values = cast(list[object] | tuple[object, ...], value)
    if len(values) == 2 and type(values[0]) is int:
        return (_validated_policy_record(values, bucket=bucket),)
    if not values:
        raise RateLimitStateError(f"Invalid bucket limit for '{bucket}'")
    return tuple(
        dict.fromkeys(_validated_policy_record(item, bucket=bucket) for item in values)
    )


def _validated_policy(value: object, *, bucket: str) -> tuple[int, float]:
    policies = _validated_policies(value, bucket=bucket)
    return (
        min(max_tokens for max_tokens, _ in policies),
        max(window for _, window in policies),
    )


def _validated_remaining(value: object, *, bucket: str) -> tuple[Instant, int]:
    if not isinstance(value, (list, tuple)):
        raise RateLimitStateError(f"Invalid remaining observation for '{bucket}'")
    values = cast(list[object] | tuple[object, ...], value)
    if (
        len(values) != 2
        or not isinstance(values[0], str)
        or type(values[1]) is not int
        or values[1] < 0
    ):
        raise RateLimitStateError(f"Invalid remaining observation for '{bucket}'")
    observed_at = _validated_instant(
        values[0], label=f"remaining observation for '{bucket}'"
    )
    return observed_at, values[1]


def _store_expiry(
    *,
    reservations: dict[str, tuple[str, int]],
    usage: list[tuple[str, int]],
    window_seconds: float | None,
) -> float:
    deadlines = [
        _validated_instant(deadline, label="reservation deadline")
        for deadline, _ in reservations.values()
    ]
    if window_seconds is not None:
        deadlines.extend(
            _validated_instant(timestamp, label="usage timestamp").add(
                seconds=window_seconds
            )
            for timestamp, _ in usage
        )
    if not deadlines:
        return 0.0
    return max(
        0.001,
        (
            max(deadlines).timestamp(unit="nanosecond")
            - Instant.now().timestamp(unit="nanosecond")
        )
        / 1_000_000_000,
    )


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
        try:
            Instant.now().add(seconds=attempt_timeout.total_seconds())
        except (OverflowError, ValueError) as error:
            raise RateLimitStateError("Attempt timeout is out of range") from error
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

    async def configure_bucket(
        self,
        *,
        bucket: str,
        max_tokens: object,
        window: object,
    ) -> None:
        """Publish a schema or response-observed bucket limit."""
        if type(max_tokens) is not int or max_tokens <= 0:
            raise RateLimitStateError("Invalid bucket limit: max_tokens")
        if not isinstance(window, timedelta) or window <= timedelta(0):
            raise RateLimitStateError("Invalid bucket limit: window")
        typed_max_tokens = max_tokens
        typed_window = window
        window_seconds = typed_window.total_seconds()
        if not math.isfinite(window_seconds):
            raise RateLimitStateError("Invalid bucket limit: window")
        key = f"eve-link:rate-limit:policy:{bucket}"

        def configure_sync() -> None:
            with self._cache.transact():
                missing = object()
                current = self._cache.get(key, missing)
                if current is not missing:
                    policies = _validated_policies(current, bucket=bucket)
                    if (typed_max_tokens, window_seconds) in policies:
                        return
                    if any(
                        known_max <= typed_max_tokens and known_window >= window_seconds
                        for known_max, known_window in policies
                    ):
                        return
                    retained = tuple(
                        (known_max, known_window)
                        for known_max, known_window in policies
                        if not (
                            typed_max_tokens <= known_max
                            and window_seconds >= known_window
                        )
                    )
                    self._cache.set(
                        key, (*retained, (typed_max_tokens, window_seconds))
                    )
                else:
                    self._cache.set(key, (typed_max_tokens, window_seconds))

        try:
            await run_blocking("configuring rate-limit bucket", configure_sync)
        except RateLimitStateError:
            raise
        except Exception as error:
            raise RateLimitStateError(
                f"Unable to configure rate-limit bucket '{bucket}': {error}"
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
            policy_key = f"eve-link:rate-limit:policy:{bucket}"
            usage_key = f"eve-link:rate-limit:usage:{bucket}"
            remaining_key = f"eve-link:rate-limit:remaining:{bucket}"
            deadline: Instant | None = None
            with self._cache.transact():
                now = Instant.now()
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
                candidate_deadline = now.add(
                    seconds=self._attempt_timeout.total_seconds()
                )
                policy_value = self._cache.get(policy_key, None)
                policy = (
                    None
                    if policy_value is None
                    else _validated_policy(policy_value, bucket=bucket)
                )
                reservations = _validated_ledger(
                    self._cache.get(ledger_key, {}), bucket=bucket
                )
                reservations = {
                    key: value
                    for key, value in reservations.items()
                    if _validated_instant(
                        value[0], label=f"reservation ledger for '{bucket}'"
                    )
                    > now
                }
                usage = _validated_usage(self._cache.get(usage_key, []), bucket=bucket)
                if policy is not None:
                    max_tokens, window_seconds = policy
                    usage = [
                        item
                        for item in usage
                        if (
                            _validated_instant(
                                item[0], label=f"usage ledger for '{bucket}'"
                            ).add(seconds=window_seconds)
                            > now
                        )
                    ]
                    usable = math.floor(max_tokens * 0.95)
                    if usable <= 0 or cost > usable:
                        raise RateLimitStateError(
                            f"Reservation cost {cost} exceeds usable capacity "
                            f"{usable} for '{bucket}'"
                        )
                    consumed = sum(item[1] for item in usage) + sum(
                        item[1] for item in reservations.values()
                    )
                    observation_value = self._cache.get(remaining_key, None)
                    observation = (
                        None
                        if observation_value is None
                        else _validated_remaining(observation_value, bucket=bucket)
                    )
                    observation_limit = usable
                    observation_since = None
                    if observation is not None:
                        observation_since, remaining = observation
                        if observation_since.add(seconds=window_seconds) <= now:
                            observation = None
                            self._cache.delete(remaining_key)
                        else:
                            later_usage = sum(
                                item[1]
                                for item in usage
                                if _validated_instant(
                                    item[0],
                                    label=f"usage ledger for '{bucket}'",
                                )
                                >= observation_since
                            )
                            observation_limit = max(
                                0,
                                remaining
                                - later_usage
                                - sum(item[1] for item in reservations.values()),
                            )
                    if consumed + cost > usable or cost > observation_limit:
                        candidates = [
                            _validated_instant(
                                item[0], label=f"usage ledger for '{bucket}'"
                            ).add(seconds=window_seconds)
                            for item in usage
                        ]
                        candidates.extend(
                            _validated_instant(
                                item[0],
                                label=f"reservation ledger for '{bucket}'",
                            )
                            for item in reservations.values()
                        )
                        if observation_since is not None and observation is not None:
                            candidates.append(
                                observation_since.add(seconds=window_seconds)
                            )
                        available_at = min(candidates) if candidates else now
                        raise RateLimitCapacityError(
                            f"Rate-limit capacity unavailable for '{bucket}'",
                            available_at=max(now, available_at),
                        )
                    retained_deadline = candidate_deadline.add(
                        seconds=window_seconds + 5
                    )
                else:
                    retained_deadline = candidate_deadline
                reservations[reservation_id] = (
                    _format_timestamp(retained_deadline),
                    cost,
                )
                expiry = _store_expiry(
                    reservations=reservations,
                    usage=[],
                    window_seconds=None,
                )
                self._cache.set(
                    ledger_key,
                    reservations,
                    expire=expiry,
                )
                if usage:
                    window_seconds = (
                        policy[1]
                        if policy is not None
                        else max(self._attempt_timeout.total_seconds(), 1.0)
                    )
                    self._cache.set(
                        usage_key,
                        usage,
                        expire=_store_expiry(
                            reservations={},
                            usage=usage,
                            window_seconds=window_seconds,
                        ),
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
                admitted_at=deadline.subtract(
                    seconds=self._attempt_timeout.total_seconds()
                ),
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

    async def reserve_many(
        self,
        *,
        buckets: tuple[str, ...],
        cost: int,
    ) -> tuple[RateLimitReservation, ...]:
        """Atomically reserve the same cost against every distinct bucket."""
        unique_buckets = tuple(dict.fromkeys(buckets))
        if not unique_buckets or any(not bucket.strip() for bucket in unique_buckets):
            raise RateLimitStateError("Rate-limit bucket list must be nonempty")
        if type(cost) is not int or cost <= 0:
            raise RateLimitStateError(
                "Rate-limit reservation cost must be a positive integer"
            )

        def reserve_sync() -> tuple[RateLimitReservation, ...]:
            with self._cache.transact():
                now = Instant.now()
                candidate_deadline = now.add(
                    seconds=self._attempt_timeout.total_seconds()
                )
                missing = object()
                global_value = self._cache.get(
                    f"eve-link:rate-limit:cooldown:{GLOBAL_ERROR_LIMIT_BUCKET}",
                    missing,
                )
                if (
                    global_value is not missing
                    and _validated_cooldown(
                        global_value, bucket=GLOBAL_ERROR_LIMIT_BUCKET
                    )
                    > now
                ):
                    raise RateLimitStateError(
                        f"Rate-limit cooldown active for '{GLOBAL_ERROR_LIMIT_BUCKET}'"
                    )
                reservations: list[RateLimitReservation] = []
                for bucket in unique_buckets:
                    cooldown_value = self._cache.get(
                        f"eve-link:rate-limit:cooldown:{bucket}", missing
                    )
                    if (
                        cooldown_value is not missing
                        and _validated_cooldown(cooldown_value, bucket=bucket) > now
                    ):
                        raise RateLimitStateError(
                            f"Rate-limit cooldown active for '{bucket}'"
                        )
                    ledger_key = f"eve-link:rate-limit:ledger:{bucket}"
                    policy_value = self._cache.get(
                        f"eve-link:rate-limit:policy:{bucket}", None
                    )
                    policy = (
                        None
                        if policy_value is None
                        else _validated_policy(policy_value, bucket=bucket)
                    )
                    ledger = {
                        key: value
                        for key, value in _validated_ledger(
                            self._cache.get(ledger_key, {}), bucket=bucket
                        ).items()
                        if _validated_instant(
                            value[0], label=f"reservation ledger for '{bucket}'"
                        )
                        > now
                    }
                    usage = _validated_usage(
                        self._cache.get(f"eve-link:rate-limit:usage:{bucket}", []),
                        bucket=bucket,
                    )
                    retained_deadline = candidate_deadline
                    if policy is not None:
                        max_tokens, window_seconds = policy
                        usage = [
                            item
                            for item in usage
                            if _validated_instant(
                                item[0], label=f"usage ledger for '{bucket}'"
                            ).add(seconds=window_seconds)
                            > now
                        ]
                        usable = math.floor(max_tokens * 0.95)
                        if usable <= 0 or cost > usable:
                            raise RateLimitStateError(
                                f"Reservation cost {cost} exceeds usable capacity "
                                f"{usable} for '{bucket}'"
                            )
                        consumed = sum(item[1] for item in usage) + sum(
                            item[1] for item in ledger.values()
                        )
                        observation = self._cache.get(
                            f"eve-link:rate-limit:remaining:{bucket}", None
                        )
                        observation_limit = usable
                        if observation is not None:
                            observed_at, remaining = _validated_remaining(
                                observation, bucket=bucket
                            )
                            if observed_at.add(seconds=window_seconds) <= now:
                                self._cache.delete(
                                    f"eve-link:rate-limit:remaining:{bucket}"
                                )
                            else:
                                observation_limit = max(
                                    0,
                                    remaining
                                    - sum(
                                        item[1]
                                        for item in usage
                                        if _validated_instant(
                                            item[0],
                                            label=f"usage ledger for '{bucket}'",
                                        )
                                        >= observed_at
                                    )
                                    - sum(item[1] for item in ledger.values()),
                                )
                        if consumed + cost > usable or cost > observation_limit:
                            available = min(
                                [
                                    _validated_instant(
                                        item[0],
                                        label=f"usage ledger for '{bucket}'",
                                    ).add(seconds=window_seconds)
                                    for item in usage
                                ]
                                + [
                                    _validated_instant(
                                        item[0],
                                        label=f"reservation ledger for '{bucket}'",
                                    )
                                    for item in ledger.values()
                                ],
                                default=now,
                            )
                            raise RateLimitCapacityError(
                                f"Rate-limit capacity unavailable for '{bucket}'",
                                available_at=max(now, available),
                            )
                        retained_deadline = candidate_deadline.add(
                            seconds=window_seconds + 5
                        )
                    reservation_id = str(uuid.uuid4())
                    ledger[reservation_id] = (
                        _format_timestamp(retained_deadline),
                        cost,
                    )
                    self._cache.set(
                        ledger_key,
                        ledger,
                        expire=_store_expiry(
                            reservations=ledger,
                            usage=[],
                            window_seconds=None,
                        ),
                    )
                    reservations.append(
                        RateLimitReservation(
                            reservation_id=reservation_id,
                            bucket=bucket,
                            cost=cost,
                            admitted_at=now,
                            deadline=candidate_deadline,
                        )
                    )
                return tuple(reservations)
            raise RuntimeError("Rate-limit reservation transaction did not complete")

        try:
            return await run_blocking("reserving rate-limit capacity", reserve_sync)
        except RateLimitStateError:
            raise
        except Exception as error:
            raise RateLimitStateError(
                f"Unable to reserve rate-limit buckets {unique_buckets}: {error}"
            ) from error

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
        """Release one reservation and reconcile its reported token use."""
        if not isinstance(reservation, RateLimitReservation):
            raise RateLimitStateError("Invalid rate-limit reservation")
        typed_reservation = reservation
        if used is None:
            used = reservation.cost
        if type(used) is not int or used < 0:
            raise RateLimitStateError("Rate-limit usage cost must be nonnegative")
        if remaining is not None and (type(remaining) is not int or remaining < 0):
            raise RateLimitStateError(
                "Rate-limit remaining capacity must be a nonnegative integer"
            )
        policy_args = (target_bucket, max_tokens, window)
        if any(value is not None for value in policy_args) and not all(
            value is not None for value in policy_args
        ):
            raise RateLimitStateError("Incomplete learned rate-limit policy")
        if target_bucket is not None and (
            not target_bucket.strip()
            or type(max_tokens) is not int
            or max_tokens <= 0
            or not isinstance(window, timedelta)
            or window <= timedelta(0)
        ):
            raise RateLimitStateError("Invalid learned rate-limit policy")
        learned_max_tokens = (
            cast(int, max_tokens) if target_bucket is not None else None
        )
        learned_window = (
            cast(timedelta, window).total_seconds()
            if target_bucket is not None
            else None
        )
        target = (
            target_bucket if target_bucket is not None else typed_reservation.bucket
        )

        def release_sync() -> bool:
            ledger_key = f"eve-link:rate-limit:ledger:{typed_reservation.bucket}"
            result: bool | None = None
            with self._cache.transact():
                ledger = _validated_ledger(
                    self._cache.get(ledger_key, {}),
                    bucket=typed_reservation.bucket,
                )
                present = typed_reservation.reservation_id in ledger
                if present:
                    del ledger[typed_reservation.reservation_id]
                    now = Instant.now()
                    live = {
                        key: value
                        for key, value in ledger.items()
                        if _validated_instant(
                            value[0],
                            label=(
                                f"reservation ledger for '{typed_reservation.bucket}'"
                            ),
                        )
                        > now
                    }
                    usage_key = f"eve-link:rate-limit:usage:{target}"
                    usage = _validated_usage(
                        self._cache.get(usage_key, []), bucket=target
                    )
                    policy_key = f"eve-link:rate-limit:policy:{target}"
                    if target_bucket is not None and learned_max_tokens is not None:
                        assert learned_window is not None
                        effective_max_tokens = learned_max_tokens
                        effective_window = learned_window
                        existing_policy = self._cache.get(policy_key, None)
                        if existing_policy is not None:
                            existing_max, existing_window = _validated_policy(
                                existing_policy, bucket=target
                            )
                            if (
                                existing_max <= effective_max_tokens
                                and existing_window >= effective_window
                            ):
                                effective_max_tokens = existing_max
                                effective_window = existing_window
                            elif not (
                                effective_max_tokens <= existing_max
                                and effective_window >= existing_window
                            ):
                                raise RateLimitStateError(
                                    f"Conflicting bucket limit for '{target}'"
                                )
                        self._cache.set(
                            policy_key, (effective_max_tokens, effective_window)
                        )
                        self._cache.set(
                            f"eve-link:rate-limit:route:{reservation.bucket}",
                            (target, effective_max_tokens, effective_window),
                        )
                    policy_value = self._cache.get(policy_key, None)
                    window_seconds = (
                        None
                        if policy_value is None
                        else _validated_policy(policy_value, bucket=target)[1]
                    )
                    if remaining is not None:
                        if window_seconds is None:
                            raise RateLimitStateError(
                                f"No bucket limit for remaining observation '{target}'"
                            )
                        self._cache.set(
                            f"eve-link:rate-limit:remaining:{target}",
                            (_format_timestamp(now), remaining),
                            expire=window_seconds,
                        )
                    if window_seconds is not None:
                        usage = [
                            item
                            for item in usage
                            if (
                                _validated_instant(
                                    item[0],
                                    label=f"usage ledger for '{target}'",
                                ).add(seconds=window_seconds)
                                > now
                            )
                        ]
                        if used:
                            usage.append(
                                (_format_timestamp(reservation.admitted_at), used)
                            )
                        self._cache.set(
                            usage_key,
                            usage,
                            expire=_store_expiry(
                                reservations={},
                                usage=usage,
                                window_seconds=window_seconds,
                            ),
                        )
                    if live:
                        self._cache.set(
                            ledger_key,
                            live,
                            expire=_store_expiry(
                                reservations=live,
                                usage=[],
                                window_seconds=None,
                            ),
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

    async def release_many(
        self,
        reconciliations: tuple[RateLimitReconciliation, ...],
    ) -> bool:
        """Atomically reconcile every reservation or roll all changes back."""
        if not reconciliations:
            raise RateLimitStateError("No rate-limit reconciliations supplied")

        def release_sync() -> bool:
            with self._cache.transact():
                for reconciliation in reconciliations:
                    reservation = reconciliation.reservation
                    if not isinstance(reservation, RateLimitReservation):
                        raise RateLimitStateError("Invalid rate-limit reservation")
                    used = reconciliation.used
                    if type(used) is not int or used < 0:
                        raise RateLimitStateError(
                            "Rate-limit usage cost must be nonnegative"
                        )
                    remaining = reconciliation.remaining
                    if remaining is not None and (
                        type(remaining) is not int or remaining < 0
                    ):
                        raise RateLimitStateError(
                            "Rate-limit remaining capacity must be a nonnegative integer"
                        )
                    target_bucket = reconciliation.target_bucket
                    max_tokens = reconciliation.max_tokens
                    window = reconciliation.window
                    policy_args = (target_bucket, max_tokens, window)
                    if any(value is not None for value in policy_args) and not all(
                        value is not None for value in policy_args
                    ):
                        raise RateLimitStateError(
                            "Incomplete learned rate-limit policy"
                        )
                    if target_bucket is not None and (
                        not target_bucket.strip()
                        or type(max_tokens) is not int
                        or max_tokens <= 0
                        or not isinstance(window, timedelta)
                        or window <= timedelta(0)
                    ):
                        raise RateLimitStateError("Invalid learned rate-limit policy")
                    learned_max_tokens = (
                        cast(int, max_tokens) if target_bucket is not None else None
                    )
                    learned_window = (
                        cast(timedelta, window).total_seconds()
                        if target_bucket is not None
                        else None
                    )
                    target = (
                        target_bucket
                        if target_bucket is not None
                        else reservation.bucket
                    )
                    ledger_key = f"eve-link:rate-limit:ledger:{reservation.bucket}"
                    ledger = _validated_ledger(
                        self._cache.get(ledger_key, {}),
                        bucket=reservation.bucket,
                    )
                    if reservation.reservation_id not in ledger:
                        raise RateLimitStateError(
                            "Rate-limit reservation was missing during release"
                        )
                    del ledger[reservation.reservation_id]
                    now = Instant.now()
                    live = {
                        key: value
                        for key, value in ledger.items()
                        if _validated_instant(
                            value[0],
                            label=f"reservation ledger for '{reservation.bucket}'",
                        )
                        > now
                    }
                    usage_key = f"eve-link:rate-limit:usage:{target}"
                    usage = _validated_usage(
                        self._cache.get(usage_key, []), bucket=target
                    )
                    policy_key = f"eve-link:rate-limit:policy:{target}"
                    if target_bucket is not None and learned_max_tokens is not None:
                        assert learned_window is not None
                        effective_max_tokens = learned_max_tokens
                        effective_window = learned_window
                        existing_policy = self._cache.get(policy_key, None)
                        if existing_policy is not None:
                            existing_max, existing_window = _validated_policy(
                                existing_policy, bucket=target
                            )
                            if (
                                existing_max <= effective_max_tokens
                                and existing_window >= effective_window
                            ):
                                effective_max_tokens = existing_max
                                effective_window = existing_window
                            elif not (
                                effective_max_tokens <= existing_max
                                and effective_window >= existing_window
                            ):
                                raise RateLimitStateError(
                                    f"Conflicting bucket limit for '{target}'"
                                )
                        self._cache.set(
                            policy_key,
                            (effective_max_tokens, effective_window),
                        )
                        self._cache.set(
                            f"eve-link:rate-limit:route:{reservation.bucket}",
                            (target, effective_max_tokens, effective_window),
                        )
                    policy_value = self._cache.get(policy_key, None)
                    window_seconds = (
                        None
                        if policy_value is None
                        else _validated_policy(policy_value, bucket=target)[1]
                    )
                    if remaining is not None:
                        if window_seconds is None:
                            raise RateLimitStateError(
                                f"No bucket limit for remaining observation '{target}'"
                            )
                        self._cache.set(
                            f"eve-link:rate-limit:remaining:{target}",
                            (_format_timestamp(now), remaining),
                            expire=window_seconds,
                        )
                    if window_seconds is not None:
                        usage = [
                            item
                            for item in usage
                            if (
                                _validated_instant(
                                    item[0],
                                    label=f"usage ledger for '{target}'",
                                ).add(seconds=window_seconds)
                                > now
                            )
                        ]
                        if used:
                            usage.append(
                                (_format_timestamp(reservation.admitted_at), used)
                            )
                        self._cache.set(
                            usage_key,
                            usage,
                            expire=_store_expiry(
                                reservations={},
                                usage=usage,
                                window_seconds=window_seconds,
                            ),
                        )
                    if live:
                        self._cache.set(
                            ledger_key,
                            live,
                            expire=_store_expiry(
                                reservations=live,
                                usage=[],
                                window_seconds=None,
                            ),
                        )
                    else:
                        self._cache.delete(ledger_key)
            return True

        try:
            return await run_blocking("releasing rate-limit reservations", release_sync)
        except Exception as error:
            raise RateLimitStateError(
                f"Unable to release rate-limit reservations: {error}"
            ) from error

    async def resolve_bucket(self, route_bucket: str) -> tuple[str, int, float] | None:
        """Return a response-learned group policy for a route bucket."""
        key = f"eve-link:rate-limit:route:{route_bucket}"
        try:
            value = await run_blocking(
                "reading a learned rate-limit route", self._cache.get, key, None
            )
        except Exception as error:
            raise RateLimitStateError(
                f"Unable to resolve rate-limit route '{route_bucket}': {error}"
            ) from error
        if value is None:
            return None
        if not isinstance(value, (list, tuple)):
            raise RateLimitStateError(
                f"Invalid learned rate-limit route '{route_bucket}'"
            )
        values = cast(list[object] | tuple[object, ...], value)
        if (
            len(values) != 3
            or not isinstance(values[0], str)
            or type(values[1]) is not int
            or type(values[2]) not in (int, float)
        ):
            raise RateLimitStateError(
                f"Invalid learned rate-limit route '{route_bucket}'"
            )
        max_tokens = values[1]
        window = cast(int | float, values[2])
        if max_tokens <= 0 or not math.isfinite(window) or window <= 0:
            raise RateLimitStateError(
                f"Invalid learned rate-limit route '{route_bucket}'"
            )
        return values[0], max_tokens, float(window)

    async def confirm_bucket(
        self,
        *,
        route_bucket: str,
        target_bucket: str,
        max_tokens: int,
        window: object,
    ) -> None:
        """Replace a route's stale assignment after schema/response agreement."""
        if type(max_tokens) is not int or max_tokens <= 0:
            raise RateLimitStateError("Invalid confirmed bucket limit")
        if not isinstance(window, timedelta) or window <= timedelta(0):
            raise RateLimitStateError("Invalid confirmed bucket window")
        window_seconds = window.total_seconds()
        await self.configure_bucket(
            bucket=target_bucket,
            max_tokens=max_tokens,
            window=window,
        )

        def confirm_sync() -> None:
            with self._cache.transact():
                self._cache.set(
                    f"eve-link:rate-limit:route:{route_bucket}",
                    (target_bucket, max_tokens, window_seconds),
                )

        try:
            await run_blocking("confirming rate-limit route", confirm_sync)
        except Exception as error:
            raise RateLimitStateError(
                f"Unable to confirm rate-limit route '{route_bucket}': {error}"
            ) from error

    async def set_cooldown(
        self,
        *,
        bucket: str,
        deadline: object,
    ) -> None:
        """Persist a timezone-aware deadline as a canonical UTC ISO string."""
        try:
            deadline_instant = as_instant(deadline)
        except (TypeError, ValueError) as error:
            raise RateLimitStateError(
                "Cooldown deadline must be an aware datetime, Instant, or "
                "offset ISO 8601 string"
            ) from error
        key = f"eve-link:rate-limit:cooldown:{bucket}"
        deadline_string = deadline_instant.format_iso()

        def persist_cooldown() -> None:
            completed = False
            missing = object()
            with self._cache.transact():
                current = self._cache.get(key, missing)
                if current is not missing:
                    existing = _validated_cooldown(current, bucket=bucket)
                    if existing >= deadline_instant:
                        completed = True
                if not completed:
                    seconds = (
                        deadline_instant.timestamp(unit="nanosecond")
                        - Instant.now().timestamp(unit="nanosecond")
                    ) / 1_000_000_000
                    if seconds > 0:
                        self._cache.set(key, deadline_string, expire=seconds)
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
        remaining_ns = deadline.timestamp(unit="nanosecond") - Instant.now().timestamp(
            unit="nanosecond"
        )
        return (
            timedelta(microseconds=(remaining_ns + 999) // 1_000)
            if remaining_ns > 0
            else None
        )

    async def close(self) -> None:
        """Close the persistent state handle."""
        await run_blocking("closing rate-limit state", self._cache.close)
