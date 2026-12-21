"""Progress snapshots for rewrite jobs."""

from typing import Literal

import msgspec


class ProgressSnapshot(msgspec.Struct, kw_only=True, frozen=True):
    """Current state, counts, and elapsed seconds from a monotonic clock.

    Failed, cancelled, and cache-hit counts are subsets of completed. Elapsed
    time stops advancing when the job terminates. Total is the size at
    submission for sized inputs, one for a single request, or None for streams
    and unsized iterables until input is exhausted.
    """

    state: Literal["running", "completed", "cancelled", "failed"] = "running"
    total: int | None = None
    accepted: int = 0
    completed: int = 0
    cache_hits: int = 0
    failed: int = 0
    cancelled: int = 0
    elapsed_seconds: float = 0.0
    rate_limit_420_count: int = 0
    rate_limit_429_count: int = 0
    cumulative_rate_limit_wait_seconds: float = 0.0
