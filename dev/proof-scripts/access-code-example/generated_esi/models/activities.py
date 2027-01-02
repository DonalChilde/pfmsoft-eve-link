"""Generated response models for Activities."""

from typing import Literal

import msgspec

type GetCharactersMercenaryTacticalOperationsDetailResponseStateEnum = Literal[
    "Unspecified", "Available", "Started", "Completed", "Expired", "Removed"
]


class GetCharactersMercenaryTacticalOperationsDetailResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersMercenaryTacticalOperationsDetail."""

    dungeon_type_id: int
    expires: str
    id: str
    mercenary_den_id: int
    state: GetCharactersMercenaryTacticalOperationsDetailResponseStateEnum


class CharactersMercenaryTacticalOperationsListingOperation(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersMercenaryTacticalOperationsListing."""

    id: str
    mercenary_den_id: int


class GetCharactersMercenaryTacticalOperationsListingResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersMercenaryTacticalOperationsListing."""

    operations: list[CharactersMercenaryTacticalOperationsListingOperation]


class SkyhooksRaidableTheftvulnerability(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetSkyhooksRaidable."""

    end: str
    start: str


class SkyhooksRaidableVulnerableskyhook(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetSkyhooksRaidable."""

    planet_id: int
    solar_system_id: int
    theft_vulnerability: SkyhooksRaidableTheftvulnerability


class GetSkyhooksRaidableResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetSkyhooksRaidable."""

    skyhooks: list[SkyhooksRaidableVulnerableskyhook]


__all__ = [
    "CharactersMercenaryTacticalOperationsListingOperation",
    "GetCharactersMercenaryTacticalOperationsDetailResponse",
    "GetCharactersMercenaryTacticalOperationsDetailResponseStateEnum",
    "GetCharactersMercenaryTacticalOperationsListingResponse",
    "GetSkyhooksRaidableResponse",
    "SkyhooksRaidableTheftvulnerability",
    "SkyhooksRaidableVulnerableskyhook",
]
