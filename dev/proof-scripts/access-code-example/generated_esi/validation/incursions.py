"""Generated response validators for the Incursions tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import incursions as _models_incursions


def validate_get_incursions(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_incursions.GetIncursionsResponse] | ValidationFailure:
    """Validate successful responses for GetIncursions.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_incursions.GetIncursionsResponse] | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetIncursions",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "constellation_id": {
                            "description": "The constellation id in which this incursion takes place",
                            "format": "int64",
                            "type": "integer",
                        },
                        "faction_id": {
                            "description": "The attacking faction's id",
                            "format": "int64",
                            "type": "integer",
                        },
                        "has_boss": {
                            "description": "Whether the final encounter has boss or not",
                            "type": "boolean",
                        },
                        "infested_solar_systems": {
                            "description": "A list of infested solar system ids that are a part of this incursion",
                            "items": {
                                "description": "infested_solar_system integer",
                                "format": "int64",
                                "type": "integer",
                            },
                            "type": "array",
                        },
                        "influence": {
                            "description": "Influence of this incursion as a float from 0 to 1",
                            "format": "double",
                            "type": "number",
                        },
                        "staging_solar_system_id": {
                            "description": "Staging solar system for this incursion",
                            "format": "int64",
                            "type": "integer",
                        },
                        "state": {
                            "description": "The state of this incursion",
                            "enum": ["withdrawing", "mobilizing", "established"],
                            "type": "string",
                        },
                        "type": {
                            "description": "The type of this incursion",
                            "type": "string",
                        },
                    },
                    "required": [
                        "type",
                        "state",
                        "influence",
                        "has_boss",
                        "faction_id",
                        "constellation_id",
                        "staging_solar_system_id",
                        "infested_solar_systems",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_incursions.GetIncursionsResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_incursions",
]
