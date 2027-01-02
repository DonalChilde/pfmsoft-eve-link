"""Generated response models for Contracts."""

from typing import Literal

import msgspec


class GetCharactersCharacterIdContractsContractIdBidsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdContractsContractIdBids."""

    amount: float
    bid_id: int
    bidder_id: int
    date_bid: str


type GetCharactersCharacterIdContractsContractIdBidsResponse = list[
    GetCharactersCharacterIdContractsContractIdBidsResponseItem
]


class GetCharactersCharacterIdContractsContractIdItemsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdContractsContractIdItems."""

    is_included: bool
    is_singleton: bool
    quantity: int
    raw_quantity: int | msgspec.UnsetType = msgspec.UNSET
    record_id: int
    type_id: int


type GetCharactersCharacterIdContractsContractIdItemsResponse = list[
    GetCharactersCharacterIdContractsContractIdItemsResponseItem
]

type GetCharactersCharacterIdContractsResponseItemAvailabilityEnum = Literal[
    "public", "personal", "corporation", "alliance"
]

type GetCharactersCharacterIdContractsResponseItemStatusEnum = Literal[
    "outstanding",
    "in_progress",
    "finished_issuer",
    "finished_contractor",
    "finished",
    "cancelled",
    "rejected",
    "failed",
    "deleted",
    "reversed",
]

type GetCharactersCharacterIdContractsResponseItemTypeEnum = Literal[
    "unknown", "item_exchange", "auction", "courier", "loan"
]


class GetCharactersCharacterIdContractsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdContracts."""

    acceptor_id: int
    assignee_id: int
    availability: GetCharactersCharacterIdContractsResponseItemAvailabilityEnum
    buyout: float | msgspec.UnsetType = msgspec.UNSET
    collateral: float | msgspec.UnsetType = msgspec.UNSET
    contract_id: int
    date_accepted: str | msgspec.UnsetType = msgspec.UNSET
    date_completed: str | msgspec.UnsetType = msgspec.UNSET
    date_expired: str
    date_issued: str
    days_to_complete: int | msgspec.UnsetType = msgspec.UNSET
    end_location_id: int | msgspec.UnsetType = msgspec.UNSET
    for_corporation: bool
    issuer_corporation_id: int
    issuer_id: int
    price: float | msgspec.UnsetType = msgspec.UNSET
    reward: float | msgspec.UnsetType = msgspec.UNSET
    start_location_id: int | msgspec.UnsetType = msgspec.UNSET
    status: GetCharactersCharacterIdContractsResponseItemStatusEnum
    title: str | msgspec.UnsetType = msgspec.UNSET
    type: GetCharactersCharacterIdContractsResponseItemTypeEnum
    volume: float | msgspec.UnsetType = msgspec.UNSET


type GetCharactersCharacterIdContractsResponse = list[
    GetCharactersCharacterIdContractsResponseItem
]


class GetContractsPublicBidsContractIdResponseStatus200Item(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetContractsPublicBidsContractId."""

    amount: float
    bid_id: int
    date_bid: str


type GetContractsPublicBidsContractIdResponseStatus200 = list[
    GetContractsPublicBidsContractIdResponseStatus200Item
]

type GetContractsPublicBidsContractIdResponse = (
    GetContractsPublicBidsContractIdResponseStatus200 | None
)


