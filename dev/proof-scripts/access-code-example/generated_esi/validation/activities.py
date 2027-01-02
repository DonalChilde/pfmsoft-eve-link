"""Generated response validators for the Activities tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import activities as _models_activities


def validate_get_characters_mercenary_tactical_operations_detail(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_activities.GetCharactersMercenaryTacticalOperationsDetailResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersMercenaryTacticalOperationsDetail.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_activities.GetCharactersMercenaryTacticalOperationsDetailResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersMercenaryTacticalOperationsDetail",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "dungeon_type_id": {
                        "examples": [12367],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "expires": {
                        "description": "Moment the operation will expire",
                        "examples": ["2026-02-23T12:00:00Z"],
                        "format": "date-time",
                        "type": "string",
                    },
                    "id": {
                        "examples": ["3868eaed-8278-4cb7-9709-7d7de9c20dc7"],
                        "format": "uuid",
                        "type": "string",
                        "x-common-model": "true",
                    },
                    "mercenary_den_id": {
                        "examples": [1000000000001],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "state": {
                        "description": "Operation's state",
                        "enum": [
                            "Unspecified",
                            "Available",
                            "Started",
                            "Completed",
                            "Expired",
                            "Removed",
                        ],
                        "type": "string",
                        "x-enum-descriptions": [
                            "An unspecified state",
                            "Not started yet",
                            "Started",
                            "Completed",
                            "Expired",
                            "Removed (e.g. mercenary den removed)",
                        ],
                    },
                },
                "required": [
                    "id",
                    "mercenary_den_id",
                    "state",
                    "dungeon_type_id",
                    "expires",
                ],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_activities.GetCharactersMercenaryTacticalOperationsDetailResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_mercenary_tactical_operations_listing(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_activities.GetCharactersMercenaryTacticalOperationsListingResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersMercenaryTacticalOperationsListing.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_activities.GetCharactersMercenaryTacticalOperationsListingResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersMercenaryTacticalOperationsListing",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "operations": {
                        "description": "List of available operations",
                        "items": {
                            "properties": {
                                "id": {
                                    "examples": [
                                        "3868eaed-8278-4cb7-9709-7d7de9c20dc7"
                                    ],
                                    "format": "uuid",
                                    "type": "string",
                                    "x-common-model": "true",
                                },
                                "mercenary_den_id": {
                                    "examples": [1000000000001],
                                    "format": "int64",
                                    "type": "integer",
                                    "x-common-model": "true",
                                },
                            },
                            "required": ["id", "mercenary_den_id"],
                            "type": "object",
                        },
                        "type": "array",
                    }
                },
                "required": ["operations"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_activities.GetCharactersMercenaryTacticalOperationsListingResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_skyhooks_raidable(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_activities.GetSkyhooksRaidableResponse] | ValidationFailure
):
    """Validate successful responses for GetSkyhooksRaidable.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_activities.GetSkyhooksRaidableResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetSkyhooksRaidable",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "skyhooks": {
                        "description": "List of (upcoming) raidable Skyhooks",
                        "items": {
                            "properties": {
                                "planet_id": {
                                    "examples": [40000002],
                                    "format": "int64",
                                    "type": "integer",
                                    "x-common-model": "true",
                                },
                                "solar_system_id": {
                                    "examples": [30000001],
                                    "format": "int64",
                                    "type": "integer",
                                    "x-common-model": "true",
                                },
                                "theft_vulnerability": {
                                    "properties": {
                                        "end": {
                                            "description": "End time of the theft vulnerability window",
                                            "examples": ["2026-02-23T16:00:00Z"],
                                            "format": "date-time",
                                            "type": "string",
                                        },
                                        "start": {
                                            "description": "Start time of the theft vulnerability window",
                                            "examples": ["2026-02-23T12:00:00Z"],
                                            "format": "date-time",
                                            "type": "string",
                                        },
                                    },
                                    "required": ["start", "end"],
                                    "type": "object",
                                },
                            },
                            "required": [
                                "planet_id",
                                "solar_system_id",
                                "theft_vulnerability",
                            ],
                            "type": "object",
                        },
                        "type": "array",
                    }
                },
                "required": ["skyhooks"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_activities.GetSkyhooksRaidableResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_characters_mercenary_tactical_operations_detail",
    "validate_get_characters_mercenary_tactical_operations_listing",
    "validate_get_skyhooks_raidable",
]
