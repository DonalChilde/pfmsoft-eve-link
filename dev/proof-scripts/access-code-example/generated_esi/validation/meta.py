"""Generated response validators for the Meta tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import meta as _models_meta


def validate_get_meta_changelog(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_meta.GetMetaChangelogResponse] | ValidationFailure:
    """Validate successful responses for GetMetaChangelog.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_meta.GetMetaChangelogResponse] | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetMetaChangelog",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "changelog": {
                        "additionalProperties": {
                            "items": {
                                "properties": {
                                    "compatibility_date": {
                                        "examples": ["2025-08-26"],
                                        "format": "date",
                                        "type": "string",
                                        "x-common-model": "true",
                                    },
                                    "description": {
                                        "description": "Description",
                                        "examples": ["Updated response schema."],
                                        "type": "string",
                                    },
                                    "method": {
                                        "description": "HTTP method of the route",
                                        "enum": ["GET", "POST", "PUT", "DELETE"],
                                        "examples": ["GET"],
                                        "type": "string",
                                        "x-enum-descriptions": ["", "", "", ""],
                                    },
                                    "path": {
                                        "description": "Path of the route",
                                        "examples": ["/meta/changelog"],
                                        "type": "string",
                                    },
                                    "type": {
                                        "description": "Type of the change",
                                        "enum": [
                                            "breaking",
                                            "changed",
                                            "new",
                                            "removed",
                                        ],
                                        "examples": ["breaking"],
                                        "type": "string",
                                        "x-enum-descriptions": [
                                            "Breaking change",
                                            "Non-breaking change",
                                            "New route",
                                            "Removed route",
                                        ],
                                    },
                                },
                                "required": [
                                    "method",
                                    "path",
                                    "compatibility_date",
                                    "type",
                                    "description",
                                ],
                                "type": "object",
                            },
                            "type": "array",
                        },
                        "description": "Per date, list changes for that date",
                        "type": "object",
                    }
                },
                "required": ["changelog"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_meta.GetMetaChangelogResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_meta_compatibility_dates(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_meta.GetMetaCompatibilityDatesResponse] | ValidationFailure
):
    """Validate successful responses for GetMetaCompatibilityDates.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_meta.GetMetaCompatibilityDatesResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetMetaCompatibilityDates",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "compatibility_dates": {
                        "description": "List of compatibility dates.",
                        "items": {
                            "examples": ["2025-08-26"],
                            "format": "date",
                            "type": "string",
                            "x-common-model": "true",
                        },
                        "type": "array",
                    }
                },
                "required": ["compatibility_dates"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_meta.GetMetaCompatibilityDatesResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_meta_name(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_meta.GetMetaNameResponse] | ValidationFailure:
    """Validate successful responses for GetMetaName.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: ValidatedSuccess[_models_meta.GetMetaNameResponse] | ValidationFailure = (
        _validate_generated_response(
            success=success,
            operation_id="GetMetaName",
            compatibility_date="2026-11-19",
            response_schemas={
                200: {
                    "properties": {
                        "current": {
                            "description": "The name ESI is going by today. It was almost certainly something else last time you looked.",
                            "examples": ["EVE Spring Inebriation (ESI)"],
                            "type": "string",
                        },
                        "history": {
                            "description": "Every name ESI has ever gone by, newest first. It has never once been the same twice.",
                            "items": {
                                "properties": {
                                    "date": {
                                        "description": "The date ESI started insisting on this name (UTC-11).",
                                        "examples": ["2026-04-01"],
                                        "type": "string",
                                    },
                                    "name": {
                                        "description": "What those three letters allegedly stood for at the time.",
                                        "examples": ["EVE Spring Inebriation (ESI)"],
                                        "type": "string",
                                    },
                                },
                                "required": ["date", "name"],
                                "type": "object",
                            },
                            "type": "array",
                        },
                    },
                    "required": ["current", "history"],
                    "type": "object",
                }
            },
            decoders={
                200: lambda value: msgspec.convert(
                    value, type=_models_meta.GetMetaNameResponse, strict=True
                )
            },
            one_of_decoders={},
            one_of_tags={},
        )
    )
    return result


def validate_get_meta_status(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_meta.GetMetaStatusResponse] | ValidationFailure:
    """Validate successful responses for GetMetaStatus.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: ValidatedSuccess[_models_meta.GetMetaStatusResponse] | ValidationFailure = (
        _validate_generated_response(
            success=success,
            operation_id="GetMetaStatus",
            compatibility_date="2026-11-19",
            response_schemas={
                200: {
                    "properties": {
                        "routes": {
                            "description": "List of all API routes and their health status",
                            "items": {
                                "properties": {
                                    "method": {
                                        "description": "Route's HTTP method",
                                        "enum": ["GET", "POST", "PUT", "DELETE"],
                                        "type": "string",
                                        "x-enum-descriptions": ["", "", "", ""],
                                    },
                                    "path": {
                                        "description": "Route's HTTP path",
                                        "type": "string",
                                    },
                                    "status": {
                                        "description": "Route's health status",
                                        "enum": [
                                            "Unknown",
                                            "OK",
                                            "Degraded",
                                            "Down",
                                            "Recovering",
                                        ],
                                        "type": "string",
                                        "x-enum-descriptions": [
                                            "Unknown status",
                                            "Route is working as expected",
                                            "Route is working, but with degraded performance",
                                            "Route is not working",
                                            "Route is recovering",
                                        ],
                                    },
                                },
                                "required": ["method", "path", "status"],
                                "type": "object",
                            },
                            "type": "array",
                        }
                    },
                    "required": ["routes"],
                    "type": "object",
                }
            },
            decoders={
                200: lambda value: msgspec.convert(
                    value, type=_models_meta.GetMetaStatusResponse, strict=True
                )
            },
            one_of_decoders={},
            one_of_tags={},
        )
    )
    return result


__all__ = [
    "validate_get_meta_changelog",
    "validate_get_meta_compatibility_dates",
    "validate_get_meta_name",
    "validate_get_meta_status",
]
