"""Progress snapshots for rewrite jobs."""

from typing import Literal

import msgspec


class ProgressSnapshot(msgspec.Struct, kw_only=True, frozen=True):
    """Current job state and counts; completed includes cancelled requests."""

    state: Literal["running", "completed", "cancelled", "failed"] = "running"
    accepted: int = 0
    completed: int = 0
    cancelled: int = 0
    rate_limit_420_count: int = 0
    rate_limit_429_count: int = 0
    cumulative_rate_limit_wait_seconds: float = 0.0
