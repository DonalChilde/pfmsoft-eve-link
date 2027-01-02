"""Generated response models for Location."""

import msgspec


class GetCharactersCharacterIdLocationResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdLocation."""

    solar_system_id: int
    station_id: int | msgspec.UnsetType = msgspec.UNSET
    structure_id: int | msgspec.UnsetType = msgspec.UNSET


class GetCharactersCharacterIdOnlineResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdOnline."""

    last_login: str | msgspec.UnsetType = msgspec.UNSET
    last_logout: str | msgspec.UnsetType = msgspec.UNSET
    logins: int | msgspec.UnsetType = msgspec.UNSET
    online: bool


class GetCharactersCharacterIdShipResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdShip."""

    ship_item_id: int
    ship_name: str
    ship_type_id: int


__all__ = [
    "GetCharactersCharacterIdLocationResponse",
    "GetCharactersCharacterIdOnlineResponse",
    "GetCharactersCharacterIdShipResponse",
]
