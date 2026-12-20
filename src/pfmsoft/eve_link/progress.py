"""Progress snapshots for rewrite jobs."""

from typing import Literal

import msgspec


class ProgressSnapshot(msgspec.Struct, kw_only=True, frozen=True):
    """Current state and counts; failed and cancelled are subsets of completed."""

    state: Literal["running", "completed", "cancelled", "failed"] = "running"
    accepted: int = 0
    completed: int = 0
    failed: int = 0
    cancelled: int = 0
    rate_limit_420_count: int = 0
    rate_limit_429_count: int = 0
    cumulative_rate_limit_wait_seconds: float = 0.0
