"""Generated response models for Market."""

from typing import Literal

import msgspec

type GetCharactersCharacterIdOrdersHistoryResponseItemRangeEnum = Literal[
    "1", "10", "2", "20", "3", "30", "4", "40", "5", "region", "solarsystem", "station"
]

type GetCharactersCharacterIdOrdersHistoryResponseItemStateEnum = Literal[
    "cancelled", "expired"
]


class GetCharactersCharacterIdOrdersHistoryResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdOrdersHistory."""

    duration: int
    escrow: float | msgspec.UnsetType = msgspec.UNSET
    is_buy_order: bool | msgspec.UnsetType = msgspec.UNSET
    is_corporation: bool
    issued: str
    location_id: int
    min_volume: int | msgspec.UnsetType = msgspec.UNSET
    order_id: int
    price: float
    range: GetCharactersCharacterIdOrdersHistoryResponseItemRangeEnum
    region_id: int
    state: GetCharactersCharacterIdOrdersHistoryResponseItemStateEnum
    type_id: int
    volume_remain: int
    volume_total: int


type GetCharactersCharacterIdOrdersHistoryResponse = list[
    GetCharactersCharacterIdOrdersHistoryResponseItem
]

type GetCharactersCharacterIdOrdersResponseItemRangeEnum = Literal[
    "1", "10", "2", "20", "3", "30", "4", "40", "5", "region", "solarsystem", "station"
]


class GetCharactersCharacterIdOrdersResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdOrders."""

    duration: int
    escrow: float | msgspec.UnsetType = msgspec.UNSET
    is_buy_order: bool | msgspec.UnsetType = msgspec.UNSET
    is_corporation: bool
    issued: str
    location_id: int
    min_volume: int | msgspec.UnsetType = msgspec.UNSET
    order_id: int
    price: float
    range: GetCharactersCharacterIdOrdersResponseItemRangeEnum
    region_id: int
    type_id: int
    volume_remain: int
    volume_total: int


type GetCharactersCharacterIdOrdersResponse = list[
    GetCharactersCharacterIdOrdersResponseItem
]

type GetCorporationsCorporationIdOrdersHistoryResponseItemRangeEnum = Literal[
    "1", "10", "2", "20", "3", "30", "4", "40", "5", "region", "solarsystem", "station"
]

type GetCorporationsCorporationIdOrdersHistoryResponseItemStateEnum = Literal[
    "cancelled", "expired"
]


class GetCorporationsCorporationIdOrdersHistoryResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdOrdersHistory."""

    duration: int
    escrow: float | msgspec.UnsetType = msgspec.UNSET
    is_buy_order: bool | msgspec.UnsetType = msgspec.UNSET
    issued: str
    issued_by: int | msgspec.UnsetType = msgspec.UNSET
    location_id: int
    min_volume: int | msgspec.UnsetType = msgspec.UNSET
    order_id: int
    price: float
    range: GetCorporationsCorporationIdOrdersHistoryResponseItemRangeEnum
    region_id: int
    state: GetCorporationsCorporationIdOrdersHistoryResponseItemStateEnum
    type_id: int
    volume_remain: int
    volume_total: int
    wallet_division: int


type GetCorporationsCorporationIdOrdersHistoryResponse = list[
    GetCorporationsCorporationIdOrdersHistoryResponseItem
]

type GetCorporationsCorporationIdOrdersResponseItemRangeEnum = Literal[
    "1", "10", "2", "20", "3", "30", "4", "40", "5", "region", "solarsystem", "station"
]


class GetCorporationsCorporationIdOrdersResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdOrders."""

    duration: int
    escrow: float | msgspec.UnsetType = msgspec.UNSET
    is_buy_order: bool | msgspec.UnsetType = msgspec.UNSET
    issued: str
    issued_by: int
    location_id: int
    min_volume: int | msgspec.UnsetType = msgspec.UNSET
    order_id: int
    price: float
    range: GetCorporationsCorporationIdOrdersResponseItemRangeEnum
    region_id: int
    type_id: int
    volume_remain: int
    volume_total: int
    wallet_division: int


type GetCorporationsCorporationIdOrdersResponse = list[
    GetCorporationsCorporationIdOrdersResponseItem
]


class GetMarketsGroupsMarketGroupIdResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetMarketsGroupsMarketGroupId."""

    description: str
    market_group_id: int
    name: str
    parent_group_id: int | msgspec.UnsetType = msgspec.UNSET
    types: list[int]


type GetMarketsGroupsResponse = list[int]


class GetMarketsPricesResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetMarketsPrices."""

    adjusted_price: float | msgspec.UnsetType = msgspec.UNSET
    average_price: float | msgspec.UnsetType = msgspec.UNSET
    type_id: int


type GetMarketsPricesResponse = list[GetMarketsPricesResponseItem]


class GetMarketsRegionIdHistoryResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetMarketsRegionIdHistory."""

    average: float
    date: str
    highest: float
    lowest: float
    order_count: int
    volume: int


type GetMarketsRegionIdHistoryResponse = list[GetMarketsRegionIdHistoryResponseItem]

type GetMarketsRegionIdOrdersResponseItemRangeEnum = Literal[
    "station", "region", "solarsystem", "1", "2", "3", "4", "5", "10", "20", "30", "40"
]


class GetMarketsRegionIdOrdersResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetMarketsRegionIdOrders."""

    duration: int
    is_buy_order: bool
    issued: str
    location_id: int
    min_volume: int
    order_id: int
    price: float
    range: GetMarketsRegionIdOrdersResponseItemRangeEnum
    system_id: int
    type_id: int
    volume_remain: int
    volume_total: int


type GetMarketsRegionIdOrdersResponse = list[GetMarketsRegionIdOrdersResponseItem]

type GetMarketsRegionIdTypesResponse = list[int]

type GetMarketsStructuresStructureIdResponseItemRangeEnum = Literal[
    "station", "region", "solarsystem", "1", "2", "3", "4", "5", "10", "20", "30", "40"
]


class GetMarketsStructuresStructureIdResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetMarketsStructuresStructureId."""

    duration: int
    is_buy_order: bool
    issued: str
    location_id: int
    min_volume: int
    order_id: int
    price: float
    range: GetMarketsStructuresStructureIdResponseItemRangeEnum
    type_id: int
    volume_remain: int
    volume_total: int


type GetMarketsStructuresStructureIdResponse = list[
    GetMarketsStructuresStructureIdResponseItem
]

__all__ = [
    "GetCharactersCharacterIdOrdersHistoryResponse",
    "GetCharactersCharacterIdOrdersHistoryResponseItem",
    "GetCharactersCharacterIdOrdersHistoryResponseItemRangeEnum",
    "GetCharactersCharacterIdOrdersHistoryResponseItemStateEnum",
    "GetCharactersCharacterIdOrdersResponse",
    "GetCharactersCharacterIdOrdersResponseItem",
    "GetCharactersCharacterIdOrdersResponseItemRangeEnum",
    "GetCorporationsCorporationIdOrdersHistoryResponse",
    "GetCorporationsCorporationIdOrdersHistoryResponseItem",
    "GetCorporationsCorporationIdOrdersHistoryResponseItemRangeEnum",
    "GetCorporationsCorporationIdOrdersHistoryResponseItemStateEnum",
    "GetCorporationsCorporationIdOrdersResponse",
    "GetCorporationsCorporationIdOrdersResponseItem",
    "GetCorporationsCorporationIdOrdersResponseItemRangeEnum",
    "GetMarketsGroupsMarketGroupIdResponse",
    "GetMarketsGroupsResponse",
    "GetMarketsPricesResponse",
    "GetMarketsPricesResponseItem",
    "GetMarketsRegionIdHistoryResponse",
    "GetMarketsRegionIdHistoryResponseItem",
    "GetMarketsRegionIdOrdersResponse",
    "GetMarketsRegionIdOrdersResponseItem",
    "GetMarketsRegionIdOrdersResponseItemRangeEnum",
    "GetMarketsRegionIdTypesResponse",
    "GetMarketsStructuresStructureIdResponse",
    "GetMarketsStructuresStructureIdResponseItem",
    "GetMarketsStructuresStructureIdResponseItemRangeEnum",
]
