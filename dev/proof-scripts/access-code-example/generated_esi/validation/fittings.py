"""Generated response validators for the Fittings tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import fittings as _models_fittings


def validate_delete_characters_character_id_fittings_fitting_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_fittings.DeleteCharactersCharacterIdFittingsFittingIdResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for DeleteCharactersCharacterIdFittingsFittingId.

    Success response shapes:
    - 204: no body - Fitting deleted
    """
    result: (
        ValidatedSuccess[
            _models_fittings.DeleteCharactersCharacterIdFittingsFittingIdResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="DeleteCharactersCharacterIdFittingsFittingId",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_fittings(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_fittings.GetCharactersCharacterIdFittingsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdFittings.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_fittings.GetCharactersCharacterIdFittingsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdFittings",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "description": {"type": "string"},
                        "fitting_id": {"format": "int64", "type": "integer"},
                        "items": {
                            "items": {
                                "description": "item object",
                                "properties": {
                                    "flag": {
                                        "enum": [
                                            "Cargo",
                                            "DroneBay",
                                            "FighterBay",
                                            "HiSlot0",
                                            "HiSlot1",
                                            "HiSlot2",
                                            "HiSlot3",
                                            "HiSlot4",
                                            "HiSlot5",
                                            "HiSlot6",
                                            "HiSlot7",
                                            "Invalid",
                                            "LoSlot0",
                                            "LoSlot1",
                                            "LoSlot2",
                                            "LoSlot3",
                                            "LoSlot4",
                                            "LoSlot5",
                                            "LoSlot6",
                                            "LoSlot7",
                                            "MedSlot0",
                                            "MedSlot1",
                                            "MedSlot2",
                                            "MedSlot3",
                                            "MedSlot4",
                                            "MedSlot5",
                                            "MedSlot6",
                                            "MedSlot7",
                                            "RigSlot0",
                                            "RigSlot1",
                                            "RigSlot2",
                                            "ServiceSlot0",
                                            "ServiceSlot1",
                                            "ServiceSlot2",
                                            "ServiceSlot3",
                                            "ServiceSlot4",
                                            "ServiceSlot5",
                                            "ServiceSlot6",
                                            "ServiceSlot7",
                                            "SubSystemSlot0",
                                            "SubSystemSlot1",
                                            "SubSystemSlot2",
                                            "SubSystemSlot3",
                                        ],
                                        "type": "string",
                                    },
                                    "quantity": {"format": "int64", "type": "integer"},
                                    "type_id": {"format": "int64", "type": "integer"},
                                },
                                "required": ["type_id", "flag", "quantity"],
                                "type": "object",
                            },
                            "type": "array",
                        },
                        "name": {"type": "string"},
                        "ship_type_id": {"format": "int64", "type": "integer"},
                    },
                    "required": [
                        "fitting_id",
                        "name",
                        "description",
                        "ship_type_id",
                        "items",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_fittings.GetCharactersCharacterIdFittingsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_post_characters_character_id_fittings(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_fittings.PostCharactersCharacterIdFittingsResponse]
    | ValidationFailure
):
    """Validate successful responses for PostCharactersCharacterIdFittings.

    Success response shapes:
    - 201: JSON object - Created
    """
    result: (
        ValidatedSuccess[_models_fittings.PostCharactersCharacterIdFittingsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PostCharactersCharacterIdFittings",
        compatibility_date="2026-11-19",
        response_schemas={
            201: {
                "description": "201 created object",
                "properties": {"fitting_id": {"format": "int64", "type": "integer"}},
                "required": ["fitting_id"],
                "type": "object",
            }
        },
        decoders={
            201: lambda value: msgspec.convert(
                value,
                type=_models_fittings.PostCharactersCharacterIdFittingsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_delete_characters_character_id_fittings_fitting_id",
    "validate_get_characters_character_id_fittings",
    "validate_post_characters_character_id_fittings",
]
