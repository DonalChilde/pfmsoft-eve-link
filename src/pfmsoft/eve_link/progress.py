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

    Attributes:
        state: Job lifecycle state, not the success status of every request.
        total: Known logical request count, or None while an unsized input is open.
        accepted: Input records accepted for processing.
        completed: Logical requests with completed outcomes.
        cache_hits: Completed requests served by fresh cached responses.
        failed: Completed failed or invalid requests.
        cancelled: Completed requests reported as cancelled.
        elapsed_seconds: Time since job submission, frozen on termination.
        network_requests_completed: Finished transport attempts attributed to this
            job, including failed or cancelled sends, page retries, and verification
            fetches. Excludes cache hits, pre-send failures, schema discovery,
            authentication calls, and sends hidden inside unmanaged custom paginators.
        rate_limit_420_count: Execution results ending in HTTP 420 failure.
        rate_limit_429_count: Execution results ending in HTTP 429 failure.
        cumulative_rate_limit_wait_seconds: Sum of recorded rate-limit waits;
            concurrent waits can overlap.
        pages_total: Sum of currently advertised page counts.
        pages_completed: Pages collected in the current collection attempts.
        paged_collections: Number of discovered progress-capable collections.
        pages_verifying: Collections currently verifying page 1 metadata.
        page_retries: Additional transport attempts for individual pages.
        page_restarts: Collection restarts caused by consistency changes.
    """

    state: Literal["running", "completed", "cancelled", "failed"] = "running"
    total: int | None = None
    accepted: int = 0
    completed: int = 0
    cache_hits: int = 0
    failed: int = 0
    cancelled: int = 0
    elapsed_seconds: float = 0.0
    network_requests_completed: int = 0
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
