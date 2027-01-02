"""Generated response models for Killmails."""

import msgspec


class GetCharactersCharacterIdKillmailsRecentResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdKillmailsRecent."""

    killmail_hash: str
    killmail_id: int


type GetCharactersCharacterIdKillmailsRecentResponse = list[
    GetCharactersCharacterIdKillmailsRecentResponseItem
]


class GetCorporationsCorporationIdKillmailsRecentResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdKillmailsRecent."""

    killmail_hash: str
    killmail_id: int


type GetCorporationsCorporationIdKillmailsRecentResponse = list[
    GetCorporationsCorporationIdKillmailsRecentResponseItem
]


class GetKillmailsKillmailIdKillmailHashResponseAttackersItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetKillmailsKillmailIdKillmailHash.

    attacker object
    """

    alliance_id: int | msgspec.UnsetType = msgspec.UNSET
    character_id: int | msgspec.UnsetType = msgspec.UNSET
    corporation_id: int | msgspec.UnsetType = msgspec.UNSET
    damage_done: int
    faction_id: int | msgspec.UnsetType = msgspec.UNSET
    final_blow: bool
    security_status: float
    ship_type_id: int | msgspec.UnsetType = msgspec.UNSET
    weapon_type_id: int | msgspec.UnsetType = msgspec.UNSET


class GetKillmailsKillmailIdKillmailHashResponseVictimItemsItemItemsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetKillmailsKillmailIdKillmailHash.

    item object
    """

    flag: int
    item_type_id: int
    quantity_destroyed: int | msgspec.UnsetType = msgspec.UNSET
    quantity_dropped: int | msgspec.UnsetType = msgspec.UNSET
    singleton: int


class GetKillmailsKillmailIdKillmailHashResponseVictimItemsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetKillmailsKillmailIdKillmailHash.

    item object
    """

    flag: int
    item_type_id: int
    items: (
        list[GetKillmailsKillmailIdKillmailHashResponseVictimItemsItemItemsItem]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    quantity_destroyed: int | msgspec.UnsetType = msgspec.UNSET
    quantity_dropped: int | msgspec.UnsetType = msgspec.UNSET
    singleton: int


class GetKillmailsKillmailIdKillmailHashResponseVictimPosition(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetKillmailsKillmailIdKillmailHash.

    Coordinates of the victim in Cartesian space relative to the Sun
    """

    x: float
    y: float
    z: float


class GetKillmailsKillmailIdKillmailHashResponseVictim(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetKillmailsKillmailIdKillmailHash."""

    alliance_id: int | msgspec.UnsetType = msgspec.UNSET
    character_id: int | msgspec.UnsetType = msgspec.UNSET
    corporation_id: int | msgspec.UnsetType = msgspec.UNSET
    damage_taken: int
    faction_id: int | msgspec.UnsetType = msgspec.UNSET
    items: (
        list[GetKillmailsKillmailIdKillmailHashResponseVictimItemsItem]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    position: (
        GetKillmailsKillmailIdKillmailHashResponseVictimPosition | msgspec.UnsetType
    ) = msgspec.UNSET
    ship_type_id: int


class GetKillmailsKillmailIdKillmailHashResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetKillmailsKillmailIdKillmailHash."""

    attackers: list[GetKillmailsKillmailIdKillmailHashResponseAttackersItem]
    killmail_id: int
    killmail_time: str
    moon_id: int | msgspec.UnsetType = msgspec.UNSET
    solar_system_id: int
    victim: GetKillmailsKillmailIdKillmailHashResponseVictim
    war_id: int | msgspec.UnsetType = msgspec.UNSET


__all__ = [
    "GetCharactersCharacterIdKillmailsRecentResponse",
    "GetCharactersCharacterIdKillmailsRecentResponseItem",
    "GetCorporationsCorporationIdKillmailsRecentResponse",
    "GetCorporationsCorporationIdKillmailsRecentResponseItem",
    "GetKillmailsKillmailIdKillmailHashResponse",
    "GetKillmailsKillmailIdKillmailHashResponseAttackersItem",
    "GetKillmailsKillmailIdKillmailHashResponseVictim",
    "GetKillmailsKillmailIdKillmailHashResponseVictimItemsItem",
    "GetKillmailsKillmailIdKillmailHashResponseVictimItemsItemItemsItem",
    "GetKillmailsKillmailIdKillmailHashResponseVictimPosition",
]
