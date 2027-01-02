"""Generated response models for Fittings."""

from typing import Literal

import msgspec

type DeleteCharactersCharacterIdFittingsFittingIdResponse = None

type GetCharactersCharacterIdFittingsResponseItemItemsItemFlagEnum = Literal[
    "Cargo",
    "DroneBay",
    "FighterBay",
    "HiSlot0",
    "HiSlot1",
    "HiSlot2",
    "HiSlot3",
    "HiSlot4",
    "HiSlot5",
    "HiSlot6",
    "HiSlot7",
    "Invalid",
    "LoSlot0",
    "LoSlot1",
    "LoSlot2",
    "LoSlot3",
    "LoSlot4",
    "LoSlot5",
    "LoSlot6",
    "LoSlot7",
    "MedSlot0",
    "MedSlot1",
    "MedSlot2",
    "MedSlot3",
    "MedSlot4",
    "MedSlot5",
    "MedSlot6",
    "MedSlot7",
    "RigSlot0",
    "RigSlot1",
    "RigSlot2",
    "ServiceSlot0",
    "ServiceSlot1",
    "ServiceSlot2",
    "ServiceSlot3",
    "ServiceSlot4",
    "ServiceSlot5",
    "ServiceSlot6",
    "ServiceSlot7",
    "SubSystemSlot0",
    "SubSystemSlot1",
    "SubSystemSlot2",
    "SubSystemSlot3",
]


class GetCharactersCharacterIdFittingsResponseItemItemsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdFittings.

    item object
    """

    flag: GetCharactersCharacterIdFittingsResponseItemItemsItemFlagEnum
    quantity: int
    type_id: int


class GetCharactersCharacterIdFittingsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdFittings."""

    description: str
    fitting_id: int
    items: list[GetCharactersCharacterIdFittingsResponseItemItemsItem]
    name: str
    ship_type_id: int


type GetCharactersCharacterIdFittingsResponse = list[
    GetCharactersCharacterIdFittingsResponseItem
]


class PostCharactersCharacterIdFittingsResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostCharactersCharacterIdFittings.

    201 created object
    """

    fitting_id: int


__all__ = [
    "DeleteCharactersCharacterIdFittingsFittingIdResponse",
    "GetCharactersCharacterIdFittingsResponse",
    "GetCharactersCharacterIdFittingsResponseItem",
    "GetCharactersCharacterIdFittingsResponseItemItemsItem",
    "GetCharactersCharacterIdFittingsResponseItemItemsItemFlagEnum",
    "PostCharactersCharacterIdFittingsResponse",
]