class GetContractsPublicItemsContractIdResponseStatus200Item(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetContractsPublicItemsContractId."""

    is_blueprint_copy: bool | msgspec.UnsetType = msgspec.UNSET
    is_included: bool
    item_id: int | msgspec.UnsetType = msgspec.UNSET
    material_efficiency: int | msgspec.UnsetType = msgspec.UNSET
    quantity: int
    record_id: int
    runs: int | msgspec.UnsetType = msgspec.UNSET
    time_efficiency: int | msgspec.UnsetType = msgspec.UNSET
    type_id: int


type GetContractsPublicItemsContractIdResponseStatus200 = list[
    GetContractsPublicItemsContractIdResponseStatus200Item
]

type GetContractsPublicItemsContractIdResponse = (
    GetContractsPublicItemsContractIdResponseStatus200 | None
)

type GetContractsPublicRegionIdResponseItemTypeEnum = Literal[
    "unknown", "item_exchange", "auction", "courier", "loan"
]


class GetContractsPublicRegionIdResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetContractsPublicRegionId."""

    buyout: float | msgspec.UnsetType = msgspec.UNSET
    collateral: float | msgspec.UnsetType = msgspec.UNSET
    contract_id: int
    date_expired: str
    date_issued: str
    days_to_complete: int | msgspec.UnsetType = msgspec.UNSET
    end_location_id: int | msgspec.UnsetType = msgspec.UNSET
    for_corporation: bool | msgspec.UnsetType = msgspec.UNSET
    issuer_corporation_id: int
    issuer_id: int
    price: float | msgspec.UnsetType = msgspec.UNSET
    reward: float | msgspec.UnsetType = msgspec.UNSET
    start_location_id: int | msgspec.UnsetType = msgspec.UNSET
    title: str | msgspec.UnsetType = msgspec.UNSET
    type: GetContractsPublicRegionIdResponseItemTypeEnum
    volume: float | msgspec.UnsetType = msgspec.UNSET


type GetContractsPublicRegionIdResponse = list[GetContractsPublicRegionIdResponseItem]


class GetCorporationsCorporationIdContractsContractIdBidsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdContractsContractIdBids."""

    amount: float
    bid_id: int
    bidder_id: int
    date_bid: str


type GetCorporationsCorporationIdContractsContractIdBidsResponse = list[
    GetCorporationsCorporationIdContractsContractIdBidsResponseItem
]


class GetCorporationsCorporationIdContractsContractIdItemsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdContractsContractIdItems."""

    is_included: bool
    is_singleton: bool
    quantity: int
    raw_quantity: int | msgspec.UnsetType = msgspec.UNSET
    record_id: int
    type_id: int


type GetCorporationsCorporationIdContractsContractIdItemsResponse = list[
    GetCorporationsCorporationIdContractsContractIdItemsResponseItem
]

type GetCorporationsCorporationIdContractsResponseItemAvailabilityEnum = Literal[
    "public", "personal", "corporation", "alliance"
]

type GetCorporationsCorporationIdContractsResponseItemStatusEnum = Literal[
    "outstanding",
    "in_progress",
    "finished_issuer",
    "finished_contractor",
    "finished",
    "cancelled",
    "rejected",
    "failed",
    "deleted",
    "reversed",
]

type GetCorporationsCorporationIdContractsResponseItemTypeEnum = Literal[
    "unknown", "item_exchange", "auction", "courier", "loan"
]


class GetCorporationsCorporationIdContractsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdContracts."""

    acceptor_id: int
    assignee_id: int
    availability: GetCorporationsCorporationIdContractsResponseItemAvailabilityEnum
    buyout: float | msgspec.UnsetType = msgspec.UNSET
    collateral: float | msgspec.UnsetType = msgspec.UNSET
    contract_id: int
    date_accepted: str | msgspec.UnsetType = msgspec.UNSET
    date_completed: str | msgspec.UnsetType = msgspec.UNSET
    date_expired: str
    date_issued: str
    days_to_complete: int | msgspec.UnsetType = msgspec.UNSET
    end_location_id: int | msgspec.UnsetType = msgspec.UNSET
    for_corporation: bool
    issuer_corporation_id: int
    issuer_id: int
    price: float | msgspec.UnsetType = msgspec.UNSET
    reward: float | msgspec.UnsetType = msgspec.UNSET
    start_location_id: int | msgspec.UnsetType = msgspec.UNSET
    status: GetCorporationsCorporationIdContractsResponseItemStatusEnum
    title: str | msgspec.UnsetType = msgspec.UNSET
    type: GetCorporationsCorporationIdContractsResponseItemTypeEnum
    volume: float | msgspec.UnsetType = msgspec.UNSET


type GetCorporationsCorporationIdContractsResponse = list[
    GetCorporationsCorporationIdContractsResponseItem
]

__all__ = [
    "GetCharactersCharacterIdContractsContractIdBidsResponse",
    "GetCharactersCharacterIdContractsContractIdBidsResponseItem",
    "GetCharactersCharacterIdContractsContractIdItemsResponse",
    "GetCharactersCharacterIdContractsContractIdItemsResponseItem",
    "GetCharactersCharacterIdContractsResponse",
    "GetCharactersCharacterIdContractsResponseItem",
    "GetCharactersCharacterIdContractsResponseItemAvailabilityEnum",
    "GetCharactersCharacterIdContractsResponseItemStatusEnum",
    "GetCharactersCharacterIdContractsResponseItemTypeEnum",
    "GetContractsPublicBidsContractIdResponse",
    "GetContractsPublicBidsContractIdResponseStatus200",
    "GetContractsPublicBidsContractIdResponseStatus200Item",
    "GetContractsPublicItemsContractIdResponse",
    "GetContractsPublicItemsContractIdResponseStatus200",
    "GetContractsPublicItemsContractIdResponseStatus200Item",
    "GetContractsPublicRegionIdResponse",
    "GetContractsPublicRegionIdResponseItem",
    "GetContractsPublicRegionIdResponseItemTypeEnum",
    "GetCorporationsCorporationIdContractsContractIdBidsResponse",
    "GetCorporationsCorporationIdContractsContractIdBidsResponseItem",
    "GetCorporationsCorporationIdContractsContractIdItemsResponse",
    "GetCorporationsCorporationIdContractsContractIdItemsResponseItem",
    "GetCorporationsCorporationIdContractsResponse",
    "GetCorporationsCorporationIdContractsResponseItem",
    "GetCorporationsCorporationIdContractsResponseItemAvailabilityEnum",
    "GetCorporationsCorporationIdContractsResponseItemStatusEnum",
    "GetCorporationsCorporationIdContractsResponseItemTypeEnum",
]
