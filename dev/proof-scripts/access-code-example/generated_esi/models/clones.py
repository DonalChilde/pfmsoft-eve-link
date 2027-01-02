"""Generated response models for Clones."""

from typing import Literal

import msgspec

type GetCharactersCharacterIdClonesResponseHomeLocationLocationTypeEnum = Literal[
    "station", "structure"
]


class GetCharactersCharacterIdClonesResponseHomeLocation(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdClones."""

    location_id: int | msgspec.UnsetType = msgspec.UNSET
    location_type: (
        GetCharactersCharacterIdClonesResponseHomeLocationLocationTypeEnum
        | msgspec.UnsetType
    ) = msgspec.UNSET


type GetCharactersCharacterIdClonesResponseJumpClonesItemLocationTypeEnum = Literal[
    "station", "structure"
]


class GetCharactersCharacterIdClonesResponseJumpClonesItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdClones.

    jump_clone object
    """

    implants: list[int]
    jump_clone_id: int
    location_id: int
    location_type: GetCharactersCharacterIdClonesResponseJumpClonesItemLocationTypeEnum
    name: str | msgspec.UnsetType = msgspec.UNSET


class GetCharactersCharacterIdClonesResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdClones."""

    home_location: (
        GetCharactersCharacterIdClonesResponseHomeLocation | msgspec.UnsetType
    ) = msgspec.UNSET
    jump_clones: list[GetCharactersCharacterIdClonesResponseJumpClonesItem]
    last_clone_jump_date: str | msgspec.UnsetType = msgspec.UNSET
    last_station_change_date: str | msgspec.UnsetType = msgspec.UNSET


type GetCharactersCharacterIdImplantsResponse = list[int]

__all__ = [
    "GetCharactersCharacterIdClonesResponse",
    "GetCharactersCharacterIdClonesResponseHomeLocation",
    "GetCharactersCharacterIdClonesResponseHomeLocationLocationTypeEnum",
    "GetCharactersCharacterIdClonesResponseJumpClonesItem",
    "GetCharactersCharacterIdClonesResponseJumpClonesItemLocationTypeEnum",
    "GetCharactersCharacterIdImplantsResponse",
]
