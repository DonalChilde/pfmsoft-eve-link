"""Generated response validators for the Search tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import search as _models_search


def validate_get_characters_character_id_search(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_search.GetCharactersCharacterIdSearchResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdSearch.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_search.GetCharactersCharacterIdSearchResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdSearch",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "agent": {
                        "items": {
                            "description": "agent integer",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type": "array",
                    },
                    "alliance": {
                        "items": {
                            "description": "alliance integer",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type": "array",
                    },
                    "character": {
                        "items": {
                            "description": "character integer",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type": "array",
                    },
                    "constellation": {
                        "items": {
                            "description": "constellation integer",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type": "array",
                    },
                    "corporation": {
                        "items": {
                            "description": "corporation integer",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type": "array",
                    },
                    "faction": {
                        "items": {
                            "description": "faction integer",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type": "array",
                    },
                    "inventory_type": {
                        "items": {
                            "description": "inventory_type integer",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type": "array",
                    },
                    "region": {
                        "items": {
                            "description": "region integer",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type": "array",
                    },
                    "solar_system": {
                        "items": {
                            "description": "solar_system integer",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type": "array",
                    },
                    "station": {
                        "items": {
                            "description": "station integer",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type": "array",
                    },
                    "structure": {
                        "items": {
                            "description": "structure integer",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type": "array",
                    },
                },
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_search.GetCharactersCharacterIdSearchResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_characters_character_id_search",
]
