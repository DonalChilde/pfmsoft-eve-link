"""Generated response models for Incursions."""

from typing import Literal

import msgspec

type GetIncursionsResponseItemStateEnum = Literal[
    "withdrawing", "mobilizing", "established"
]


class GetIncursionsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetIncursions."""

    constellation_id: int
    faction_id: int
    has_boss: bool
    infested_solar_systems: list[int]
    influence: float
    staging_solar_system_id: int
    state: GetIncursionsResponseItemStateEnum
    type: str


type GetIncursionsResponse = list[GetIncursionsResponseItem]

__all__ = [
    "GetIncursionsResponse",
    "GetIncursionsResponseItem",
    "GetIncursionsResponseItemStateEnum",
]
