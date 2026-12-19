"""Progress snapshots for rewrite jobs."""

import msgspec


class ProgressSnapshot(msgspec.Struct, kw_only=True, frozen=True):
    """Current batch progress counts."""

    accepted: int = 0
    completed: int = 0
    cancelled: int = 0
