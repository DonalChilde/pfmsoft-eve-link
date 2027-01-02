"""Generated response validators for the Market tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import market as _models_market


def validate_get_characters_character_id_orders_history(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_market.GetCharactersCharacterIdOrdersHistoryResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdOrdersHistory.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_market.GetCharactersCharacterIdOrdersHistoryResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdOrdersHistory",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "duration": {
                            "description": "Number of days the order was valid for (starting from the issued date). An order expires at time issued + duration",
                            "format": "int64",
                            "type": "integer",
                        },
                        "escrow": {
                            "description": "For buy orders, the amount of ISK in escrow",
                            "format": "double",
                            "type": "number",
                        },
                        "is_buy_order": {
                            "description": "True if the order is a bid (buy) order",
                            "type": "boolean",
                        },
                        "is_corporation": {
                            "description": "Signifies whether the buy/sell order was placed on behalf of a corporation.",
                            "type": "boolean",
                        },
                        "issued": {
                            "description": "Date and time when this order was issued",
                            "format": "date-time",
                            "type": "string",
                        },
                        "location_id": {
                            "description": "ID of the location where order was placed",
                            "format": "int64",
                            "type": "integer",
                        },
                        "min_volume": {
                            "description": "For buy orders, the minimum quantity that will be accepted in a matching sell order",
                            "format": "int64",
                            "type": "integer",
                        },
                        "order_id": {
                            "description": "Unique order ID",
                            "format": "int64",
                            "type": "integer",
                        },
                        "price": {
                            "description": "Cost per unit for this order",
                            "format": "double",
                            "type": "number",
                        },
                        "range": {
                            "description": "Valid order range, numbers are ranges in jumps",
                            "enum": [
                                "1",
                                "10",
                                "2",
                                "20",
                                "3",
                                "30",
                                "4",
                                "40",
                                "5",
                                "region",
                                "solarsystem",
                                "station",
                            ],
                            "type": "string",
                        },
                        "region_id": {
                            "description": "ID of the region where order was placed",
                            "format": "int64",
                            "type": "integer",
                        },
                        "state": {
                            "description": "Current order state",
                            "enum": ["cancelled", "expired"],
                            "type": "string",
                        },
                        "type_id": {
                            "description": "The type ID of the item transacted in this order",
                            "format": "int64",
                            "type": "integer",
                        },
                        "volume_remain": {
                            "description": "Quantity of items still required or offered",
                            "format": "int64",
                            "type": "integer",
                        },
                        "volume_total": {
                            "description": "Quantity of items required or offered at time order was placed",
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": [
                        "is_corporation",
                        "duration",
                        "state",
                        "order_id",
                        "type_id",
                        "region_id",
                        "location_id",
                        "range",
                        "price",
                        "volume_total",
                        "volume_remain",
                        "issued",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_market.GetCharactersCharacterIdOrdersHistoryResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_orders(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_market.GetCharactersCharacterIdOrdersResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdOrders.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_market.GetCharactersCharacterIdOrdersResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdOrders",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "duration": {
                            "description": "Number of days for which order is valid (starting from the issued date). An order expires at time issued + duration",
                            "format": "int64",
                            "type": "integer",
                        },
                        "escrow": {
                            "description": "For buy orders, the amount of ISK in escrow",
                            "format": "double",
                            "type": "number",
                        },
                        "is_buy_order": {
                            "description": "True if the order is a bid (buy) order",
                            "type": "boolean",
                        },
                        "is_corporation": {
                            "description": "Signifies whether the buy/sell order was placed on behalf of a corporation.",
                            "type": "boolean",
                        },
                        "issued": {
                            "description": "Date and time when this order was issued",
                            "format": "date-time",
                            "type": "string",
                        },
                        "location_id": {
                            "description": "ID of the location where order was placed",
                            "format": "int64",
                            "type": "integer",
                        },
                        "min_volume": {
                            "description": "For buy orders, the minimum quantity that will be accepted in a matching sell order",
                            "format": "int64",
                            "type": "integer",
                        },
                        "order_id": {
                            "description": "Unique order ID",
                            "format": "int64",
                            "type": "integer",
                        },
                        "price": {
                            "description": "Cost per unit for this order",
                            "format": "double",
                            "type": "number",
                        },
                        "range": {
                            "description": "Valid order range, numbers are ranges in jumps",
                            "enum": [
                                "1",
                                "10",
                                "2",
                                "20",
                                "3",
                                "30",
                                "4",
                                "40",
                                "5",
                                "region",
                                "solarsystem",
                                "station",
                            ],
                            "type": "string",
                        },
                        "region_id": {
                            "description": "ID of the region where order was placed",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type_id": {
                            "description": "The type ID of the item transacted in this order",
                            "format": "int64",
                            "type": "integer",
                        },
                        "volume_remain": {
                            "description": "Quantity of items still required or offered",
                            "format": "int64",
                            "type": "integer",
                        },
                        "volume_total": {
                            "description": "Quantity of items required or offered at time order was placed",
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": [
                        "is_corporation",
                        "duration",
                        "order_id",
                        "type_id",
                        "region_id",
                        "location_id",
                        "range",
                        "price",
                        "volume_total",
                        "volume_remain",
                        "issued",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_market.GetCharactersCharacterIdOrdersResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_orders_history(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_market.GetCorporationsCorporationIdOrdersHistoryResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdOrdersHistory.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_market.GetCorporationsCorporationIdOrdersHistoryResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdOrdersHistory",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "duration": {
                            "description": "Number of days the order was valid for (starting from the issued date). An order expires at time issued + duration",
                            "format": "int64",
                            "type": "integer",
                        },
                        "escrow": {
                            "description": "For buy orders, the amount of ISK in escrow",
                            "format": "double",
                            "type": "number",
                        },
                        "is_buy_order": {
                            "description": "True if the order is a bid (buy) order",
                            "type": "boolean",
                        },
                        "issued": {
                            "description": "Date and time when this order was issued",
                            "format": "date-time",
                            "type": "string",
                        },
                        "issued_by": {
                            "description": "The character who issued this order",
                            "format": "int64",
                            "type": "integer",
                        },
                        "location_id": {
                            "description": "ID of the location where order was placed",
                            "format": "int64",
                            "type": "integer",
                        },
                        "min_volume": {
                            "description": "For buy orders, the minimum quantity that will be accepted in a matching sell order",
                            "format": "int64",
                            "type": "integer",
                        },
                        "order_id": {
                            "description": "Unique order ID",
                            "format": "int64",
                            "type": "integer",
                        },
                        "price": {
                            "description": "Cost per unit for this order",
                            "format": "double",
                            "type": "number",
                        },
                        "range": {
                            "description": "Valid order range, numbers are ranges in jumps",
                            "enum": [
                                "1",
                                "10",
                                "2",
                                "20",
                                "3",
                                "30",
                                "4",
                                "40",
                                "5",
                                "region",
                                "solarsystem",
                                "station",
                            ],
                            "type": "string",
                        },
                        "region_id": {
                            "description": "ID of the region where order was placed",
                            "format": "int64",
                            "type": "integer",
                        },
                        "state": {
                            "description": "Current order state",
                            "enum": ["cancelled", "expired"],
                            "type": "string",
                        },
                        "type_id": {
                            "description": "The type ID of the item transacted in this order",
                            "format": "int64",
                            "type": "integer",
                        },
                        "volume_remain": {
                            "description": "Quantity of items still required or offered",
                            "format": "int64",
                            "type": "integer",
                        },
                        "volume_total": {
                            "description": "Quantity of items required or offered at time order was placed",
                            "format": "int64",
                            "type": "integer",
                        },
                        "wallet_division": {
                            "description": "The corporation wallet division used for this order",
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": [
                        "wallet_division",
                        "duration",
                        "state",
                        "order_id",
                        "type_id",
                        "region_id",
                        "location_id",
                        "range",
                        "price",
                        "volume_total",
                        "volume_remain",
                        "issued",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_market.GetCorporationsCorporationIdOrdersHistoryResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_orders(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_market.GetCorporationsCorporationIdOrdersResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdOrders.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_market.GetCorporationsCorporationIdOrdersResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdOrders",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "duration": {
                            "description": "Number of days for which order is valid (starting from the issued date). An order expires at time issued + duration",
                            "format": "int64",
                            "type": "integer",
                        },
                        "escrow": {
                            "description": "For buy orders, the amount of ISK in escrow",
                            "format": "double",
                            "type": "number",
                        },
                        "is_buy_order": {
                            "description": "True if the order is a bid (buy) order",
                            "type": "boolean",
                        },
                        "issued": {
                            "description": "Date and time when this order was issued",
                            "format": "date-time",
                            "type": "string",
                        },
                        "issued_by": {
                            "description": "The character who issued this order",
                            "format": "int64",
                            "type": "integer",
                        },
                        "location_id": {
                            "description": "ID of the location where order was placed",
                            "format": "int64",
                            "type": "integer",
                        },
                        "min_volume": {
                            "description": "For buy orders, the minimum quantity that will be accepted in a matching sell order",
                            "format": "int64",
                            "type": "integer",
                        },
                        "order_id": {
                            "description": "Unique order ID",
                            "format": "int64",
                            "type": "integer",
                        },
                        "price": {
                            "description": "Cost per unit for this order",
                            "format": "double",
                            "type": "number",
                        },
                        "range": {
                            "description": "Valid order range, numbers are ranges in jumps",
                            "enum": [
                                "1",
                                "10",
                                "2",
                                "20",
                                "3",
                                "30",
                                "4",
                                "40",
                                "5",
                                "region",
                                "solarsystem",
                                "station",
                            ],
                            "type": "string",
                        },
                        "region_id": {
                            "description": "ID of the region where order was placed",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type_id": {
                            "description": "The type ID of the item transacted in this order",
                            "format": "int64",
                            "type": "integer",
                        },
                        "volume_remain": {
                            "description": "Quantity of items still required or offered",
                            "format": "int64",
                            "type": "integer",
                        },
                        "volume_total": {
                            "description": "Quantity of items required or offered at time order was placed",
                            "format": "int64",
                            "type": "integer",
                        },
                        "wallet_division": {
                            "description": "The corporation wallet division used for this order.",
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": [
                        "duration",
                        "wallet_division",
                        "order_id",
                        "type_id",
                        "region_id",
                        "location_id",
                        "range",
                        "price",
                        "volume_total",
                        "volume_remain",
                        "issued",
                        "issued_by",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_market.GetCorporationsCorporationIdOrdersResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_markets_groups_market_group_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_market.GetMarketsGroupsMarketGroupIdResponse]
    | ValidationFailure
):
    """Validate successful responses for GetMarketsGroupsMarketGroupId.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_market.GetMarketsGroupsMarketGroupIdResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetMarketsGroupsMarketGroupId",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "description": {"type": "string"},
                    "market_group_id": {"format": "int64", "type": "integer"},
                    "name": {"type": "string"},
                    "parent_group_id": {"format": "int64", "type": "integer"},
                    "types": {
                        "items": {
                            "description": "type integer",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type": "array",
                    },
                },
                "required": ["market_group_id", "name", "description", "types"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_market.GetMarketsGroupsMarketGroupIdResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_markets_groups(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_market.GetMarketsGroupsResponse] | ValidationFailure:
    """Validate successful responses for GetMarketsGroups.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_market.GetMarketsGroupsResponse] | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetMarketsGroups",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {"items": {"format": "int64", "type": "integer"}, "type": "array"}
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_market.GetMarketsGroupsResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_markets_prices(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_market.GetMarketsPricesResponse] | ValidationFailure:
    """Validate successful responses for GetMarketsPrices.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_market.GetMarketsPricesResponse] | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetMarketsPrices",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "adjusted_price": {"format": "double", "type": "number"},
                        "average_price": {"format": "double", "type": "number"},
                        "type_id": {"format": "int64", "type": "integer"},
                    },
                    "required": ["type_id"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_market.GetMarketsPricesResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_markets_region_id_history(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_market.GetMarketsRegionIdHistoryResponse]
    | ValidationFailure
):
    """Validate successful responses for GetMarketsRegionIdHistory.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_market.GetMarketsRegionIdHistoryResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetMarketsRegionIdHistory",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "average": {"format": "double", "type": "number"},
                        "date": {
                            "description": "The date of this historical statistic entry",
                            "format": "date",
                            "type": "string",
                        },
                        "highest": {"format": "double", "type": "number"},
                        "lowest": {"format": "double", "type": "number"},
                        "order_count": {
                            "description": "Total number of orders happened that day",
                            "format": "int64",
                            "type": "integer",
                        },
                        "volume": {
                            "description": "Total",
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": [
                        "date",
                        "order_count",
                        "volume",
                        "highest",
                        "average",
                        "lowest",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_market.GetMarketsRegionIdHistoryResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_markets_region_id_orders(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_market.GetMarketsRegionIdOrdersResponse]
    | ValidationFailure
):
    """Validate successful responses for GetMarketsRegionIdOrders.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_market.GetMarketsRegionIdOrdersResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetMarketsRegionIdOrders",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "duration": {"format": "int64", "type": "integer"},
                        "is_buy_order": {"type": "boolean"},
                        "issued": {"format": "date-time", "type": "string"},
                        "location_id": {"format": "int64", "type": "integer"},
                        "min_volume": {"format": "int64", "type": "integer"},
                        "order_id": {"format": "int64", "type": "integer"},
                        "price": {"format": "double", "type": "number"},
                        "range": {
                            "enum": [
                                "station",
                                "region",
                                "solarsystem",
                                "1",
                                "2",
                                "3",
                                "4",
                                "5",
                                "10",
                                "20",
                                "30",
                                "40",
                            ],
                            "type": "string",
                        },
                        "system_id": {
                            "description": "The solar system this order was placed",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type_id": {"format": "int64", "type": "integer"},
                        "volume_remain": {"format": "int64", "type": "integer"},
                        "volume_total": {"format": "int64", "type": "integer"},
                    },
                    "required": [
                        "order_id",
                        "type_id",
                        "location_id",
                        "system_id",
                        "volume_total",
                        "volume_remain",
                        "min_volume",
                        "price",
                        "is_buy_order",
                        "duration",
                        "issued",
                        "range",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_market.GetMarketsRegionIdOrdersResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_markets_region_id_types(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_market.GetMarketsRegionIdTypesResponse] | ValidationFailure
):
    """Validate successful responses for GetMarketsRegionIdTypes.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_market.GetMarketsRegionIdTypesResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetMarketsRegionIdTypes",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {"items": {"format": "int64", "type": "integer"}, "type": "array"}
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_market.GetMarketsRegionIdTypesResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_markets_structures_structure_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_market.GetMarketsStructuresStructureIdResponse]
    | ValidationFailure
):
    """Validate successful responses for GetMarketsStructuresStructureId.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_market.GetMarketsStructuresStructureIdResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetMarketsStructuresStructureId",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "duration": {"format": "int64", "type": "integer"},
                        "is_buy_order": {"type": "boolean"},
                        "issued": {"format": "date-time", "type": "string"},
                        "location_id": {"format": "int64", "type": "integer"},
                        "min_volume": {"format": "int64", "type": "integer"},
                        "order_id": {"format": "int64", "type": "integer"},
                        "price": {"format": "double", "type": "number"},
                        "range": {
                            "enum": [
                                "station",
                                "region",
                                "solarsystem",
                                "1",
                                "2",
                                "3",
                                "4",
                                "5",
                                "10",
                                "20",
                                "30",
                                "40",
                            ],
                            "type": "string",
                        },
                        "type_id": {"format": "int64", "type": "integer"},
                        "volume_remain": {"format": "int64", "type": "integer"},
                        "volume_total": {"format": "int64", "type": "integer"},
                    },
                    "required": [
                        "order_id",
                        "type_id",
                        "location_id",
                        "volume_total",
                        "volume_remain",
                        "min_volume",
                        "price",
                        "is_buy_order",
                        "duration",
                        "issued",
                        "range",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_market.GetMarketsStructuresStructureIdResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_characters_character_id_orders",
    "validate_get_characters_character_id_orders_history",
    "validate_get_corporations_corporation_id_orders",
    "validate_get_corporations_corporation_id_orders_history",
    "validate_get_markets_groups",
    "validate_get_markets_groups_market_group_id",
    "validate_get_markets_prices",
    "validate_get_markets_region_id_history",
    "validate_get_markets_region_id_orders",
    "validate_get_markets_region_id_types",
    "validate_get_markets_structures_structure_id",
]
