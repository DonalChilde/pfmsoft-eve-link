"""Generated response models for Alliance."""

import msgspec

type GetAlliancesAllianceIdCorporationsResponse = list[int]


class GetAlliancesAllianceIdIconsResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetAlliancesAllianceIdIcons."""

    px128x128: str | msgspec.UnsetType = msgspec.UNSET
    px64x64: str | msgspec.UnsetType = msgspec.UNSET


class GetAlliancesAllianceIdResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetAlliancesAllianceId."""

    creator_corporation_id: int
    creator_id: int
    date_founded: str
    executor_corporation_id: int | msgspec.UnsetType = msgspec.UNSET
    faction_id: int | msgspec.UnsetType = msgspec.UNSET
    name: str
    ticker: str


type GetAlliancesResponse = list[int]

__all__ = [
    "GetAlliancesAllianceIdCorporationsResponse",
    "GetAlliancesAllianceIdIconsResponse",
    "GetAlliancesAllianceIdResponse",
    "GetAlliancesResponse",
]
