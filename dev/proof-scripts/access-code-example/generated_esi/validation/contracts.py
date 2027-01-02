"""Generated response validators for the Contracts tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import contracts as _models_contracts


def validate_get_characters_character_id_contracts_contract_id_bids(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_contracts.GetCharactersCharacterIdContractsContractIdBidsResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdContractsContractIdBids.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_contracts.GetCharactersCharacterIdContractsContractIdBidsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdContractsContractIdBids",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "amount": {
                            "description": "The amount bid, in ISK",
                            "format": "double",
                            "type": "number",
                        },
                        "bid_id": {
                            "description": "Unique ID for the bid",
                            "format": "int64",
                            "type": "integer",
                        },
                        "bidder_id": {
                            "description": "Character ID of the bidder",
                            "format": "int64",
                            "type": "integer",
                        },
                        "date_bid": {
                            "description": "Datetime when the bid was placed",
                            "format": "date-time",
                            "type": "string",
                        },
                    },
                    "required": ["bid_id", "bidder_id", "date_bid", "amount"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_contracts.GetCharactersCharacterIdContractsContractIdBidsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_contracts_contract_id_items(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_contracts.GetCharactersCharacterIdContractsContractIdItemsResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdContractsContractIdItems.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_contracts.GetCharactersCharacterIdContractsContractIdItemsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdContractsContractIdItems",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "is_included": {
                            "description": "true if the contract issuer has submitted this item with the contract, false if the isser is asking for this item in the contract",
                            "type": "boolean",
                        },
                        "is_singleton": {"type": "boolean"},
                        "quantity": {
                            "description": "Number of items in the stack",
                            "format": "int64",
                            "type": "integer",
                        },
                        "raw_quantity": {
                            "description": "-1 indicates that the item is a singleton (non-stackable). If the item happens to be a Blueprint, -1 is an Original and -2 is a Blueprint Copy",
                            "format": "int64",
                            "type": "integer",
                        },
                        "record_id": {
                            "description": "Unique ID for the item",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type_id": {
                            "description": "Type ID for item",
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": [
                        "record_id",
                        "type_id",
                        "quantity",
                        "is_singleton",
                        "is_included",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_contracts.GetCharactersCharacterIdContractsContractIdItemsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_contracts(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_contracts.GetCharactersCharacterIdContractsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdContracts.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_contracts.GetCharactersCharacterIdContractsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdContracts",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "acceptor_id": {
                            "description": "Who will accept the contract",
                            "format": "int64",
                            "type": "integer",
                        },
                        "assignee_id": {
                            "description": "ID to whom the contract is assigned, can be alliance, corporation or character ID",
                            "format": "int64",
                            "type": "integer",
                        },
                        "availability": {
                            "description": "To whom the contract is available",
                            "enum": ["public", "personal", "corporation", "alliance"],
                            "type": "string",
                        },
                        "buyout": {
                            "description": "Buyout price (for Auctions only)",
                            "format": "double",
                            "type": "number",
                        },
                        "collateral": {
                            "description": "Collateral price (for Couriers only)",
                            "format": "double",
                            "type": "number",
                        },
                        "contract_id": {"format": "int64", "type": "integer"},
                        "date_accepted": {
                            "description": "Date of confirmation of contract",
                            "format": "date-time",
                            "type": "string",
                        },
                        "date_completed": {
                            "description": "Date of completed of contract",
                            "format": "date-time",
                            "type": "string",
                        },
                        "date_expired": {
                            "description": "Expiration date of the contract",
                            "format": "date-time",
                            "type": "string",
                        },
                        "date_issued": {
                            "description": "Сreation date of the contract",
                            "format": "date-time",
                            "type": "string",
                        },
                        "days_to_complete": {
                            "description": "Number of days to perform the contract",
                            "format": "int64",
                            "type": "integer",
                        },
                        "end_location_id": {
                            "description": "End location ID (for Couriers contract)",
                            "format": "int64",
                            "type": "integer",
                        },
                        "for_corporation": {
                            "description": "true if the contract was issued on behalf of the issuer's corporation",
                            "type": "boolean",
                        },
                        "issuer_corporation_id": {
                            "description": "Character's corporation ID for the issuer",
                            "format": "int64",
                            "type": "integer",
                        },
                        "issuer_id": {
                            "description": "Character ID for the issuer",
                            "format": "int64",
                            "type": "integer",
                        },
                        "price": {
                            "description": "Price of contract (for ItemsExchange and Auctions)",
                            "format": "double",
                            "type": "number",
                        },
                        "reward": {
                            "description": "Remuneration for contract (for Couriers only)",
                            "format": "double",
                            "type": "number",
                        },
                        "start_location_id": {
                            "description": "Start location ID (for Couriers contract)",
                            "format": "int64",
                            "type": "integer",
                        },
                        "status": {
                            "description": "Status of the the contract",
                            "enum": [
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
                            ],
                            "type": "string",
                        },
                        "title": {
                            "description": "Title of the contract",
                            "type": "string",
                        },
                        "type": {
                            "description": "Type of the contract",
                            "enum": [
                                "unknown",
                                "item_exchange",
                                "auction",
                                "courier",
                                "loan",
                            ],
                            "type": "string",
                        },
                        "volume": {
                            "description": "Volume of items in the contract",
                            "format": "double",
                            "type": "number",
                        },
                    },
                    "required": [
                        "contract_id",
                        "issuer_id",
                        "issuer_corporation_id",
                        "assignee_id",
                        "acceptor_id",
                        "type",
                        "status",
                        "for_corporation",
                        "availability",
                        "date_issued",
                        "date_expired",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_contracts.GetCharactersCharacterIdContractsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_contracts_public_bids_contract_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_contracts.GetContractsPublicBidsContractIdResponse]
    | ValidationFailure
):
    """Validate successful responses for GetContractsPublicBidsContractId.

    Success response shapes:
    - 200: JSON array - OK
    - 204: no body - Contract expired or recently accepted by player
    """
    result: (
        ValidatedSuccess[_models_contracts.GetContractsPublicBidsContractIdResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetContractsPublicBidsContractId",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "amount": {
                            "description": "The amount bid, in ISK",
                            "format": "double",
                            "type": "number",
                        },
                        "bid_id": {
                            "description": "Unique ID for the bid",
                            "format": "int64",
                            "type": "integer",
                        },
                        "date_bid": {
                            "description": "Datetime when the bid was placed",
                            "format": "date-time",
                            "type": "string",
                        },
                    },
                    "required": ["bid_id", "date_bid", "amount"],
                    "type": "object",
                },
                "type": "array",
            },
            204: None,
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_contracts.GetContractsPublicBidsContractIdResponseStatus200,
                strict=True,
            ),
            204: None,
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_contracts_public_items_contract_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_contracts.GetContractsPublicItemsContractIdResponse]
    | ValidationFailure
):
    """Validate successful responses for GetContractsPublicItemsContractId.

    Success response shapes:
    - 200: JSON array - OK
    - 204: no body - Contract expired or recently accepted by player
    """
    result: (
        ValidatedSuccess[_models_contracts.GetContractsPublicItemsContractIdResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetContractsPublicItemsContractId",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "is_blueprint_copy": {"type": "boolean"},
                        "is_included": {
                            "description": "true if the contract issuer has submitted this item with the contract, false if the isser is asking for this item in the contract",
                            "type": "boolean",
                        },
                        "item_id": {
                            "description": "Unique ID for the item being sold. Not present if item is being requested by contract rather than sold with contract",
                            "format": "int64",
                            "type": "integer",
                        },
                        "material_efficiency": {
                            "description": "Material Efficiency Level of the blueprint",
                            "format": "int64",
                            "type": "integer",
                        },
                        "quantity": {
                            "description": "Number of items in the stack",
                            "format": "int64",
                            "type": "integer",
                        },
                        "record_id": {
                            "description": "Unique ID for the item, used by the contract system",
                            "format": "int64",
                            "type": "integer",
                        },
                        "runs": {
                            "description": "Number of runs remaining if the blueprint is a copy, -1 if it is an original",
                            "format": "int64",
                            "type": "integer",
                        },
                        "time_efficiency": {
                            "description": "Time Efficiency Level of the blueprint",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type_id": {
                            "description": "Type ID for item",
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": ["record_id", "type_id", "quantity", "is_included"],
                    "type": "object",
                },
                "type": "array",
            },
            204: None,
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_contracts.GetContractsPublicItemsContractIdResponseStatus200,
                strict=True,
            ),
            204: None,
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_contracts_public_region_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_contracts.GetContractsPublicRegionIdResponse]
    | ValidationFailure
):
    """Validate successful responses for GetContractsPublicRegionId.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_contracts.GetContractsPublicRegionIdResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetContractsPublicRegionId",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "buyout": {
                            "description": "Buyout price (for Auctions only)",
                            "format": "double",
                            "type": "number",
                        },
                        "collateral": {
                            "description": "Collateral price (for Couriers only)",
                            "format": "double",
                            "type": "number",
                        },
                        "contract_id": {"format": "int64", "type": "integer"},
                        "date_expired": {
                            "description": "Expiration date of the contract",
                            "format": "date-time",
                            "type": "string",
                        },
                        "date_issued": {
                            "description": "Сreation date of the contract",
                            "format": "date-time",
                            "type": "string",
                        },
                        "days_to_complete": {
                            "description": "Number of days to perform the contract",
                            "format": "int64",
                            "type": "integer",
                        },
                        "end_location_id": {
                            "description": "End location ID (for Couriers contract)",
                            "format": "int64",
                            "type": "integer",
                        },
                        "for_corporation": {
                            "description": "true if the contract was issued on behalf of the issuer's corporation",
                            "type": "boolean",
                        },
                        "issuer_corporation_id": {
                            "description": "Character's corporation ID for the issuer",
                            "format": "int64",
                            "type": "integer",
                        },
                        "issuer_id": {
                            "description": "Character ID for the issuer",
                            "format": "int64",
                            "type": "integer",
                        },
                        "price": {
                            "description": "Price of contract (for ItemsExchange and Auctions)",
                            "format": "double",
                            "type": "number",
                        },
                        "reward": {
                            "description": "Remuneration for contract (for Couriers only)",
                            "format": "double",
                            "type": "number",
                        },
                        "start_location_id": {
                            "description": "Start location ID (for Couriers contract)",
                            "format": "int64",
                            "type": "integer",
                        },
                        "title": {
                            "description": "Title of the contract",
                            "type": "string",
                        },
                        "type": {
                            "description": "Type of the contract",
                            "enum": [
                                "unknown",
                                "item_exchange",
                                "auction",
                                "courier",
                                "loan",
                            ],
                            "type": "string",
                        },
                        "volume": {
                            "description": "Volume of items in the contract",
                            "format": "double",
                            "type": "number",
                        },
                    },
                    "required": [
                        "contract_id",
                        "issuer_id",
                        "issuer_corporation_id",
                        "type",
                        "date_issued",
                        "date_expired",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_contracts.GetContractsPublicRegionIdResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_contracts_contract_id_bids(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_contracts.GetCorporationsCorporationIdContractsContractIdBidsResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdContractsContractIdBids.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_contracts.GetCorporationsCorporationIdContractsContractIdBidsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdContractsContractIdBids",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "amount": {
                            "description": "The amount bid, in ISK",
                            "format": "double",
                            "type": "number",
                        },
                        "bid_id": {
                            "description": "Unique ID for the bid",
                            "format": "int64",
                            "type": "integer",
                        },
                        "bidder_id": {
                            "description": "Character ID of the bidder",
                            "format": "int64",
                            "type": "integer",
                        },
                        "date_bid": {
                            "description": "Datetime when the bid was placed",
                            "format": "date-time",
                            "type": "string",
                        },
                    },
                    "required": ["bid_id", "bidder_id", "date_bid", "amount"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_contracts.GetCorporationsCorporationIdContractsContractIdBidsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_contracts_contract_id_items(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_contracts.GetCorporationsCorporationIdContractsContractIdItemsResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdContractsContractIdItems.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_contracts.GetCorporationsCorporationIdContractsContractIdItemsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdContractsContractIdItems",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "is_included": {
                            "description": "true if the contract issuer has submitted this item with the contract, false if the isser is asking for this item in the contract",
                            "type": "boolean",
                        },
                        "is_singleton": {"type": "boolean"},
                        "quantity": {
                            "description": "Number of items in the stack",
                            "format": "int64",
                            "type": "integer",
                        },
                        "raw_quantity": {
                            "description": "-1 indicates that the item is a singleton (non-stackable). If the item happens to be a Blueprint, -1 is an Original and -2 is a Blueprint Copy",
                            "format": "int64",
                            "type": "integer",
                        },
                        "record_id": {
                            "description": "Unique ID for the item",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type_id": {
                            "description": "Type ID for item",
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": [
                        "record_id",
                        "type_id",
                        "quantity",
                        "is_singleton",
                        "is_included",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_contracts.GetCorporationsCorporationIdContractsContractIdItemsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_contracts(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_contracts.GetCorporationsCorporationIdContractsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdContracts.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_contracts.GetCorporationsCorporationIdContractsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdContracts",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "acceptor_id": {
                            "description": "Who will accept the contract",
                            "format": "int64",
                            "type": "integer",
                        },
                        "assignee_id": {
                            "description": "ID to whom the contract is assigned, can be corporation or character ID",
                            "format": "int64",
                            "type": "integer",
                        },
                        "availability": {
                            "description": "To whom the contract is available",
                            "enum": ["public", "personal", "corporation", "alliance"],
                            "type": "string",
                        },
                        "buyout": {
                            "description": "Buyout price (for Auctions only)",
                            "format": "double",
                            "type": "number",
                        },
                        "collateral": {
                            "description": "Collateral price (for Couriers only)",
                            "format": "double",
                            "type": "number",
                        },
                        "contract_id": {"format": "int64", "type": "integer"},
                        "date_accepted": {
                            "description": "Date of confirmation of contract",
                            "format": "date-time",
                            "type": "string",
                        },
                        "date_completed": {
                            "description": "Date of completed of contract",
                            "format": "date-time",
                            "type": "string",
                        },
                        "date_expired": {
                            "description": "Expiration date of the contract",
                            "format": "date-time",
                            "type": "string",
                        },
                        "date_issued": {
                            "description": "Сreation date of the contract",
                            "format": "date-time",
                            "type": "string",
                        },
                        "days_to_complete": {
                            "description": "Number of days to perform the contract",
                            "format": "int64",
                            "type": "integer",
                        },
                        "end_location_id": {
                            "description": "End location ID (for Couriers contract)",
                            "format": "int64",
                            "type": "integer",
                        },
                        "for_corporation": {
                            "description": "true if the contract was issued on behalf of the issuer's corporation",
                            "type": "boolean",
                        },
                        "issuer_corporation_id": {
                            "description": "Character's corporation ID for the issuer",
                            "format": "int64",
                            "type": "integer",
                        },
                        "issuer_id": {
                            "description": "Character ID for the issuer",
                            "format": "int64",
                            "type": "integer",
                        },
                        "price": {
                            "description": "Price of contract (for ItemsExchange and Auctions)",
                            "format": "double",
                            "type": "number",
                        },
                        "reward": {
                            "description": "Remuneration for contract (for Couriers only)",
                            "format": "double",
                            "type": "number",
                        },
                        "start_location_id": {
                            "description": "Start location ID (for Couriers contract)",
                            "format": "int64",
                            "type": "integer",
                        },
                        "status": {
                            "description": "Status of the the contract",
                            "enum": [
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
                            ],
                            "type": "string",
                        },
                        "title": {
                            "description": "Title of the contract",
                            "type": "string",
                        },
                        "type": {
                            "description": "Type of the contract",
                            "enum": [
                                "unknown",
                                "item_exchange",
                                "auction",
                                "courier",
                                "loan",
                            ],
                            "type": "string",
                        },
                        "volume": {
                            "description": "Volume of items in the contract",
                            "format": "double",
                            "type": "number",
                        },
                    },
                    "required": [
                        "contract_id",
                        "issuer_id",
                        "issuer_corporation_id",
                        "assignee_id",
                        "acceptor_id",
                        "type",
                        "status",
                        "for_corporation",
                        "availability",
                        "date_issued",
                        "date_expired",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_contracts.GetCorporationsCorporationIdContractsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_characters_character_id_contracts",
    "validate_get_characters_character_id_contracts_contract_id_bids",
    "validate_get_characters_character_id_contracts_contract_id_items",
    "validate_get_contracts_public_bids_contract_id",
    "validate_get_contracts_public_items_contract_id",
    "validate_get_contracts_public_region_id",
    "validate_get_corporations_corporation_id_contracts",
    "validate_get_corporations_corporation_id_contracts_contract_id_bids",
    "validate_get_corporations_corporation_id_contracts_contract_id_items",
]
