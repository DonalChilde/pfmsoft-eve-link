"""Generated response models for Fleets."""

from typing import Literal

import msgspec

type DeleteFleetsFleetIdMembersMemberIdResponse = None

type DeleteFleetsFleetIdSquadsSquadIdResponse = None

type DeleteFleetsFleetIdWingsWingIdResponse = None

type GetCharactersCharacterIdFleetResponseRoleEnum = Literal[
    "fleet_commander", "squad_commander", "squad_member", "wing_commander"
]


class GetCharactersCharacterIdFleetResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdFleet."""

    fleet_boss_id: int
    fleet_id: int
    role: GetCharactersCharacterIdFleetResponseRoleEnum
    squad_id: int
    wing_id: int


type GetFleetsFleetIdMembersResponseItemRoleEnum = Literal[
    "fleet_commander", "wing_commander", "squad_commander", "squad_member"
]


class GetFleetsFleetIdMembersResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFleetsFleetIdMembers."""

    character_id: int
    join_time: str
    role: GetFleetsFleetIdMembersResponseItemRoleEnum
    role_name: str
    ship_type_id: int
    solar_system_id: int
    squad_id: int
    station_id: int | msgspec.UnsetType = msgspec.UNSET
    takes_fleet_warp: bool
    wing_id: int


type GetFleetsFleetIdMembersResponse = list[GetFleetsFleetIdMembersResponseItem]


class GetFleetsFleetIdResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFleetsFleetId."""

    is_free_move: bool
    is_registered: bool
    is_voice_enabled: bool
    motd: str


class GetFleetsFleetIdWingsResponseItemSquadsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFleetsFleetIdWings.

    squad object
    """

    id: int
    name: str


class GetFleetsFleetIdWingsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFleetsFleetIdWings."""

    id: int
    name: str
    squads: list[GetFleetsFleetIdWingsResponseItemSquadsItem]


type GetFleetsFleetIdWingsResponse = list[GetFleetsFleetIdWingsResponseItem]

type PostFleetsFleetIdMembersResponse = None


class PostFleetsFleetIdWingsResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostFleetsFleetIdWings.

    201 created object
    """

    wing_id: int


class PostFleetsFleetIdWingsWingIdSquadsResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostFleetsFleetIdWingsWingIdSquads.

    201 created object
    """

    squad_id: int


type PutFleetsFleetIdMembersMemberIdResponse = None

type PutFleetsFleetIdResponse = None

type PutFleetsFleetIdSquadsSquadIdResponse = None

type PutFleetsFleetIdWingsWingIdResponse = None

__all__ = [
    "DeleteFleetsFleetIdMembersMemberIdResponse",
    "DeleteFleetsFleetIdSquadsSquadIdResponse",
    "DeleteFleetsFleetIdWingsWingIdResponse",
    "GetCharactersCharacterIdFleetResponse",
    "GetCharactersCharacterIdFleetResponseRoleEnum",
    "GetFleetsFleetIdMembersResponse",
    "GetFleetsFleetIdMembersResponseItem",
    "GetFleetsFleetIdMembersResponseItemRoleEnum",
    "GetFleetsFleetIdResponse",
    "GetFleetsFleetIdWingsResponse",
    "GetFleetsFleetIdWingsResponseItem",
    "GetFleetsFleetIdWingsResponseItemSquadsItem",
    "PostFleetsFleetIdMembersResponse",
    "PostFleetsFleetIdWingsResponse",
    "PostFleetsFleetIdWingsWingIdSquadsResponse",
    "PutFleetsFleetIdMembersMemberIdResponse",
    "PutFleetsFleetIdResponse",
    "PutFleetsFleetIdSquadsSquadIdResponse",
    "PutFleetsFleetIdWingsWingIdResponse",
]
