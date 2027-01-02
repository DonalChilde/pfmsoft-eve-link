"""Generated response validators for the Clones tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import clones as _models_clones


def validate_get_characters_character_id_clones(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_clones.GetCharactersCharacterIdClonesResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdClones.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_clones.GetCharactersCharacterIdClonesResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdClones",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "home_location": {
                        "properties": {
                            "location_id": {"format": "int64", "type": "integer"},
                            "location_type": {
                                "enum": ["station", "structure"],
                                "type": "string",
                            },
                        },
                        "type": "object",
                    },
                    "jump_clones": {
                        "items": {
                            "description": "jump_clone object",
                            "properties": {
                                "implants": {
                                    "items": {
                                        "description": "implant integer",
                                        "format": "int64",
                                        "type": "integer",
                                    },
                                    "type": "array",
                                },
                                "jump_clone_id": {"format": "int64", "type": "integer"},
                                "location_id": {"format": "int64", "type": "integer"},
                                "location_type": {
                                    "enum": ["station", "structure"],
                                    "type": "string",
                                },
                                "name": {"type": "string"},
                            },
                            "required": [
                                "jump_clone_id",
                                "location_id",
                                "location_type",
                                "implants",
                            ],
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "last_clone_jump_date": {"format": "date-time", "type": "string"},
                    "last_station_change_date": {
                        "format": "date-time",
                        "type": "string",
                    },
                },
                "required": ["jump_clones"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_clones.GetCharactersCharacterIdClonesResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_implants(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_clones.GetCharactersCharacterIdImplantsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdImplants.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_clones.GetCharactersCharacterIdImplantsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdImplants",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {"items": {"format": "int64", "type": "integer"}, "type": "array"}
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_clones.GetCharactersCharacterIdImplantsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_characters_character_id_clones",
    "validate_get_characters_character_id_implants",
]
