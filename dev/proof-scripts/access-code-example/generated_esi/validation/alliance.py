"""Generated response validators for the Alliance tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import alliance as _models_alliance


def validate_get_alliances_alliance_id_corporations(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_alliance.GetAlliancesAllianceIdCorporationsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetAlliancesAllianceIdCorporations.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_alliance.GetAlliancesAllianceIdCorporationsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetAlliancesAllianceIdCorporations",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {"format": "int64", "type": "integer"},
                "type": "array",
                "uniqueItems": True,
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_alliance.GetAlliancesAllianceIdCorporationsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_alliances_alliance_id_icons(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_alliance.GetAlliancesAllianceIdIconsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetAlliancesAllianceIdIcons.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_alliance.GetAlliancesAllianceIdIconsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetAlliancesAllianceIdIcons",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "px128x128": {"type": "string"},
                    "px64x64": {"type": "string"},
                },
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_alliance.GetAlliancesAllianceIdIconsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_alliances_alliance_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_alliance.GetAlliancesAllianceIdResponse]
    | ValidationFailure
):
    """Validate successful responses for GetAlliancesAllianceId.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_alliance.GetAlliancesAllianceIdResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetAlliancesAllianceId",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "creator_corporation_id": {
                        "examples": [98777771],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "creator_id": {
                        "examples": [90000001],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "date_founded": {
                        "description": "Alliance's founding date",
                        "format": "date-time",
                        "type": "string",
                    },
                    "executor_corporation_id": {
                        "examples": [98777771],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "faction_id": {
                        "examples": [500002],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "name": {"description": "Alliance's name", "type": "string"},
                    "ticker": {"description": "Alliance's ticker", "type": "string"},
                },
                "required": [
                    "creator_corporation_id",
                    "creator_id",
                    "date_founded",
                    "name",
                    "ticker",
                ],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_alliance.GetAlliancesAllianceIdResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_alliances(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_alliance.GetAlliancesResponse] | ValidationFailure:
    """Validate successful responses for GetAlliances.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_alliance.GetAlliancesResponse] | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetAlliances",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {"format": "int64", "type": "integer"},
                "type": "array",
                "uniqueItems": True,
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_alliance.GetAlliancesResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_alliances",
    "validate_get_alliances_alliance_id",
    "validate_get_alliances_alliance_id_corporations",
    "validate_get_alliances_alliance_id_icons",
]
