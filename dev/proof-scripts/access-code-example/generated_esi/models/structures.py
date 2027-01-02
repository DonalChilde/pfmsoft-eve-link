"""Generated response models for Structures."""

from typing import Literal

import msgspec

type CharactersStructuresMercenaryDensDetailEvolutionanarchyLevelEnum = Literal[
    "Unspecified", "Level0", "Level1", "Level2", "Level3", "Level4"
]


class CharactersStructuresMercenaryDensDetailEvolutionanarchy(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersStructuresMercenaryDensDetail."""

    amount: int
    level: CharactersStructuresMercenaryDensDetailEvolutionanarchyLevelEnum


type CharactersStructuresMercenaryDensDetailEvolutiondevelopmentLevelEnum = Literal[
    "Unspecified", "Level0", "Level1", "Level2", "Level3", "Level4"
]


class CharactersStructuresMercenaryDensDetailEvolutiondevelopment(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersStructuresMercenaryDensDetail."""

    amount: int
    level: CharactersStructuresMercenaryDensDetailEvolutiondevelopmentLevelEnum


class CharactersStructuresMercenaryDensDetailEvolution(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersStructuresMercenaryDensDetail."""

    anarchy: CharactersStructuresMercenaryDensDetailEvolutionanarchy
    development: CharactersStructuresMercenaryDensDetailEvolutiondevelopment


class CharactersStructuresMercenaryDensDetailInfomorphs(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersStructuresMercenaryDensDetail."""

    amount: int


class CharactersStructuresMercenaryDensDetailReinforcementtimer(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersStructuresMercenaryDensDetail."""

    end: str


class CharactersStructuresMercenaryDensDetailSkyhook(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersStructuresMercenaryDensDetail."""

    corporation_id: int
    id: int
    planet_id: int


type GetCharactersStructuresMercenaryDensDetailResponseStateEnum = Literal[
    "Unspecified", "Running", "Paused", "Disabled"
]


class GetCharactersStructuresMercenaryDensDetailResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersStructuresMercenaryDensDetail."""

    evolution: CharactersStructuresMercenaryDensDetailEvolution
    id: int
    infomorphs: CharactersStructuresMercenaryDensDetailInfomorphs
    reinforcement_timer: (
        CharactersStructuresMercenaryDensDetailReinforcementtimer | msgspec.UnsetType
    ) = msgspec.UNSET
    skyhook: CharactersStructuresMercenaryDensDetailSkyhook
    state: GetCharactersStructuresMercenaryDensDetailResponseStateEnum
    type_id: int


class CharactersStructuresMercenaryDensListingMercenaryden(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersStructuresMercenaryDensListing."""

    id: int
    planet_id: int


class GetCharactersStructuresMercenaryDensListingResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersStructuresMercenaryDensListing."""

    mercenary_dens: list[CharactersStructuresMercenaryDensListingMercenaryden]


class CorporationsStructuresSkyhooksDetailReagent(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSkyhooksDetail."""

    last_cycle: str
    secured_stock: int
    type_id: int
    unsecured_stock: int


class CorporationsStructuresSkyhooksDetailReinforcementtimer(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSkyhooksDetail."""

    end: str


type GetCorporationsStructuresSkyhooksDetailResponseStateEnum = Literal[
    "Unspecified",
    "ShieldVulnerable",
    "ArmorReinforced",
    "ArmorVulnerable",
    "HullReinforced",
    "HullVulnerable",
]


class CorporationsStructuresSkyhooksDetailTheftvulnerability(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSkyhooksDetail."""

    end: str
    start: str


class GetCorporationsStructuresSkyhooksDetailResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSkyhooksDetail."""

    effective_workforce: int | msgspec.UnsetType = msgspec.UNSET
    id: int
    is_active: bool
    planet_id: int
    reagents: list[CorporationsStructuresSkyhooksDetailReagent] | msgspec.UnsetType = (
        msgspec.UNSET
    )
    reinforcement_timer: (
        CorporationsStructuresSkyhooksDetailReinforcementtimer | msgspec.UnsetType
    ) = msgspec.UNSET
    state: GetCorporationsStructuresSkyhooksDetailResponseStateEnum
    theft_vulnerability: (
        CorporationsStructuresSkyhooksDetailTheftvulnerability | msgspec.UnsetType
    ) = msgspec.UNSET


class CorporationsStructuresSkyhooksListingSkyhook(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSkyhooksListing."""

    id: int
    planet_id: int


class GetCorporationsStructuresSkyhooksListingResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSkyhooksListing."""

    skyhooks: list[CorporationsStructuresSkyhooksListingSkyhook]


class CorporationsStructuresSovereigntyHubsDetailReagent(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSovereigntyHubsDetail."""

    amount: int
    burning_per_hour: int
    type_id: int


class CorporationsStructuresSovereigntyHubsDetailReagentbay(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSovereigntyHubsDetail."""

    last_updated: str
    reagents: list[CorporationsStructuresSovereigntyHubsDetailReagent]


class CorporationsStructuresSovereigntyHubsDetailResourcepower(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSovereigntyHubsDetail."""

    allocated: int
    available: int


class CorporationsStructuresSovereigntyHubsDetailResourceworkforce(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSovereigntyHubsDetail."""

    allocated: int
    available: int


class CorporationsStructuresSovereigntyHubsDetailResources(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSovereigntyHubsDetail."""

    power: CorporationsStructuresSovereigntyHubsDetailResourcepower
    workforce: CorporationsStructuresSovereigntyHubsDetailResourceworkforce


type CorporationsStructuresSovereigntyHubsDetailUpgradePowerStateEnum = Literal[
    "Unspecified", "Online", "Offline", "Low", "Pending"
]


class CorporationsStructuresSovereigntyHubsDetailUpgrade(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSovereigntyHubsDetail."""

    power_state: CorporationsStructuresSovereigntyHubsDetailUpgradePowerStateEnum
    type_id: int


class CorporationsStructuresSovereigntyHubsDetailVulnerabilitywindow(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSovereigntyHubsDetail."""

    end: str
    start: str


class CorporationsStructuresSovereigntyHubsDetailTransportconfigurationsource(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSovereigntyHubsDetail."""

    solar_system_id: int


class CorporationsStructuresSovereigntyHubsDetailTransportconfigurationimport(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSovereigntyHubsDetail."""

    sources: list[
        CorporationsStructuresSovereigntyHubsDetailTransportconfigurationsource
    ]


class CorporationsStructuresSovereigntyHubsDetailTransportConfigurationOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsStructuresSovereigntyHubsDetail:200:properties/workforce_transport/properties/configuration:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsStructuresSovereigntyHubsDetail."""

    import_2: (
        CorporationsStructuresSovereigntyHubsDetailTransportconfigurationimport
        | msgspec.UnsetType
    ) = msgspec.field(name="import", default=msgspec.UNSET)


class CorporationsStructuresSovereigntyHubsDetailTransportconfigurationexport(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSovereigntyHubsDetail."""

    amount: int
    solar_system_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsStructuresSovereigntyHubsDetailTransportConfigurationOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsStructuresSovereigntyHubsDetail:200:properties/workforce_transport/properties/configuration:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsStructuresSovereigntyHubsDetail."""

    export: (
        CorporationsStructuresSovereigntyHubsDetailTransportconfigurationexport
        | msgspec.UnsetType
    ) = msgspec.UNSET


class CorporationsStructuresSovereigntyHubsDetailTransportConfigurationOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsStructuresSovereigntyHubsDetail:200:properties/workforce_transport/properties/configuration:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsStructuresSovereigntyHubsDetail."""

    transit: bool | None | msgspec.UnsetType = msgspec.UNSET


class CorporationsStructuresSovereigntyHubsDetailTransportstateimportsource(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSovereigntyHubsDetail."""

    amount: int
    solar_system_id: int


class CorporationsStructuresSovereigntyHubsDetailTransportstateimport(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSovereigntyHubsDetail."""

    sources: list[CorporationsStructuresSovereigntyHubsDetailTransportstateimportsource]


class CorporationsStructuresSovereigntyHubsDetailTransportStateOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsStructuresSovereigntyHubsDetail:200:properties/workforce_transport/properties/state:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsStructuresSovereigntyHubsDetail."""

    import_2: (
        CorporationsStructuresSovereigntyHubsDetailTransportstateimport
        | msgspec.UnsetType
    ) = msgspec.field(name="import", default=msgspec.UNSET)


class CorporationsStructuresSovereigntyHubsDetailTransportstateexport(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSovereigntyHubsDetail."""

    amount: int | msgspec.UnsetType = msgspec.UNSET
    solar_system_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsStructuresSovereigntyHubsDetailTransportStateOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsStructuresSovereigntyHubsDetail:200:properties/workforce_transport/properties/state:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsStructuresSovereigntyHubsDetail."""

    export: (
        CorporationsStructuresSovereigntyHubsDetailTransportstateexport
        | msgspec.UnsetType
    ) = msgspec.UNSET


class CorporationsStructuresSovereigntyHubsDetailTransportStateOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsStructuresSovereigntyHubsDetail:200:properties/workforce_transport/properties/state:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsStructuresSovereigntyHubsDetail."""

    transit: bool | None | msgspec.UnsetType = msgspec.UNSET


class CorporationsStructuresSovereigntyHubsDetailTransport(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSovereigntyHubsDetail."""

    configuration: (
        CorporationsStructuresSovereigntyHubsDetailTransportConfigurationOption1
        | CorporationsStructuresSovereigntyHubsDetailTransportConfigurationOption2
        | CorporationsStructuresSovereigntyHubsDetailTransportConfigurationOption3
    )
    state: (
        CorporationsStructuresSovereigntyHubsDetailTransportStateOption1
        | CorporationsStructuresSovereigntyHubsDetailTransportStateOption2
        | CorporationsStructuresSovereigntyHubsDetailTransportStateOption3
    )


class GetCorporationsStructuresSovereigntyHubsDetailResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSovereigntyHubsDetail."""

    fuel_access_list_id: int | msgspec.UnsetType = msgspec.UNSET
    id: int
    reagent_bay: CorporationsStructuresSovereigntyHubsDetailReagentbay
    resources: CorporationsStructuresSovereigntyHubsDetailResources
    solar_system_id: int
    upgrades: list[CorporationsStructuresSovereigntyHubsDetailUpgrade]
    vulnerability_window: (
        CorporationsStructuresSovereigntyHubsDetailVulnerabilitywindow
        | msgspec.UnsetType
    ) = msgspec.UNSET
    workforce_transport: CorporationsStructuresSovereigntyHubsDetailTransport


class CorporationsStructuresSovereigntyHubsListingSovereigntyhub(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSovereigntyHubsListing."""

    id: int
    solar_system_id: int


class GetCorporationsStructuresSovereigntyHubsListingResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsStructuresSovereigntyHubsListing."""

    sovereignty_hubs: list[CorporationsStructuresSovereigntyHubsListingSovereigntyhub]


__all__ = [
    "CharactersStructuresMercenaryDensDetailEvolution",
    "CharactersStructuresMercenaryDensDetailEvolutionanarchy",
    "CharactersStructuresMercenaryDensDetailEvolutionanarchyLevelEnum",
    "CharactersStructuresMercenaryDensDetailEvolutiondevelopment",
    "CharactersStructuresMercenaryDensDetailEvolutiondevelopmentLevelEnum",
    "CharactersStructuresMercenaryDensDetailInfomorphs",
    "CharactersStructuresMercenaryDensDetailReinforcementtimer",
    "CharactersStructuresMercenaryDensDetailSkyhook",
    "CharactersStructuresMercenaryDensListingMercenaryden",
    "CorporationsStructuresSkyhooksDetailReagent",
    "CorporationsStructuresSkyhooksDetailReinforcementtimer",
    "CorporationsStructuresSkyhooksDetailTheftvulnerability",
    "CorporationsStructuresSkyhooksListingSkyhook",
    "CorporationsStructuresSovereigntyHubsDetailReagent",
    "CorporationsStructuresSovereigntyHubsDetailReagentbay",
    "CorporationsStructuresSovereigntyHubsDetailResourcepower",
    "CorporationsStructuresSovereigntyHubsDetailResources",
    "CorporationsStructuresSovereigntyHubsDetailResourceworkforce",
    "CorporationsStructuresSovereigntyHubsDetailTransport",
    "CorporationsStructuresSovereigntyHubsDetailTransportConfigurationOption1",
    "CorporationsStructuresSovereigntyHubsDetailTransportConfigurationOption2",
    "CorporationsStructuresSovereigntyHubsDetailTransportConfigurationOption3",
    "CorporationsStructuresSovereigntyHubsDetailTransportStateOption1",
    "CorporationsStructuresSovereigntyHubsDetailTransportStateOption2",
    "CorporationsStructuresSovereigntyHubsDetailTransportStateOption3",
    "CorporationsStructuresSovereigntyHubsDetailTransportconfigurationexport",
    "CorporationsStructuresSovereigntyHubsDetailTransportconfigurationimport",
    "CorporationsStructuresSovereigntyHubsDetailTransportconfigurationsource",
    "CorporationsStructuresSovereigntyHubsDetailTransportstateexport",
    "CorporationsStructuresSovereigntyHubsDetailTransportstateimport",
    "CorporationsStructuresSovereigntyHubsDetailTransportstateimportsource",
    "CorporationsStructuresSovereigntyHubsDetailUpgrade",
    "CorporationsStructuresSovereigntyHubsDetailUpgradePowerStateEnum",
    "CorporationsStructuresSovereigntyHubsDetailVulnerabilitywindow",
    "CorporationsStructuresSovereigntyHubsListingSovereigntyhub",
    "GetCharactersStructuresMercenaryDensDetailResponse",
    "GetCharactersStructuresMercenaryDensDetailResponseStateEnum",
    "GetCharactersStructuresMercenaryDensListingResponse",
    "GetCorporationsStructuresSkyhooksDetailResponse",
    "GetCorporationsStructuresSkyhooksDetailResponseStateEnum",
    "GetCorporationsStructuresSkyhooksListingResponse",
    "GetCorporationsStructuresSovereigntyHubsDetailResponse",
    "GetCorporationsStructuresSovereigntyHubsListingResponse",
]
