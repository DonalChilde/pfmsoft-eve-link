"""Generated response models for Search."""

import msgspec


class GetCharactersCharacterIdSearchResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdSearch."""

    agent: list[int] | msgspec.UnsetType = msgspec.UNSET
    alliance: list[int] | msgspec.UnsetType = msgspec.UNSET
    character: list[int] | msgspec.UnsetType = msgspec.UNSET
    constellation: list[int] | msgspec.UnsetType = msgspec.UNSET
    corporation: list[int] | msgspec.UnsetType = msgspec.UNSET
    faction: list[int] | msgspec.UnsetType = msgspec.UNSET
    inventory_type: list[int] | msgspec.UnsetType = msgspec.UNSET
    region: list[int] | msgspec.UnsetType = msgspec.UNSET
    solar_system: list[int] | msgspec.UnsetType = msgspec.UNSET
    station: list[int] | msgspec.UnsetType = msgspec.UNSET
    structure: list[int] | msgspec.UnsetType = msgspec.UNSET


__all__ = [
    "GetCharactersCharacterIdSearchResponse",
]
