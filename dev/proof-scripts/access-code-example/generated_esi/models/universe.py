"""Generated response models for Universe."""

from typing import Literal

import msgspec

type GetUniverseStructuresResponse = list[int]


class GetUniverseStructuresStructureIdResponsePosition(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetUniverseStructuresStructureId.

    Coordinates of the structure in Cartesian space relative to the Sun, in metres.
    """

    x: float
    y: float
    z: float


class GetUniverseStructuresStructureIdResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetUniverseStructuresStructureId."""

    name: str
    owner_id: int
    position: GetUniverseStructuresStructureIdResponsePosition | msgspec.UnsetType = (
        msgspec.UNSET
    )
    solar_system_id: int
    type_id: int | msgspec.UnsetType = msgspec.UNSET


class GetUniverseSystemJumpsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetUniverseSystemJumps."""

    ship_jumps: int
    system_id: int


type GetUniverseSystemJumpsResponse = list[GetUniverseSystemJumpsResponseItem]


class GetUniverseSystemKillsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetUniverseSystemKills."""

    npc_kills: int
    pod_kills: int
    ship_kills: int
    system_id: int


type GetUniverseSystemKillsResponse = list[GetUniverseSystemKillsResponseItem]


class PostUniverseIdsResponseAgentsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostUniverseIds.

    agent object
    """

    id: int | msgspec.UnsetType = msgspec.UNSET
    name: str | msgspec.UnsetType = msgspec.UNSET


class PostUniverseIdsResponseAlliancesItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostUniverseIds.

    alliance object
    """

    id: int | msgspec.UnsetType = msgspec.UNSET
    name: str | msgspec.UnsetType = msgspec.UNSET


class PostUniverseIdsResponseCharactersItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostUniverseIds.

    character object
    """

    id: int | msgspec.UnsetType = msgspec.UNSET
    name: str | msgspec.UnsetType = msgspec.UNSET


class PostUniverseIdsResponseConstellationsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostUniverseIds.

    constellation object
    """

    id: int | msgspec.UnsetType = msgspec.UNSET
    name: str | msgspec.UnsetType = msgspec.UNSET


class PostUniverseIdsResponseCorporationsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostUniverseIds.

    corporation object
    """

    id: int | msgspec.UnsetType = msgspec.UNSET
    name: str | msgspec.UnsetType = msgspec.UNSET


class PostUniverseIdsResponseFactionsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostUniverseIds.

    faction object
    """

    id: int | msgspec.UnsetType = msgspec.UNSET
    name: str | msgspec.UnsetType = msgspec.UNSET


class PostUniverseIdsResponseInventoryTypesItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostUniverseIds.

    inventory_type object
    """

    id: int | msgspec.UnsetType = msgspec.UNSET
    name: str | msgspec.UnsetType = msgspec.UNSET


class PostUniverseIdsResponseRegionsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostUniverseIds.

    region object
    """

    id: int | msgspec.UnsetType = msgspec.UNSET
    name: str | msgspec.UnsetType = msgspec.UNSET


class PostUniverseIdsResponseStationsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostUniverseIds.

    station object
    """

    id: int | msgspec.UnsetType = msgspec.UNSET
    name: str | msgspec.UnsetType = msgspec.UNSET


class PostUniverseIdsResponseSystemsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostUniverseIds.

    system object
    """

    id: int | msgspec.UnsetType = msgspec.UNSET
    name: str | msgspec.UnsetType = msgspec.UNSET


class PostUniverseIdsResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostUniverseIds."""

    agents: list[PostUniverseIdsResponseAgentsItem] | msgspec.UnsetType = msgspec.UNSET
    alliances: list[PostUniverseIdsResponseAlliancesItem] | msgspec.UnsetType = (
        msgspec.UNSET
    )
    characters: list[PostUniverseIdsResponseCharactersItem] | msgspec.UnsetType = (
        msgspec.UNSET
    )
    constellations: (
        list[PostUniverseIdsResponseConstellationsItem] | msgspec.UnsetType
    ) = msgspec.UNSET
    corporations: list[PostUniverseIdsResponseCorporationsItem] | msgspec.UnsetType = (
        msgspec.UNSET
    )
    factions: list[PostUniverseIdsResponseFactionsItem] | msgspec.UnsetType = (
        msgspec.UNSET
    )
    inventory_types: (
        list[PostUniverseIdsResponseInventoryTypesItem] | msgspec.UnsetType
    ) = msgspec.UNSET
    regions: list[PostUniverseIdsResponseRegionsItem] | msgspec.UnsetType = (
        msgspec.UNSET
    )
    stations: list[PostUniverseIdsResponseStationsItem] | msgspec.UnsetType = (
        msgspec.UNSET
    )
    systems: list[PostUniverseIdsResponseSystemsItem] | msgspec.UnsetType = (
        msgspec.UNSET
    )


type PostUniverseNamesResponseItemCategoryEnum = Literal[
    "alliance",
    "character",
    "constellation",
    "corporation",
    "inventory_type",
    "region",
    "solar_system",
    "station",
    "faction",
]


class PostUniverseNamesResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostUniverseNames."""

    category: PostUniverseNamesResponseItemCategoryEnum
    id: int
    name: str


type PostUniverseNamesResponse = list[PostUniverseNamesResponseItem]

__all__ = [
    "GetUniverseStructuresResponse",
    "GetUniverseStructuresStructureIdResponse",
    "GetUniverseStructuresStructureIdResponsePosition",
    "GetUniverseSystemJumpsResponse",
    "GetUniverseSystemJumpsResponseItem",
    "GetUniverseSystemKillsResponse",
    "GetUniverseSystemKillsResponseItem",
    "PostUniverseIdsResponse",
    "PostUniverseIdsResponseAgentsItem",
    "PostUniverseIdsResponseAlliancesItem",
    "PostUniverseIdsResponseCharactersItem",
    "PostUniverseIdsResponseConstellationsItem",
    "PostUniverseIdsResponseCorporationsItem",
    "PostUniverseIdsResponseFactionsItem",
    "PostUniverseIdsResponseInventoryTypesItem",
    "PostUniverseIdsResponseRegionsItem",
    "PostUniverseIdsResponseStationsItem",
    "PostUniverseIdsResponseSystemsItem",
    "PostUniverseNamesResponse",
    "PostUniverseNamesResponseItem",
    "PostUniverseNamesResponseItemCategoryEnum",
]
