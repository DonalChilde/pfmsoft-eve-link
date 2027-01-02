"""Generated response models for Sovereignty."""

from typing import Literal

import msgspec

type GetSovereigntyCampaignsResponseItemEventTypeEnum = Literal[
    "tcu_defense", "ihub_defense", "station_defense", "station_freeport"
]


class GetSovereigntyCampaignsResponseItemParticipantsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetSovereigntyCampaigns.

    participant object
    """

    alliance_id: int
    score: float


class GetSovereigntyCampaignsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetSovereigntyCampaigns."""

    attackers_score: float | msgspec.UnsetType = msgspec.UNSET
    campaign_id: int
    constellation_id: int
    defender_id: int | msgspec.UnsetType = msgspec.UNSET
    defender_score: float | msgspec.UnsetType = msgspec.UNSET
    event_type: GetSovereigntyCampaignsResponseItemEventTypeEnum
    participants: (
        list[GetSovereigntyCampaignsResponseItemParticipantsItem] | msgspec.UnsetType
    ) = msgspec.UNSET
    solar_system_id: int
    start_time: str
    structure_id: int


type GetSovereigntyCampaignsResponse = list[GetSovereigntyCampaignsResponseItem]


class SovereigntySystemsFaction(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetSovereigntySystems."""

    faction_id: int


class SovereigntySystemsSolarsystemClaimOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetSovereigntySystems:200:properties/solar_systems/items/properties/claim:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetSovereigntySystems."""

    faction: SovereigntySystemsFaction | msgspec.UnsetType = msgspec.UNSET


class SovereigntySystemsDevelopment(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetSovereigntySystems."""

    activity_defense_multiplier: float
    industrial_level: int
    military_level: int
    strategic_level: int


class SovereigntySystemsVulnerabilitywindow(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetSovereigntySystems."""

    end: str
    start: str


class SovereigntySystemsSovereigntyhub(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetSovereigntySystems."""

    id: int
    vulnerability_window: SovereigntySystemsVulnerabilitywindow | msgspec.UnsetType = (
        msgspec.UNSET
    )


class SovereigntySystemsAlliance(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetSovereigntySystems."""

    alliance_id: int
    claimed_since: str
    corporation_id: int
    development: SovereigntySystemsDevelopment
    is_capital_system: bool
    sovereignty_hub: SovereigntySystemsSovereigntyhub


class SovereigntySystemsSolarsystemClaimOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetSovereigntySystems:200:properties/solar_systems/items/properties/claim:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetSovereigntySystems."""

    alliance: SovereigntySystemsAlliance | msgspec.UnsetType = msgspec.UNSET


class SovereigntySystemsSolarsystemClaimOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetSovereigntySystems:200:properties/solar_systems/items/properties/claim:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetSovereigntySystems."""

    unclaimed: bool | msgspec.UnsetType = msgspec.UNSET


class SovereigntySystemsSolarsystem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetSovereigntySystems."""

    claim: (
        SovereigntySystemsSolarsystemClaimOption1
        | SovereigntySystemsSolarsystemClaimOption2
        | SovereigntySystemsSolarsystemClaimOption3
    )
    solar_system_id: int


class GetSovereigntySystemsResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetSovereigntySystems."""

    solar_systems: list[SovereigntySystemsSolarsystem]


__all__ = [
    "GetSovereigntyCampaignsResponse",
    "GetSovereigntyCampaignsResponseItem",
    "GetSovereigntyCampaignsResponseItemEventTypeEnum",
    "GetSovereigntyCampaignsResponseItemParticipantsItem",
    "GetSovereigntySystemsResponse",
    "SovereigntySystemsAlliance",
    "SovereigntySystemsDevelopment",
    "SovereigntySystemsFaction",
    "SovereigntySystemsSolarsystem",
    "SovereigntySystemsSolarsystemClaimOption1",
    "SovereigntySystemsSolarsystemClaimOption2",
    "SovereigntySystemsSolarsystemClaimOption3",
    "SovereigntySystemsSovereigntyhub",
    "SovereigntySystemsVulnerabilitywindow",
]
