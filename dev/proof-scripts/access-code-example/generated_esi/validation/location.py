"""Generated response validators for the Location tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import location as _models_location


def validate_get_characters_character_id_location(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_location.GetCharactersCharacterIdLocationResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdLocation.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_location.GetCharactersCharacterIdLocationResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdLocation",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "solar_system_id": {
                        "examples": [30000001],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "station_id": {
                        "examples": [60000001],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "structure_id": {
                        "examples": [1000000000001],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                },
                "required": ["solar_system_id"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_location.GetCharactersCharacterIdLocationResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_online(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_location.GetCharactersCharacterIdOnlineResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdOnline.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_location.GetCharactersCharacterIdOnlineResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdOnline",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "last_login": {
                        "description": "When the character last logged in",
                        "examples": ["2017-01-02T03:04:05Z"],
                        "format": "date-time",
                        "type": "string",
                    },
                    "last_logout": {
                        "description": "When the character last logged out",
                        "examples": ["2017-01-02T04:05:06Z"],
                        "format": "date-time",
                        "type": "string",
                    },
                    "logins": {
                        "description": "Total logins (all-time)",
                        "examples": [9001],
                        "format": "int64",
                        "type": "integer",
                    },
                    "online": {
                        "description": "Whether the character is online",
                        "type": "boolean",
                    },
                },
                "required": ["online"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_location.GetCharactersCharacterIdOnlineResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_ship(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_location.GetCharactersCharacterIdShipResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdShip.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_location.GetCharactersCharacterIdShipResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdShip",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "ship_item_id": {
                        "examples": [1000000000001],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "ship_name": {"description": "Name of this ship", "type": "string"},
                    "ship_type_id": {
                        "examples": [587],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                },
                "required": ["ship_type_id", "ship_item_id", "ship_name"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_location.GetCharactersCharacterIdShipResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_characters_character_id_location",
    "validate_get_characters_character_id_online",
    "validate_get_characters_character_id_ship",
]
