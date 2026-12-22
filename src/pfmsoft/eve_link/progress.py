"""Progress snapshots for EveLink jobs."""

from typing import Literal

import msgspec


class ProgressSnapshot(msgspec.Struct, kw_only=True, frozen=True):
    """Current state, counts, and elapsed seconds from a monotonic clock.

    Failed, cancelled, and cache-hit counts are subsets of completed. Elapsed
    time stops advancing when the job terminates. Total is the size at
    submission for sized inputs, one for a single request, or None for streams
    and unsized iterables until input is exhausted.

    Page counts cover discovered collections using a progress-capable pagination
    backend. Completed collections remain included; a consistency restart
    replaces the affected collection's counts. Retries and verification fetches
    are not counted as pages, and cached collections are not included.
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
    pages_total: int = 0
    pages_completed: int = 0
    paged_collections: int = 0
    pages_verifying: int = 0
    page_retries: int = 0
    page_restarts: int = 0


class PageProgress(msgspec.Struct, kw_only=True, frozen=True):
    """Current page counts and phase of one paginated collection attempt."""

    total: int
    completed: int
    phase: Literal["collecting", "verifying", "restarting"]
