"""Generated response validators for the Status tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import status as _models_status


def validate_get_status(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_status.GetStatusResponse] | ValidationFailure:
    """Validate successful responses for GetStatus.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: ValidatedSuccess[_models_status.GetStatusResponse] | ValidationFailure = (
        _validate_generated_response(
            success=success,
            operation_id="GetStatus",
            compatibility_date="2026-11-19",
            response_schemas={
                200: {
                    "properties": {
                        "players": {
                            "description": "Number of characters currently logged in",
                            "examples": [12345],
                            "format": "int64",
                            "type": "integer",
                        },
                        "server_version": {
                            "description": "Build number of the cluster",
                            "examples": ["1132976"],
                            "type": "string",
                        },
                        "start_time": {
                            "description": "Moment the cluster started accepting connections",
                            "examples": ["2017-01-02T12:34:56Z"],
                            "format": "date-time",
                            "type": "string",
                        },
                        "vip": {
                            "description": "Whether the cluster only accepts VIP logins",
                            "type": "boolean",
                        },
                    },
                    "required": ["server_version", "players", "vip", "start_time"],
                    "type": "object",
                }
            },
            decoders={
                200: lambda value: msgspec.convert(
                    value, type=_models_status.GetStatusResponse, strict=True
                )
            },
            one_of_decoders={},
            one_of_tags={},
        )
    )
    return result


__all__ = [
    "validate_get_status",
]
