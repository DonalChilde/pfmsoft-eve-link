"""Generated response models for Planetary Interaction."""

from typing import Literal

import msgspec


class GetCharactersCharacterIdPlanetsPlanetIdResponseLinksItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdPlanetsPlanetId.

    link object
    """

    destination_pin_id: int
    link_level: int
    source_pin_id: int


class GetCharactersCharacterIdPlanetsPlanetIdResponsePinsItemContentsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdPlanetsPlanetId.

    content object
    """

    amount: int
    type_id: int


class GetCharactersCharacterIdPlanetsPlanetIdResponsePinsItemExtractorDetailsHeadsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdPlanetsPlanetId.

    head object
    """

    head_id: int
    latitude: float
    longitude: float


class GetCharactersCharacterIdPlanetsPlanetIdResponsePinsItemExtractorDetails(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdPlanetsPlanetId."""

    cycle_time: int | msgspec.UnsetType = msgspec.UNSET
    head_radius: float | msgspec.UnsetType = msgspec.UNSET
    heads: list[
        GetCharactersCharacterIdPlanetsPlanetIdResponsePinsItemExtractorDetailsHeadsItem
    ]
    product_type_id: int | msgspec.UnsetType = msgspec.UNSET
    qty_per_cycle: int | msgspec.UnsetType = msgspec.UNSET


class GetCharactersCharacterIdPlanetsPlanetIdResponsePinsItemFactoryDetails(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdPlanetsPlanetId."""

    schematic_id: int


class GetCharactersCharacterIdPlanetsPlanetIdResponsePinsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdPlanetsPlanetId.

    pin object
    """

    contents: (
        list[GetCharactersCharacterIdPlanetsPlanetIdResponsePinsItemContentsItem]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    expiry_time: str | msgspec.UnsetType = msgspec.UNSET
    extractor_details: (
        GetCharactersCharacterIdPlanetsPlanetIdResponsePinsItemExtractorDetails
        | msgspec.UnsetType
    ) = msgspec.UNSET
    factory_details: (
        GetCharactersCharacterIdPlanetsPlanetIdResponsePinsItemFactoryDetails
        | msgspec.UnsetType
    ) = msgspec.UNSET
    install_time: str | msgspec.UnsetType = msgspec.UNSET
    last_cycle_start: str | msgspec.UnsetType = msgspec.UNSET
    latitude: float
    longitude: float
    pin_id: int
    schematic_id: int | msgspec.UnsetType = msgspec.UNSET
    type_id: int


class GetCharactersCharacterIdPlanetsPlanetIdResponseRoutesItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdPlanetsPlanetId.

    route object
    """

    content_type_id: int
    destination_pin_id: int
    quantity: float
    route_id: int
    source_pin_id: int
    waypoints: list[int] | msgspec.UnsetType = msgspec.UNSET


class GetCharactersCharacterIdPlanetsPlanetIdResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdPlanetsPlanetId."""

    links: list[GetCharactersCharacterIdPlanetsPlanetIdResponseLinksItem]
    pins: list[GetCharactersCharacterIdPlanetsPlanetIdResponsePinsItem]
    routes: list[GetCharactersCharacterIdPlanetsPlanetIdResponseRoutesItem]


type GetCharactersCharacterIdPlanetsResponseItemPlanetTypeEnum = Literal[
    "temperate", "barren", "oceanic", "ice", "gas", "lava", "storm", "plasma"
]


class GetCharactersCharacterIdPlanetsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdPlanets."""

    last_update: str
    num_pins: int
    owner_id: int
    planet_id: int
    planet_type: GetCharactersCharacterIdPlanetsResponseItemPlanetTypeEnum
    solar_system_id: int
    upgrade_level: int


type GetCharactersCharacterIdPlanetsResponse = list[
    GetCharactersCharacterIdPlanetsResponseItem
]

type GetCorporationsCorporationIdCustomsOfficesResponseItemStandingLevelEnum = Literal[
    "bad", "excellent", "good", "neutral", "terrible"
]


class GetCorporationsCorporationIdCustomsOfficesResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdCustomsOffices."""

    alliance_tax_rate: float | msgspec.UnsetType = msgspec.UNSET
    allow_access_with_standings: bool
    allow_alliance_access: bool
    bad_standing_tax_rate: float | msgspec.UnsetType = msgspec.UNSET
    corporation_tax_rate: float | msgspec.UnsetType = msgspec.UNSET
    excellent_standing_tax_rate: float | msgspec.UnsetType = msgspec.UNSET
    good_standing_tax_rate: float | msgspec.UnsetType = msgspec.UNSET
    neutral_standing_tax_rate: float | msgspec.UnsetType = msgspec.UNSET
    office_id: int
    reinforce_exit_end: int
    reinforce_exit_start: int
    standing_level: (
        GetCorporationsCorporationIdCustomsOfficesResponseItemStandingLevelEnum
        | msgspec.UnsetType
    ) = msgspec.UNSET
    system_id: int
    terrible_standing_tax_rate: float | msgspec.UnsetType = msgspec.UNSET
    type_id: int | msgspec.UnsetType = msgspec.UNSET


type GetCorporationsCorporationIdCustomsOfficesResponse = list[
    GetCorporationsCorporationIdCustomsOfficesResponseItem
]

__all__ = [
    "GetCharactersCharacterIdPlanetsPlanetIdResponse",
    "GetCharactersCharacterIdPlanetsPlanetIdResponseLinksItem",
    "GetCharactersCharacterIdPlanetsPlanetIdResponsePinsItem",
    "GetCharactersCharacterIdPlanetsPlanetIdResponsePinsItemContentsItem",
    "GetCharactersCharacterIdPlanetsPlanetIdResponsePinsItemExtractorDetails",
    "GetCharactersCharacterIdPlanetsPlanetIdResponsePinsItemExtractorDetailsHeadsItem",
    "GetCharactersCharacterIdPlanetsPlanetIdResponsePinsItemFactoryDetails",
    "GetCharactersCharacterIdPlanetsPlanetIdResponseRoutesItem",
    "GetCharactersCharacterIdPlanetsResponse",
    "GetCharactersCharacterIdPlanetsResponseItem",
    "GetCharactersCharacterIdPlanetsResponseItemPlanetTypeEnum",
    "GetCorporationsCorporationIdCustomsOfficesResponse",
    "GetCorporationsCorporationIdCustomsOfficesResponseItem",
    "GetCorporationsCorporationIdCustomsOfficesResponseItemStandingLevelEnum",
]
