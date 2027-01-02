"""Generated response models for Paragon Hub."""

from typing import Literal

import msgspec


class Cursor(msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True):
    """Response object for GetCharactersParagonHubSkinr."""

    after: str | msgspec.UnsetType = msgspec.UNSET
    before: str | msgspec.UnsetType = msgspec.UNSET


class CharactersParagonHubSkinrItemPriceOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCharactersParagonHubSkinr:200:properties/listings/items/properties/price:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCharactersParagonHubSkinr."""

    isk: float | msgspec.UnsetType = msgspec.UNSET


class CharactersParagonHubSkinrItemPriceOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCharactersParagonHubSkinr:200:properties/listings/items/properties/price:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCharactersParagonHubSkinr."""

    plex: int | msgspec.UnsetType = msgspec.UNSET


type CharactersParagonHubSkinrItemStateEnum = Literal[
    "listed", "sold_out", "expired", "removed"
]


class CharactersParagonHubSkinrItemTargetOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCharactersParagonHubSkinr:200:properties/listings/items/properties/target:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCharactersParagonHubSkinr."""

    character_id: int | msgspec.UnsetType = msgspec.UNSET


class CharactersParagonHubSkinrItemTargetOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCharactersParagonHubSkinr:200:properties/listings/items/properties/target:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCharactersParagonHubSkinr."""

    corporation_id: int | msgspec.UnsetType = msgspec.UNSET


class CharactersParagonHubSkinrItemTargetOption3(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCharactersParagonHubSkinr:200:properties/listings/items/properties/target:2",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCharactersParagonHubSkinr."""

    alliance_id: int | msgspec.UnsetType = msgspec.UNSET


class CharactersParagonHubSkinrItemTargetOption4(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCharactersParagonHubSkinr:200:properties/listings/items/properties/target:3",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCharactersParagonHubSkinr."""

    public: bool | msgspec.UnsetType = msgspec.UNSET


class CharactersParagonHubSkinrItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersParagonHubSkinr."""

    created: str
    expires: str
    id: str
    last_modified: str
    price: (
        CharactersParagonHubSkinrItemPriceOption1
        | CharactersParagonHubSkinrItemPriceOption2
    )
    quantity: int
    seller_id: int
    skinr_id: str
    state: CharactersParagonHubSkinrItemStateEnum
    target: (
        CharactersParagonHubSkinrItemTargetOption1
        | CharactersParagonHubSkinrItemTargetOption2
        | CharactersParagonHubSkinrItemTargetOption3
        | CharactersParagonHubSkinrItemTargetOption4
    )


class GetCharactersParagonHubSkinrResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersParagonHubSkinr."""

    cursor: Cursor | msgspec.UnsetType = msgspec.UNSET
    listings: list[CharactersParagonHubSkinrItem]


class ParagonHubSkinrInternalItemPriceOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetParagonHubSkinrAlliances:200:properties/listings/items/properties/price:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetParagonHubSkinrAlliances."""

    isk: float | msgspec.UnsetType = msgspec.UNSET


class ParagonHubSkinrInternalItemPriceOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetParagonHubSkinrAlliances:200:properties/listings/items/properties/price:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetParagonHubSkinrAlliances."""

    plex: int | msgspec.UnsetType = msgspec.UNSET


type ParagonHubSkinrInternalItemStateEnum = Literal[
    "listed", "sold_out", "expired", "removed"
]


class ParagonHubSkinrInternalItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetParagonHubSkinrAlliances."""

    created: str
    expires: str
    id: str
    last_modified: str
    price: (
        ParagonHubSkinrInternalItemPriceOption1
        | ParagonHubSkinrInternalItemPriceOption2
    )
    quantity: int
    seller_id: int
    skinr_id: str
    state: ParagonHubSkinrInternalItemStateEnum


class GetParagonHubSkinrAlliancesResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetParagonHubSkinrAlliances."""

    cursor: Cursor | msgspec.UnsetType = msgspec.UNSET
    listings: list[ParagonHubSkinrInternalItem]


class GetParagonHubSkinrCharactersResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetParagonHubSkinrCharacters."""

    cursor: Cursor | msgspec.UnsetType = msgspec.UNSET
    listings: list[ParagonHubSkinrInternalItem]


class GetParagonHubSkinrCorporationsResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetParagonHubSkinrCorporations."""

    cursor: Cursor | msgspec.UnsetType = msgspec.UNSET
    listings: list[ParagonHubSkinrInternalItem]


class GetParagonHubSkinrResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetParagonHubSkinr."""

    cursor: Cursor | msgspec.UnsetType = msgspec.UNSET
    listings: list[ParagonHubSkinrInternalItem]


__all__ = [
    "CharactersParagonHubSkinrItem",
    "CharactersParagonHubSkinrItemPriceOption1",
    "CharactersParagonHubSkinrItemPriceOption2",
    "CharactersParagonHubSkinrItemStateEnum",
    "CharactersParagonHubSkinrItemTargetOption1",
    "CharactersParagonHubSkinrItemTargetOption2",
    "CharactersParagonHubSkinrItemTargetOption3",
    "CharactersParagonHubSkinrItemTargetOption4",
    "Cursor",
    "GetCharactersParagonHubSkinrResponse",
    "GetParagonHubSkinrAlliancesResponse",
    "GetParagonHubSkinrCharactersResponse",
    "GetParagonHubSkinrCorporationsResponse",
    "GetParagonHubSkinrResponse",
    "ParagonHubSkinrInternalItem",
    "ParagonHubSkinrInternalItemPriceOption1",
    "ParagonHubSkinrInternalItemPriceOption2",
    "ParagonHubSkinrInternalItemStateEnum",
]
