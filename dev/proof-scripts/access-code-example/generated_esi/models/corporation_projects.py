"""Generated response models for Corporation Projects.

GetCorporationsProjectsDetail preserves the decoded JSON value of configuration.oneOf[16].unknown.data as object without validating its inner shape.
"""

from typing import Literal

import msgspec


class GetCorporationsProjectsContributionResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsContribution."""

    contributed: int
    last_modified: str | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsContributorsContributor(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsContributors."""

    contributed: int
    id: int
    name: str


class Cursor(msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True):
    """Response object for GetCorporationsProjectsContributors."""

    after: str | msgspec.UnsetType = msgspec.UNSET
    before: str | msgspec.UnsetType = msgspec.UNSET


class GetCorporationsProjectsContributorsResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsContributors."""

    contributors: list[CorporationsProjectsContributorsContributor]
    cursor: Cursor | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationmatcherarchetype(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    archetype_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationmatcherfaction(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    faction_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationcapturefwcomplexLocationsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/0/properties/capture_fw_complex/properties/locations/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    solar_system_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationcapturefwcomplexLocationsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/0/properties/capture_fw_complex/properties/locations/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    constellation_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationcapturefwcomplexLocationsItemOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/0/properties/capture_fw_complex/properties/locations/items:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    region_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationcapturefwcomplex(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    archetypes: (
        list[CorporationsProjectsDetailConfigurationmatcherarchetype]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    factions: (
        list[CorporationsProjectsDetailConfigurationmatcherfaction] | msgspec.UnsetType
    ) = msgspec.UNSET
    locations: (
        list[
            CorporationsProjectsDetailConfigurationcapturefwcomplexLocationsItemOption1
            | CorporationsProjectsDetailConfigurationcapturefwcomplexLocationsItemOption2
            | CorporationsProjectsDetailConfigurationcapturefwcomplexLocationsItemOption3
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET


class GetCorporationsProjectsDetailResponseConfigurationOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    capture_fw_complex: (
        CorporationsProjectsDetailConfigurationcapturefwcomplex | msgspec.UnsetType
    ) = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdamageshipIdentitiesItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/1/properties/damage_ship/properties/identities/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    character_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdamageshipIdentitiesItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/1/properties/damage_ship/properties/identities/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    corporation_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdamageshipIdentitiesItemOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/1/properties/damage_ship/properties/identities/items:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    alliance_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdamageshipIdentitiesItemOption4(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/1/properties/damage_ship/properties/identities/items:3",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    faction_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdamageshipLocationsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/1/properties/damage_ship/properties/locations/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    solar_system_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdamageshipLocationsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/1/properties/damage_ship/properties/locations/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    constellation_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdamageshipLocationsItemOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/1/properties/damage_ship/properties/locations/items:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    region_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdamageshipShipsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/1/properties/damage_ship/properties/ships/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    type_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdamageshipShipsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/1/properties/damage_ship/properties/ships/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    group_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdamageship(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    identities: (
        list[
            CorporationsProjectsDetailConfigurationdamageshipIdentitiesItemOption1
            | CorporationsProjectsDetailConfigurationdamageshipIdentitiesItemOption2
            | CorporationsProjectsDetailConfigurationdamageshipIdentitiesItemOption3
            | CorporationsProjectsDetailConfigurationdamageshipIdentitiesItemOption4
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    locations: (
        list[
            CorporationsProjectsDetailConfigurationdamageshipLocationsItemOption1
            | CorporationsProjectsDetailConfigurationdamageshipLocationsItemOption2
            | CorporationsProjectsDetailConfigurationdamageshipLocationsItemOption3
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    ships: (
        list[
            CorporationsProjectsDetailConfigurationdamageshipShipsItemOption1
            | CorporationsProjectsDetailConfigurationdamageshipShipsItemOption2
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET


class GetCorporationsProjectsDetailResponseConfigurationOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    damage_ship: (
        CorporationsProjectsDetailConfigurationdamageship | msgspec.UnsetType
    ) = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdefendfwcomplexLocationsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/2/properties/defend_fw_complex/properties/locations/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    solar_system_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdefendfwcomplexLocationsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/2/properties/defend_fw_complex/properties/locations/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    constellation_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdefendfwcomplexLocationsItemOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/2/properties/defend_fw_complex/properties/locations/items:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    region_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdefendfwcomplex(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    archetypes: (
        list[CorporationsProjectsDetailConfigurationmatcherarchetype]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    factions: (
        list[CorporationsProjectsDetailConfigurationmatcherfaction] | msgspec.UnsetType
    ) = msgspec.UNSET
    locations: (
        list[
            CorporationsProjectsDetailConfigurationdefendfwcomplexLocationsItemOption1
            | CorporationsProjectsDetailConfigurationdefendfwcomplexLocationsItemOption2
            | CorporationsProjectsDetailConfigurationdefendfwcomplexLocationsItemOption3
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET


class GetCorporationsProjectsDetailResponseConfigurationOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    defend_fw_complex: (
        CorporationsProjectsDetailConfigurationdefendfwcomplex | msgspec.UnsetType
    ) = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdeliveritemDockingLocationsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/3/properties/deliver_item/properties/docking_locations/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    structure_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdeliveritemDockingLocationsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/3/properties/deliver_item/properties/docking_locations/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    station_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdeliveritemItemsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/3/properties/deliver_item/properties/items/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    type_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdeliveritemItemsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/3/properties/deliver_item/properties/items/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    group_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdeliveritem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    docking_locations: (
        list[
            CorporationsProjectsDetailConfigurationdeliveritemDockingLocationsItemOption1
            | CorporationsProjectsDetailConfigurationdeliveritemDockingLocationsItemOption2
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    items: (
        list[
            CorporationsProjectsDetailConfigurationdeliveritemItemsItemOption1
            | CorporationsProjectsDetailConfigurationdeliveritemItemsItemOption2
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    office_id: int | msgspec.UnsetType = msgspec.UNSET


class GetCorporationsProjectsDetailResponseConfigurationOption4(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration:3",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    deliver_item: (
        CorporationsProjectsDetailConfigurationdeliveritem | msgspec.UnsetType
    ) = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdestroynpcLocationsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/4/properties/destroy_npc/properties/locations/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    solar_system_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdestroynpcLocationsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/4/properties/destroy_npc/properties/locations/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    constellation_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdestroynpcLocationsItemOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/4/properties/destroy_npc/properties/locations/items:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    region_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdestroynpc(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    locations: (
        list[
            CorporationsProjectsDetailConfigurationdestroynpcLocationsItemOption1
            | CorporationsProjectsDetailConfigurationdestroynpcLocationsItemOption2
            | CorporationsProjectsDetailConfigurationdestroynpcLocationsItemOption3
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET


class GetCorporationsProjectsDetailResponseConfigurationOption5(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration:4",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    destroy_npc: (
        CorporationsProjectsDetailConfigurationdestroynpc | msgspec.UnsetType
    ) = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdestroyshipIdentitiesItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/5/properties/destroy_ship/properties/identities/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    character_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdestroyshipIdentitiesItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/5/properties/destroy_ship/properties/identities/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    corporation_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdestroyshipIdentitiesItemOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/5/properties/destroy_ship/properties/identities/items:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    alliance_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdestroyshipIdentitiesItemOption4(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/5/properties/destroy_ship/properties/identities/items:3",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    faction_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdestroyshipLocationsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/5/properties/destroy_ship/properties/locations/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    solar_system_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdestroyshipLocationsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/5/properties/destroy_ship/properties/locations/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    constellation_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdestroyshipLocationsItemOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/5/properties/destroy_ship/properties/locations/items:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    region_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdestroyshipShipsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/5/properties/destroy_ship/properties/ships/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    type_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdestroyshipShipsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/5/properties/destroy_ship/properties/ships/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    group_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationdestroyship(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    identities: (
        list[
            CorporationsProjectsDetailConfigurationdestroyshipIdentitiesItemOption1
            | CorporationsProjectsDetailConfigurationdestroyshipIdentitiesItemOption2
            | CorporationsProjectsDetailConfigurationdestroyshipIdentitiesItemOption3
            | CorporationsProjectsDetailConfigurationdestroyshipIdentitiesItemOption4
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    locations: (
        list[
            CorporationsProjectsDetailConfigurationdestroyshipLocationsItemOption1
            | CorporationsProjectsDetailConfigurationdestroyshipLocationsItemOption2
            | CorporationsProjectsDetailConfigurationdestroyshipLocationsItemOption3
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    ships: (
        list[
            CorporationsProjectsDetailConfigurationdestroyshipShipsItemOption1
            | CorporationsProjectsDetailConfigurationdestroyshipShipsItemOption2
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET


class GetCorporationsProjectsDetailResponseConfigurationOption6(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration:5",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    destroy_ship: (
        CorporationsProjectsDetailConfigurationdestroyship | msgspec.UnsetType
    ) = msgspec.UNSET


class CorporationsProjectsDetailConfigurationmatchercorporation(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    corporation_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationearnloyaltypoints(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    corporations: (
        list[CorporationsProjectsDetailConfigurationmatchercorporation]
        | msgspec.UnsetType
    ) = msgspec.UNSET


class GetCorporationsProjectsDetailResponseConfigurationOption7(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration:6",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    earn_loyalty_point: (
        CorporationsProjectsDetailConfigurationearnloyaltypoints | msgspec.UnsetType
    ) = msgspec.UNSET


class CorporationsProjectsDetailConfigurationlostshipIdentitiesItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/7/properties/lost_ship/properties/identities/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    character_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationlostshipIdentitiesItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/7/properties/lost_ship/properties/identities/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    corporation_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationlostshipIdentitiesItemOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/7/properties/lost_ship/properties/identities/items:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    alliance_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationlostshipIdentitiesItemOption4(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/7/properties/lost_ship/properties/identities/items:3",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    faction_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationlostshipLocationsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/7/properties/lost_ship/properties/locations/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    solar_system_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationlostshipLocationsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/7/properties/lost_ship/properties/locations/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    constellation_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationlostshipLocationsItemOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/7/properties/lost_ship/properties/locations/items:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    region_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationlostshipShipsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/7/properties/lost_ship/properties/ships/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    type_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationlostshipShipsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/7/properties/lost_ship/properties/ships/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    group_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationlostship(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    identities: (
        list[
            CorporationsProjectsDetailConfigurationlostshipIdentitiesItemOption1
            | CorporationsProjectsDetailConfigurationlostshipIdentitiesItemOption2
            | CorporationsProjectsDetailConfigurationlostshipIdentitiesItemOption3
            | CorporationsProjectsDetailConfigurationlostshipIdentitiesItemOption4
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    locations: (
        list[
            CorporationsProjectsDetailConfigurationlostshipLocationsItemOption1
            | CorporationsProjectsDetailConfigurationlostshipLocationsItemOption2
            | CorporationsProjectsDetailConfigurationlostshipLocationsItemOption3
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    ships: (
        list[
            CorporationsProjectsDetailConfigurationlostshipShipsItemOption1
            | CorporationsProjectsDetailConfigurationlostshipShipsItemOption2
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET


class GetCorporationsProjectsDetailResponseConfigurationOption8(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration:7",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    lost_ship: CorporationsProjectsDetailConfigurationlostship | msgspec.UnsetType = (
        msgspec.UNSET
    )


class CorporationsProjectsDetailConfigurationmanual(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""


class GetCorporationsProjectsDetailResponseConfigurationOption9(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration:8",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    manual: CorporationsProjectsDetailConfigurationmanual | msgspec.UnsetType = (
        msgspec.UNSET
    )


class CorporationsProjectsDetailConfigurationmanufactureitemDockingLocationsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/9/properties/manufacture_item/properties/docking_locations/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    structure_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationmanufactureitemDockingLocationsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/9/properties/manufacture_item/properties/docking_locations/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    station_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationmanufactureitemItemsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/9/properties/manufacture_item/properties/items/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    type_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationmanufactureitemItemsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/9/properties/manufacture_item/properties/items/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    group_id: int | msgspec.UnsetType = msgspec.UNSET


type CorporationsProjectsDetailConfigurationmanufactureitemOwnerEnum = Literal[
    "Any", "Corporation", "Character"
]


class CorporationsProjectsDetailConfigurationmanufactureitem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    docking_locations: (
        list[
            CorporationsProjectsDetailConfigurationmanufactureitemDockingLocationsItemOption1
            | CorporationsProjectsDetailConfigurationmanufactureitemDockingLocationsItemOption2
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    items: (
        list[
            CorporationsProjectsDetailConfigurationmanufactureitemItemsItemOption1
            | CorporationsProjectsDetailConfigurationmanufactureitemItemsItemOption2
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    owner: CorporationsProjectsDetailConfigurationmanufactureitemOwnerEnum


class GetCorporationsProjectsDetailResponseConfigurationOption10(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration:9",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    manufacture_item: (
        CorporationsProjectsDetailConfigurationmanufactureitem | msgspec.UnsetType
    ) = msgspec.UNSET


class CorporationsProjectsDetailConfigurationminematerialLocationsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/10/properties/mine_material/properties/locations/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    solar_system_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationminematerialLocationsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/10/properties/mine_material/properties/locations/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    constellation_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationminematerialLocationsItemOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/10/properties/mine_material/properties/locations/items:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    region_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationminematerialMaterialsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/10/properties/mine_material/properties/materials/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    type_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationminematerialMaterialsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/10/properties/mine_material/properties/materials/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    group_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationminematerial(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    locations: (
        list[
            CorporationsProjectsDetailConfigurationminematerialLocationsItemOption1
            | CorporationsProjectsDetailConfigurationminematerialLocationsItemOption2
            | CorporationsProjectsDetailConfigurationminematerialLocationsItemOption3
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    materials: (
        list[
            CorporationsProjectsDetailConfigurationminematerialMaterialsItemOption1
            | CorporationsProjectsDetailConfigurationminematerialMaterialsItemOption2
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET


class GetCorporationsProjectsDetailResponseConfigurationOption11(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration:10",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    mine_material: (
        CorporationsProjectsDetailConfigurationminematerial | msgspec.UnsetType
    ) = msgspec.UNSET


class CorporationsProjectsDetailConfigurationremoteboostshieldIdentitiesItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/11/properties/remote_boost_shield/properties/identities/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    character_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationremoteboostshieldIdentitiesItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/11/properties/remote_boost_shield/properties/identities/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    corporation_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationremoteboostshieldIdentitiesItemOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/11/properties/remote_boost_shield/properties/identities/items:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    alliance_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationremoteboostshieldIdentitiesItemOption4(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/11/properties/remote_boost_shield/properties/identities/items:3",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    faction_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationremoteboostshieldLocationsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/11/properties/remote_boost_shield/properties/locations/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    solar_system_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationremoteboostshieldLocationsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/11/properties/remote_boost_shield/properties/locations/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    constellation_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationremoteboostshieldLocationsItemOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/11/properties/remote_boost_shield/properties/locations/items:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    region_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationremoteboostshieldShipsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/11/properties/remote_boost_shield/properties/ships/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    type_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationremoteboostshieldShipsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/11/properties/remote_boost_shield/properties/ships/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    group_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationremoteboostshield(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    identities: (
        list[
            CorporationsProjectsDetailConfigurationremoteboostshieldIdentitiesItemOption1
            | CorporationsProjectsDetailConfigurationremoteboostshieldIdentitiesItemOption2
            | CorporationsProjectsDetailConfigurationremoteboostshieldIdentitiesItemOption3
            | CorporationsProjectsDetailConfigurationremoteboostshieldIdentitiesItemOption4
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    locations: (
        list[
            CorporationsProjectsDetailConfigurationremoteboostshieldLocationsItemOption1
            | CorporationsProjectsDetailConfigurationremoteboostshieldLocationsItemOption2
            | CorporationsProjectsDetailConfigurationremoteboostshieldLocationsItemOption3
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    ships: (
        list[
            CorporationsProjectsDetailConfigurationremoteboostshieldShipsItemOption1
            | CorporationsProjectsDetailConfigurationremoteboostshieldShipsItemOption2
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET


class GetCorporationsProjectsDetailResponseConfigurationOption12(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration:11",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    remote_boost_shield: (
        CorporationsProjectsDetailConfigurationremoteboostshield | msgspec.UnsetType
    ) = msgspec.UNSET


class CorporationsProjectsDetailConfigurationremoterepairarmorIdentitiesItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/12/properties/remote_repair_armor/properties/identities/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    character_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationremoterepairarmorIdentitiesItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/12/properties/remote_repair_armor/properties/identities/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    corporation_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationremoterepairarmorIdentitiesItemOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/12/properties/remote_repair_armor/properties/identities/items:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    alliance_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationremoterepairarmorIdentitiesItemOption4(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/12/properties/remote_repair_armor/properties/identities/items:3",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    faction_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationremoterepairarmorLocationsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/12/properties/remote_repair_armor/properties/locations/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    solar_system_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationremoterepairarmorLocationsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/12/properties/remote_repair_armor/properties/locations/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    constellation_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationremoterepairarmorLocationsItemOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/12/properties/remote_repair_armor/properties/locations/items:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    region_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationremoterepairarmorShipsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/12/properties/remote_repair_armor/properties/ships/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    type_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationremoterepairarmorShipsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/12/properties/remote_repair_armor/properties/ships/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    group_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationremoterepairarmor(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    identities: (
        list[
            CorporationsProjectsDetailConfigurationremoterepairarmorIdentitiesItemOption1
            | CorporationsProjectsDetailConfigurationremoterepairarmorIdentitiesItemOption2
            | CorporationsProjectsDetailConfigurationremoterepairarmorIdentitiesItemOption3
            | CorporationsProjectsDetailConfigurationremoterepairarmorIdentitiesItemOption4
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    locations: (
        list[
            CorporationsProjectsDetailConfigurationremoterepairarmorLocationsItemOption1
            | CorporationsProjectsDetailConfigurationremoterepairarmorLocationsItemOption2
            | CorporationsProjectsDetailConfigurationremoterepairarmorLocationsItemOption3
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    ships: (
        list[
            CorporationsProjectsDetailConfigurationremoterepairarmorShipsItemOption1
            | CorporationsProjectsDetailConfigurationremoterepairarmorShipsItemOption2
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET


class GetCorporationsProjectsDetailResponseConfigurationOption13(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration:12",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    remote_repair_armor: (
        CorporationsProjectsDetailConfigurationremoterepairarmor | msgspec.UnsetType
    ) = msgspec.UNSET


class CorporationsProjectsDetailConfigurationsalvagewreckLocationsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/13/properties/salvage_wreck/properties/locations/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    solar_system_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationsalvagewreckLocationsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/13/properties/salvage_wreck/properties/locations/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    constellation_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationsalvagewreckLocationsItemOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/13/properties/salvage_wreck/properties/locations/items:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    region_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationsalvagewreck(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    locations: (
        list[
            CorporationsProjectsDetailConfigurationsalvagewreckLocationsItemOption1
            | CorporationsProjectsDetailConfigurationsalvagewreckLocationsItemOption2
            | CorporationsProjectsDetailConfigurationsalvagewreckLocationsItemOption3
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET


class GetCorporationsProjectsDetailResponseConfigurationOption14(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration:13",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    salvage_wreck: (
        CorporationsProjectsDetailConfigurationsalvagewreck | msgspec.UnsetType
    ) = msgspec.UNSET


class CorporationsProjectsDetailConfigurationscansignatureLocationsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/14/properties/scan_signature/properties/locations/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    solar_system_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationscansignatureLocationsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/14/properties/scan_signature/properties/locations/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    constellation_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationscansignatureLocationsItemOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/14/properties/scan_signature/properties/locations/items:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    region_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationmatchersignature(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    signature_type_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationscansignature(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    locations: (
        list[
            CorporationsProjectsDetailConfigurationscansignatureLocationsItemOption1
            | CorporationsProjectsDetailConfigurationscansignatureLocationsItemOption2
            | CorporationsProjectsDetailConfigurationscansignatureLocationsItemOption3
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    signatures: (
        list[CorporationsProjectsDetailConfigurationmatchersignature]
        | msgspec.UnsetType
    ) = msgspec.UNSET


class GetCorporationsProjectsDetailResponseConfigurationOption15(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration:14",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    scan_signature: (
        CorporationsProjectsDetailConfigurationscansignature | msgspec.UnsetType
    ) = msgspec.UNSET


type CorporationsProjectsDetailConfigurationshipinsuranceConflictTypeEnum = Literal[
    "Any", "Pvp", "Pve"
]


class CorporationsProjectsDetailConfigurationshipinsuranceIdentitiesItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/15/properties/ship_insurance/properties/identities/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    character_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationshipinsuranceIdentitiesItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/15/properties/ship_insurance/properties/identities/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    corporation_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationshipinsuranceIdentitiesItemOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/15/properties/ship_insurance/properties/identities/items:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    alliance_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationshipinsuranceIdentitiesItemOption4(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/15/properties/ship_insurance/properties/identities/items:3",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    faction_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationshipinsuranceLocationsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/15/properties/ship_insurance/properties/locations/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    solar_system_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationshipinsuranceLocationsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/15/properties/ship_insurance/properties/locations/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    constellation_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationshipinsuranceLocationsItemOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/15/properties/ship_insurance/properties/locations/items:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    region_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationshipinsuranceShipsItemOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/15/properties/ship_insurance/properties/ships/items:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    type_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationshipinsuranceShipsItemOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration/oneOf/15/properties/ship_insurance/properties/ships/items:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    group_id: int | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailConfigurationshipinsurance(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    conflict_type: CorporationsProjectsDetailConfigurationshipinsuranceConflictTypeEnum
    identities: (
        list[
            CorporationsProjectsDetailConfigurationshipinsuranceIdentitiesItemOption1
            | CorporationsProjectsDetailConfigurationshipinsuranceIdentitiesItemOption2
            | CorporationsProjectsDetailConfigurationshipinsuranceIdentitiesItemOption3
            | CorporationsProjectsDetailConfigurationshipinsuranceIdentitiesItemOption4
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    locations: (
        list[
            CorporationsProjectsDetailConfigurationshipinsuranceLocationsItemOption1
            | CorporationsProjectsDetailConfigurationshipinsuranceLocationsItemOption2
            | CorporationsProjectsDetailConfigurationshipinsuranceLocationsItemOption3
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    reimburse_implants: bool
    ships: (
        list[
            CorporationsProjectsDetailConfigurationshipinsuranceShipsItemOption1
            | CorporationsProjectsDetailConfigurationshipinsuranceShipsItemOption2
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET


class GetCorporationsProjectsDetailResponseConfigurationOption16(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration:15",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    ship_insurance: (
        CorporationsProjectsDetailConfigurationshipinsurance | msgspec.UnsetType
    ) = msgspec.UNSET


class CorporationsProjectsDetailConfigurationunknown(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    data: object
    type: str


class GetCorporationsProjectsDetailResponseConfigurationOption17(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCorporationsProjectsDetail:200:properties/configuration:16",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCorporationsProjectsDetail."""

    unknown: CorporationsProjectsDetailConfigurationunknown | msgspec.UnsetType = (
        msgspec.UNSET
    )


