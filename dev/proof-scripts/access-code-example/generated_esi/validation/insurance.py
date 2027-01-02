"""Generated response validators for the Insurance tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import insurance as _models_insurance


def validate_get_insurance_prices(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_insurance.GetInsurancePricesResponse] | ValidationFailure:
    """Validate successful responses for GetInsurancePrices.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_insurance.GetInsurancePricesResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetInsurancePrices",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "levels": {
                            "description": "A list of a available insurance levels for this ship type",
                            "items": {
                                "description": "level object",
                                "properties": {
                                    "cost": {"format": "double", "type": "number"},
                                    "name": {
                                        "description": "Localized insurance level",
                                        "type": "string",
                                    },
                                    "payout": {"format": "double", "type": "number"},
                                },
                                "required": ["cost", "payout", "name"],
                                "type": "object",
                            },
                            "type": "array",
                        },
                        "type_id": {"format": "int64", "type": "integer"},
                    },
                    "required": ["type_id", "levels"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_insurance.GetInsurancePricesResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_insurance_prices",
]
