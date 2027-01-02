"""Generated response models for Routes."""

import msgspec


class PostRouteResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostRoute."""

    route: list[int]


__all__ = [
    "PostRouteResponse",
]