class CorporationsProjectsDetailContribution(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    participation_limit: int | msgspec.UnsetType = msgspec.UNSET
    reward_per_contribution: float | msgspec.UnsetType = msgspec.UNSET
    submission_limit: int | msgspec.UnsetType = msgspec.UNSET
    submission_multiplier: float | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailCreator(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    id: int
    name: str


type CorporationsProjectsDetailDetailsCareerEnum = Literal[
    "Unspecified", "Explorer", "Industrialist", "Enforcer", "Soldier of Fortune"
]


class CorporationsProjectsDetailDetails(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    career: CorporationsProjectsDetailDetailsCareerEnum
    created: str
    description: str
    expires: str | msgspec.UnsetType = msgspec.UNSET
    finished: str | msgspec.UnsetType = msgspec.UNSET


class CorporationsProjectsDetailProgress(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    current: int
    desired: int


class CorporationsProjectsDetailReward(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    initial: float
    remaining: float


type GetCorporationsProjectsDetailResponseStateEnum = Literal[
    "Unspecified", "Active", "Closed", "Completed", "Expired", "Deleted"
]


class GetCorporationsProjectsDetailResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsDetail."""

    configuration: (
        GetCorporationsProjectsDetailResponseConfigurationOption1
        | GetCorporationsProjectsDetailResponseConfigurationOption2
        | GetCorporationsProjectsDetailResponseConfigurationOption3
        | GetCorporationsProjectsDetailResponseConfigurationOption4
        | GetCorporationsProjectsDetailResponseConfigurationOption5
        | GetCorporationsProjectsDetailResponseConfigurationOption6
        | GetCorporationsProjectsDetailResponseConfigurationOption7
        | GetCorporationsProjectsDetailResponseConfigurationOption8
        | GetCorporationsProjectsDetailResponseConfigurationOption9
        | GetCorporationsProjectsDetailResponseConfigurationOption10
        | GetCorporationsProjectsDetailResponseConfigurationOption11
        | GetCorporationsProjectsDetailResponseConfigurationOption12
        | GetCorporationsProjectsDetailResponseConfigurationOption13
        | GetCorporationsProjectsDetailResponseConfigurationOption14
        | GetCorporationsProjectsDetailResponseConfigurationOption15
        | GetCorporationsProjectsDetailResponseConfigurationOption16
        | GetCorporationsProjectsDetailResponseConfigurationOption17
    )
    contribution: CorporationsProjectsDetailContribution | msgspec.UnsetType = (
        msgspec.UNSET
    )
    creator: CorporationsProjectsDetailCreator
    details: CorporationsProjectsDetailDetails
    id: str
    last_modified: str
    name: str
    progress: CorporationsProjectsDetailProgress
    reward: CorporationsProjectsDetailReward | msgspec.UnsetType = msgspec.UNSET
    state: GetCorporationsProjectsDetailResponseStateEnum


type CorporationsProjectsDetailProjectStateEnum = Literal[
    "Unspecified", "Active", "Closed", "Completed", "Expired", "Deleted"
]


class CorporationsProjectsDetailProject(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsListing."""

    id: str
    last_modified: str
    name: str
    progress: CorporationsProjectsDetailProgress
    reward: CorporationsProjectsDetailReward | msgspec.UnsetType = msgspec.UNSET
    state: CorporationsProjectsDetailProjectStateEnum


class GetCorporationsProjectsListingResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsProjectsListing."""

    cursor: Cursor | msgspec.UnsetType = msgspec.UNSET
    projects: list[CorporationsProjectsDetailProject]


__all__ = [
    "CorporationsProjectsContributorsContributor",
    "CorporationsProjectsDetailConfigurationcapturefwcomplex",
    "CorporationsProjectsDetailConfigurationcapturefwcomplexLocationsItemOption1",
    "CorporationsProjectsDetailConfigurationcapturefwcomplexLocationsItemOption2",
    "CorporationsProjectsDetailConfigurationcapturefwcomplexLocationsItemOption3",
    "CorporationsProjectsDetailConfigurationdamageship",
    "CorporationsProjectsDetailConfigurationdamageshipIdentitiesItemOption1",
    "CorporationsProjectsDetailConfigurationdamageshipIdentitiesItemOption2",
    "CorporationsProjectsDetailConfigurationdamageshipIdentitiesItemOption3",
    "CorporationsProjectsDetailConfigurationdamageshipIdentitiesItemOption4",
    "CorporationsProjectsDetailConfigurationdamageshipLocationsItemOption1",
    "CorporationsProjectsDetailConfigurationdamageshipLocationsItemOption2",
    "CorporationsProjectsDetailConfigurationdamageshipLocationsItemOption3",
    "CorporationsProjectsDetailConfigurationdamageshipShipsItemOption1",
    "CorporationsProjectsDetailConfigurationdamageshipShipsItemOption2",
    "CorporationsProjectsDetailConfigurationdefendfwcomplex",
    "CorporationsProjectsDetailConfigurationdefendfwcomplexLocationsItemOption1",
    "CorporationsProjectsDetailConfigurationdefendfwcomplexLocationsItemOption2",
    "CorporationsProjectsDetailConfigurationdefendfwcomplexLocationsItemOption3",
    "CorporationsProjectsDetailConfigurationdeliveritem",
    "CorporationsProjectsDetailConfigurationdeliveritemDockingLocationsItemOption1",
    "CorporationsProjectsDetailConfigurationdeliveritemDockingLocationsItemOption2",
    "CorporationsProjectsDetailConfigurationdeliveritemItemsItemOption1",
    "CorporationsProjectsDetailConfigurationdeliveritemItemsItemOption2",
    "CorporationsProjectsDetailConfigurationdestroynpc",
    "CorporationsProjectsDetailConfigurationdestroynpcLocationsItemOption1",
    "CorporationsProjectsDetailConfigurationdestroynpcLocationsItemOption2",
    "CorporationsProjectsDetailConfigurationdestroynpcLocationsItemOption3",
    "CorporationsProjectsDetailConfigurationdestroyship",
    "CorporationsProjectsDetailConfigurationdestroyshipIdentitiesItemOption1",
    "CorporationsProjectsDetailConfigurationdestroyshipIdentitiesItemOption2",
    "CorporationsProjectsDetailConfigurationdestroyshipIdentitiesItemOption3",
    "CorporationsProjectsDetailConfigurationdestroyshipIdentitiesItemOption4",
    "CorporationsProjectsDetailConfigurationdestroyshipLocationsItemOption1",
    "CorporationsProjectsDetailConfigurationdestroyshipLocationsItemOption2",
    "CorporationsProjectsDetailConfigurationdestroyshipLocationsItemOption3",
    "CorporationsProjectsDetailConfigurationdestroyshipShipsItemOption1",
    "CorporationsProjectsDetailConfigurationdestroyshipShipsItemOption2",
    "CorporationsProjectsDetailConfigurationearnloyaltypoints",
    "CorporationsProjectsDetailConfigurationlostship",
    "CorporationsProjectsDetailConfigurationlostshipIdentitiesItemOption1",
    "CorporationsProjectsDetailConfigurationlostshipIdentitiesItemOption2",
    "CorporationsProjectsDetailConfigurationlostshipIdentitiesItemOption3",
    "CorporationsProjectsDetailConfigurationlostshipIdentitiesItemOption4",
    "CorporationsProjectsDetailConfigurationlostshipLocationsItemOption1",
    "CorporationsProjectsDetailConfigurationlostshipLocationsItemOption2",
    "CorporationsProjectsDetailConfigurationlostshipLocationsItemOption3",
    "CorporationsProjectsDetailConfigurationlostshipShipsItemOption1",
    "CorporationsProjectsDetailConfigurationlostshipShipsItemOption2",
    "CorporationsProjectsDetailConfigurationmanual",
    "CorporationsProjectsDetailConfigurationmanufactureitem",
    "CorporationsProjectsDetailConfigurationmanufactureitemDockingLocationsItemOption1",
    "CorporationsProjectsDetailConfigurationmanufactureitemDockingLocationsItemOption2",
    "CorporationsProjectsDetailConfigurationmanufactureitemItemsItemOption1",
    "CorporationsProjectsDetailConfigurationmanufactureitemItemsItemOption2",
    "CorporationsProjectsDetailConfigurationmanufactureitemOwnerEnum",
    "CorporationsProjectsDetailConfigurationmatcherarchetype",
    "CorporationsProjectsDetailConfigurationmatchercorporation",
    "CorporationsProjectsDetailConfigurationmatcherfaction",
    "CorporationsProjectsDetailConfigurationmatchersignature",
    "CorporationsProjectsDetailConfigurationminematerial",
    "CorporationsProjectsDetailConfigurationminematerialLocationsItemOption1",
    "CorporationsProjectsDetailConfigurationminematerialLocationsItemOption2",
    "CorporationsProjectsDetailConfigurationminematerialLocationsItemOption3",
    "CorporationsProjectsDetailConfigurationminematerialMaterialsItemOption1",
    "CorporationsProjectsDetailConfigurationminematerialMaterialsItemOption2",
    "CorporationsProjectsDetailConfigurationremoteboostshield",
    "CorporationsProjectsDetailConfigurationremoteboostshieldIdentitiesItemOption1",
    "CorporationsProjectsDetailConfigurationremoteboostshieldIdentitiesItemOption2",
    "CorporationsProjectsDetailConfigurationremoteboostshieldIdentitiesItemOption3",
    "CorporationsProjectsDetailConfigurationremoteboostshieldIdentitiesItemOption4",
    "CorporationsProjectsDetailConfigurationremoteboostshieldLocationsItemOption1",
    "CorporationsProjectsDetailConfigurationremoteboostshieldLocationsItemOption2",
    "CorporationsProjectsDetailConfigurationremoteboostshieldLocationsItemOption3",
    "CorporationsProjectsDetailConfigurationremoteboostshieldShipsItemOption1",
    "CorporationsProjectsDetailConfigurationremoteboostshieldShipsItemOption2",
    "CorporationsProjectsDetailConfigurationremoterepairarmor",
    "CorporationsProjectsDetailConfigurationremoterepairarmorIdentitiesItemOption1",
    "CorporationsProjectsDetailConfigurationremoterepairarmorIdentitiesItemOption2",
    "CorporationsProjectsDetailConfigurationremoterepairarmorIdentitiesItemOption3",
    "CorporationsProjectsDetailConfigurationremoterepairarmorIdentitiesItemOption4",
    "CorporationsProjectsDetailConfigurationremoterepairarmorLocationsItemOption1",
    "CorporationsProjectsDetailConfigurationremoterepairarmorLocationsItemOption2",
    "CorporationsProjectsDetailConfigurationremoterepairarmorLocationsItemOption3",
    "CorporationsProjectsDetailConfigurationremoterepairarmorShipsItemOption1",
    "CorporationsProjectsDetailConfigurationremoterepairarmorShipsItemOption2",
    "CorporationsProjectsDetailConfigurationsalvagewreck",
    "CorporationsProjectsDetailConfigurationsalvagewreckLocationsItemOption1",
    "CorporationsProjectsDetailConfigurationsalvagewreckLocationsItemOption2",
    "CorporationsProjectsDetailConfigurationsalvagewreckLocationsItemOption3",
    "CorporationsProjectsDetailConfigurationscansignature",
    "CorporationsProjectsDetailConfigurationscansignatureLocationsItemOption1",
    "CorporationsProjectsDetailConfigurationscansignatureLocationsItemOption2",
    "CorporationsProjectsDetailConfigurationscansignatureLocationsItemOption3",
    "CorporationsProjectsDetailConfigurationshipinsurance",
    "CorporationsProjectsDetailConfigurationshipinsuranceConflictTypeEnum",
    "CorporationsProjectsDetailConfigurationshipinsuranceIdentitiesItemOption1",
    "CorporationsProjectsDetailConfigurationshipinsuranceIdentitiesItemOption2",
    "CorporationsProjectsDetailConfigurationshipinsuranceIdentitiesItemOption3",
    "CorporationsProjectsDetailConfigurationshipinsuranceIdentitiesItemOption4",
    "CorporationsProjectsDetailConfigurationshipinsuranceLocationsItemOption1",
    "CorporationsProjectsDetailConfigurationshipinsuranceLocationsItemOption2",
    "CorporationsProjectsDetailConfigurationshipinsuranceLocationsItemOption3",
    "CorporationsProjectsDetailConfigurationshipinsuranceShipsItemOption1",
    "CorporationsProjectsDetailConfigurationshipinsuranceShipsItemOption2",
    "CorporationsProjectsDetailConfigurationunknown",
    "CorporationsProjectsDetailContribution",
    "CorporationsProjectsDetailCreator",
    "CorporationsProjectsDetailDetails",
    "CorporationsProjectsDetailDetailsCareerEnum",
    "CorporationsProjectsDetailProgress",
    "CorporationsProjectsDetailProject",
    "CorporationsProjectsDetailProjectStateEnum",
    "CorporationsProjectsDetailReward",
    "Cursor",
    "GetCorporationsProjectsContributionResponse",
    "GetCorporationsProjectsContributorsResponse",
    "GetCorporationsProjectsDetailResponse",
    "GetCorporationsProjectsDetailResponseConfigurationOption1",
    "GetCorporationsProjectsDetailResponseConfigurationOption2",
    "GetCorporationsProjectsDetailResponseConfigurationOption3",
    "GetCorporationsProjectsDetailResponseConfigurationOption4",
    "GetCorporationsProjectsDetailResponseConfigurationOption5",
    "GetCorporationsProjectsDetailResponseConfigurationOption6",
    "GetCorporationsProjectsDetailResponseConfigurationOption7",
    "GetCorporationsProjectsDetailResponseConfigurationOption8",
    "GetCorporationsProjectsDetailResponseConfigurationOption9",
    "GetCorporationsProjectsDetailResponseConfigurationOption10",
    "GetCorporationsProjectsDetailResponseConfigurationOption11",
    "GetCorporationsProjectsDetailResponseConfigurationOption12",
    "GetCorporationsProjectsDetailResponseConfigurationOption13",
    "GetCorporationsProjectsDetailResponseConfigurationOption14",
    "GetCorporationsProjectsDetailResponseConfigurationOption15",
    "GetCorporationsProjectsDetailResponseConfigurationOption16",
    "GetCorporationsProjectsDetailResponseConfigurationOption17",
    "GetCorporationsProjectsDetailResponseStateEnum",
    "GetCorporationsProjectsListingResponse",
]
