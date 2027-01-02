"""Generated response validators for the Loyalty tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import loyalty as _models_loyalty


def validate_get_characters_character_id_loyalty_points(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_loyalty.GetCharactersCharacterIdLoyaltyPointsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdLoyaltyPoints.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_loyalty.GetCharactersCharacterIdLoyaltyPointsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdLoyaltyPoints",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "corporation_id": {"format": "int64", "type": "integer"},
                        "loyalty_points": {"format": "int64", "type": "integer"},
                    },
                    "required": ["corporation_id", "loyalty_points"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_loyalty.GetCharactersCharacterIdLoyaltyPointsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_loyalty_stores_corporation_id_offers(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_loyalty.GetLoyaltyStoresCorporationIdOffersResponse]
    | ValidationFailure
):
    """Validate successful responses for GetLoyaltyStoresCorporationIdOffers.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_loyalty.GetLoyaltyStoresCorporationIdOffersResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetLoyaltyStoresCorporationIdOffers",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "ak_cost": {
                            "description": "Analysis kredit cost",
                            "format": "int64",
                            "type": "integer",
                        },
                        "isk_cost": {"format": "int64", "type": "integer"},
                        "lp_cost": {"format": "int64", "type": "integer"},
                        "offer_id": {"format": "int64", "type": "integer"},
                        "quantity": {"format": "int64", "type": "integer"},
                        "required_items": {
                            "items": {
                                "description": "required_item object",
                                "properties": {
                                    "quantity": {"format": "int64", "type": "integer"},
                                    "type_id": {"format": "int64", "type": "integer"},
                                },
                                "required": ["type_id", "quantity"],
                                "type": "object",
                            },
                            "type": "array",
                        },
                        "type_id": {"format": "int64", "type": "integer"},
                    },
                    "required": [
                        "offer_id",
                        "type_id",
                        "quantity",
                        "lp_cost",
                        "isk_cost",
                        "required_items",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_loyalty.GetLoyaltyStoresCorporationIdOffersResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_characters_character_id_loyalty_points",
    "validate_get_loyalty_stores_corporation_id_offers",
]
