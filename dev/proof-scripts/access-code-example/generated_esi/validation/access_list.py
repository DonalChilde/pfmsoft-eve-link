"""Generated response validators for the Access List tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import access_list as _models_access_list


def validate_get_characters_access_lists_detail(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_access_list.GetCharactersAccessListsDetailResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersAccessListsDetail.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_access_list.GetCharactersAccessListsDetailResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersAccessListsDetail",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "description": {
                        "description": "The Access List's description",
                        "type": "string",
                    },
                    "id": {
                        "examples": [1],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "membership": {
                        "properties": {
                            "alliances": {
                                "description": "Alliances in the Access List",
                                "items": {
                                    "properties": {
                                        "access": {
                                            "description": "Alliance's access",
                                            "enum": [
                                                "Unspecified",
                                                "Allowed",
                                                "Blocked",
                                                "Manager",
                                                "Admin",
                                            ],
                                            "type": "string",
                                            "x-enum-descriptions": [
                                                "An unspecified access",
                                                "Member is allowed",
                                                "Member is blocked",
                                                "Member is a manager (characters only)",
                                                "Member is an admin (characters only)",
                                            ],
                                        },
                                        "alliance_id": {
                                            "examples": [99000001],
                                            "format": "int64",
                                            "type": "integer",
                                            "x-common-model": "true",
                                        },
                                    },
                                    "required": ["alliance_id", "access"],
                                    "type": "object",
                                },
                                "type": "array",
                            },
                            "allow_everyone": {
                                "description": "Whether everyone is allowed unless blocked",
                                "type": "boolean",
                            },
                            "characters": {
                                "description": "Characters in the Access List",
                                "items": {
                                    "properties": {
                                        "access": {
                                            "description": "Character's access",
                                            "enum": [
                                                "Unspecified",
                                                "Allowed",
                                                "Blocked",
                                                "Manager",
                                                "Admin",
                                            ],
                                            "type": "string",
                                            "x-enum-descriptions": [
                                                "An unspecified access",
                                                "Member is allowed",
                                                "Member is blocked",
                                                "Member is a manager (characters only)",
                                                "Member is an admin (characters only)",
                                            ],
                                        },
                                        "character_id": {
                                            "examples": [90000001],
                                            "format": "int64",
                                            "type": "integer",
                                            "x-common-model": "true",
                                        },
                                    },
                                    "required": ["character_id", "access"],
                                    "type": "object",
                                },
                                "type": "array",
                            },
                            "corporations": {
                                "description": "Corporations in the Access List",
                                "items": {
                                    "properties": {
                                        "access": {
                                            "description": "Corporation's access",
                                            "enum": [
                                                "Unspecified",
                                                "Allowed",
                                                "Blocked",
                                                "Manager",
                                                "Admin",
                                            ],
                                            "type": "string",
                                            "x-enum-descriptions": [
                                                "An unspecified access",
                                                "Member is allowed",
                                                "Member is blocked",
                                                "Member is a manager (characters only)",
                                                "Member is an admin (characters only)",
                                            ],
                                        },
                                        "corporation_id": {
                                            "examples": [98777771],
                                            "format": "int64",
                                            "type": "integer",
                                            "x-common-model": "true",
                                        },
                                    },
                                    "required": ["corporation_id", "access"],
                                    "type": "object",
                                },
                                "type": "array",
                            },
                        },
                        "required": [
                            "allow_everyone",
                            "alliances",
                            "corporations",
                            "characters",
                        ],
                        "type": "object",
                    },
                    "name": {"description": "The Access List's name", "type": "string"},
                },
                "required": ["id", "name", "description", "membership"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_access_list.GetCharactersAccessListsDetailResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_access_lists_listing(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_access_list.GetCharactersAccessListsListingResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersAccessListsListing.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_access_list.GetCharactersAccessListsListingResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersAccessListsListing",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "access_lists": {
                        "description": "List of Access Lists",
                        "items": {
                            "properties": {
                                "id": {
                                    "examples": [1],
                                    "format": "int64",
                                    "type": "integer",
                                    "x-common-model": "true",
                                }
                            },
                            "required": ["id"],
                            "type": "object",
                        },
                        "type": "array",
                    }
                },
                "required": ["access_lists"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_access_list.GetCharactersAccessListsListingResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_characters_access_lists_detail",
    "validate_get_characters_access_lists_listing",
]
