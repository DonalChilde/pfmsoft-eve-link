"""Generated response models for Wars."""

import msgspec

type GetWarsResponse = list[int]


class GetWarsWarIdKillmailsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetWarsWarIdKillmails."""

    killmail_hash: str
    killmail_id: int


type GetWarsWarIdKillmailsResponse = list[GetWarsWarIdKillmailsResponseItem]


class GetWarsWarIdResponseAggressor(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetWarsWarId.

    The aggressor corporation or alliance that declared this war, only contains either corporation_id or alliance_id
    """

    alliance_id: int | msgspec.UnsetType = msgspec.UNSET
    corporation_id: int | msgspec.UnsetType = msgspec.UNSET
    isk_destroyed: float
    ships_killed: int


class GetWarsWarIdResponseAlliesItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetWarsWarId.

    ally object
    """

    alliance_id: int | msgspec.UnsetType = msgspec.UNSET
    corporation_id: int | msgspec.UnsetType = msgspec.UNSET


class GetWarsWarIdResponseDefender(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetWarsWarId.

    The defending corporation or alliance that declared this war, only contains either corporation_id or alliance_id
    """

    alliance_id: int | msgspec.UnsetType = msgspec.UNSET
    corporation_id: int | msgspec.UnsetType = msgspec.UNSET
    isk_destroyed: float
    ships_killed: int


class GetWarsWarIdResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetWarsWarId."""

    aggressor: GetWarsWarIdResponseAggressor
    allies: list[GetWarsWarIdResponseAlliesItem] | msgspec.UnsetType = msgspec.UNSET
    declared: str
    defender: GetWarsWarIdResponseDefender
    finished: str | msgspec.UnsetType = msgspec.UNSET
    id: int
    mutual: bool
    open_for_allies: bool
    retracted: str | msgspec.UnsetType = msgspec.UNSET
    started: str | msgspec.UnsetType = msgspec.UNSET


__all__ = [
    "GetWarsResponse",
    "GetWarsWarIdKillmailsResponse",
    "GetWarsWarIdKillmailsResponseItem",
    "GetWarsWarIdResponse",
    "GetWarsWarIdResponseAggressor",
    "GetWarsWarIdResponseAlliesItem",
    "GetWarsWarIdResponseDefender",
]
