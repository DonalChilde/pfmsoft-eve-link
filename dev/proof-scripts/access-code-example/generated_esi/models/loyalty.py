"""Generated response models for Loyalty."""

import msgspec


class GetCharactersCharacterIdLoyaltyPointsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdLoyaltyPoints."""

    corporation_id: int
    loyalty_points: int


type GetCharactersCharacterIdLoyaltyPointsResponse = list[
    GetCharactersCharacterIdLoyaltyPointsResponseItem
]


class GetLoyaltyStoresCorporationIdOffersResponseItemRequiredItemsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetLoyaltyStoresCorporationIdOffers.

    required_item object
    """

    quantity: int
    type_id: int


class GetLoyaltyStoresCorporationIdOffersResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetLoyaltyStoresCorporationIdOffers."""

    ak_cost: int | msgspec.UnsetType = msgspec.UNSET
    isk_cost: int
    lp_cost: int
    offer_id: int
    quantity: int
    required_items: list[
        GetLoyaltyStoresCorporationIdOffersResponseItemRequiredItemsItem
    ]
    type_id: int


type GetLoyaltyStoresCorporationIdOffersResponse = list[
    GetLoyaltyStoresCorporationIdOffersResponseItem
]

__all__ = [
    "GetCharactersCharacterIdLoyaltyPointsResponse",
    "GetCharactersCharacterIdLoyaltyPointsResponseItem",
    "GetLoyaltyStoresCorporationIdOffersResponse",
    "GetLoyaltyStoresCorporationIdOffersResponseItem",
    "GetLoyaltyStoresCorporationIdOffersResponseItemRequiredItemsItem",
]
