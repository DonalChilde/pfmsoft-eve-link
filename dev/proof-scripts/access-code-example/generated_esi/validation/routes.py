"""Generated response validators for the Routes tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import routes as _models_routes


def validate_post_route(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_routes.PostRouteResponse] | ValidationFailure:
    """Validate successful responses for PostRoute.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: ValidatedSuccess[_models_routes.PostRouteResponse] | ValidationFailure = (
        _validate_generated_response(
            success=success,
            operation_id="PostRoute",
            compatibility_date="2026-11-19",
            response_schemas={
                200: {
                    "properties": {
                        "route": {
                            "description": "The route between the origin and destination systems",
                            "items": {
                                "examples": [30000001],
                                "format": "int64",
                                "type": "integer",
                                "x-common-model": "true",
                            },
                            "type": "array",
                        }
                    },
                    "required": ["route"],
                    "type": "object",
                }
            },
            decoders={
                200: lambda value: msgspec.convert(
                    value, type=_models_routes.PostRouteResponse, strict=True
                )
            },
            one_of_decoders={},
            one_of_tags={},
        )
    )
    return result


__all__ = [
    "validate_post_route",
]
