"""Generated response models for Access List."""

from typing import Literal

import msgspec

type CharactersAccessListsDetailAllianceentryAccessEnum = Literal[
    "Unspecified", "Allowed", "Blocked", "Manager", "Admin"
]


class CharactersAccessListsDetailAllianceentry(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersAccessListsDetail."""

    access: CharactersAccessListsDetailAllianceentryAccessEnum
    alliance_id: int


type CharactersAccessListsDetailCharacterentryAccessEnum = Literal[
    "Unspecified", "Allowed", "Blocked", "Manager", "Admin"
]


class CharactersAccessListsDetailCharacterentry(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersAccessListsDetail."""

    access: CharactersAccessListsDetailCharacterentryAccessEnum
    character_id: int


type CharactersAccessListsDetailCorporationentryAccessEnum = Literal[
    "Unspecified", "Allowed", "Blocked", "Manager", "Admin"
]


class CharactersAccessListsDetailCorporationentry(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersAccessListsDetail."""

    access: CharactersAccessListsDetailCorporationentryAccessEnum
    corporation_id: int


class CharactersAccessListsDetailMembership(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersAccessListsDetail."""

    alliances: list[CharactersAccessListsDetailAllianceentry]
    allow_everyone: bool
    characters: list[CharactersAccessListsDetailCharacterentry]
    corporations: list[CharactersAccessListsDetailCorporationentry]


class GetCharactersAccessListsDetailResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersAccessListsDetail."""

    description: str
    id: int
    membership: CharactersAccessListsDetailMembership
    name: str


class CharactersAccessListsListingAccesslist(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersAccessListsListing."""

    id: int


class GetCharactersAccessListsListingResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersAccessListsListing."""

    access_lists: list[CharactersAccessListsListingAccesslist]


__all__ = [
    "CharactersAccessListsDetailAllianceentry",
    "CharactersAccessListsDetailAllianceentryAccessEnum",
    "CharactersAccessListsDetailCharacterentry",
    "CharactersAccessListsDetailCharacterentryAccessEnum",
    "CharactersAccessListsDetailCorporationentry",
    "CharactersAccessListsDetailCorporationentryAccessEnum",
    "CharactersAccessListsDetailMembership",
    "CharactersAccessListsListingAccesslist",
    "GetCharactersAccessListsDetailResponse",
    "GetCharactersAccessListsListingResponse",
]
