"""Generated response models for Status."""

import msgspec


class GetStatusResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetStatus."""

    players: int
    server_version: str
    start_time: str
    vip: bool


__all__ = [
    "GetStatusResponse",
]
