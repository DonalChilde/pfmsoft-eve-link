"""Generated response validators for the Paragon Hub tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import paragon_hub as _models_paragon_hub


def validate_get_characters_paragon_hub_skinr(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_paragon_hub.GetCharactersParagonHubSkinrResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersParagonHubSkinr.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_paragon_hub.GetCharactersParagonHubSkinrResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersParagonHubSkinr",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "cursor": {
                        "properties": {
                            "after": {
                                "description": "Cursor to use as 'after' in your next request, to continue walking forwards in time.",
                                "type": "string",
                            },
                            "before": {
                                "description": "Cursor to use as 'before' in your next request, to continue walking backwards in time.",
                                "type": "string",
                            },
                        },
                        "type": "object",
                    },
                    "listings": {
                        "description": "Page of SKINR listings the character has posted",
                        "items": {
                            "properties": {
                                "created": {
                                    "description": "When the listing was created",
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "expires": {
                                    "description": "When the listing expires",
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "id": {
                                    "examples": [
                                        "3868eaed-8278-4cb7-9709-7d7de9c20dc7"
                                    ],
                                    "format": "uuid",
                                    "type": "string",
                                    "x-common-model": "true",
                                },
                                "last_modified": {
                                    "description": "When this listing was last retrieved from the game",
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "price": {
                                    "description": "Asking price of the listing",
                                    "oneOf": [
                                        {
                                            "properties": {
                                                "isk": {
                                                    "description": "Price in ISK",
                                                    "format": "double",
                                                    "type": "number",
                                                }
                                            },
                                            "title": "isk",
                                            "type": "object",
                                        },
                                        {
                                            "properties": {
                                                "plex": {
                                                    "description": "Price in PLEX",
                                                    "format": "int64",
                                                    "type": "integer",
                                                }
                                            },
                                            "title": "plex",
                                            "type": "object",
                                        },
                                    ],
                                },
                                "quantity": {
                                    "description": "How many licenses remain in this listing",
                                    "examples": [3],
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "seller_id": {
                                    "examples": [90000001],
                                    "format": "int64",
                                    "type": "integer",
                                    "x-common-model": "true",
                                },
                                "skinr_id": {
                                    "examples": [
                                        "00cbd91c168563120464ebe2eef0afadbe9c997774d353a9d3d6d78beb01b8c5"
                                    ],
                                    "type": "string",
                                },
                                "state": {
                                    "description": "Lifecycle state of the listing",
                                    "enum": [
                                        "listed",
                                        "sold_out",
                                        "expired",
                                        "removed",
                                    ],
                                    "type": "string",
                                    "x-enum-descriptions": [
                                        "The listing is live and has licenses available",
                                        "All licenses in the listing have been sold",
                                        "The listing reached its expiry time",
                                        "The listing was cancelled or invalidated",
                                    ],
                                },
                                "target": {
                                    "description": "Who the listing is visible to",
                                    "oneOf": [
                                        {
                                            "properties": {
                                                "character_id": {
                                                    "examples": [90000001],
                                                    "format": "int64",
                                                    "type": "integer",
                                                    "x-common-model": "true",
                                                }
                                            },
                                            "title": "character_id",
                                            "type": "object",
                                        },
                                        {
                                            "properties": {
                                                "corporation_id": {
                                                    "examples": [98777771],
                                                    "format": "int64",
                                                    "type": "integer",
                                                    "x-common-model": "true",
                                                }
                                            },
                                            "title": "corporation_id",
                                            "type": "object",
                                        },
                                        {
                                            "properties": {
                                                "alliance_id": {
                                                    "examples": [99000001],
                                                    "format": "int64",
                                                    "type": "integer",
                                                    "x-common-model": "true",
                                                }
                                            },
                                            "title": "alliance_id",
                                            "type": "object",
                                        },
                                        {
                                            "properties": {
                                                "public": {
                                                    "description": "Whether the listing is visible to everyone",
                                                    "type": "boolean",
                                                }
                                            },
                                            "title": "public",
                                            "type": "object",
                                        },
                                    ],
                                },
                            },
                            "required": [
                                "id",
                                "state",
                                "last_modified",
                                "seller_id",
                                "skinr_id",
                                "created",
                                "expires",
                                "quantity",
                                "price",
                                "target",
                            ],
                            "type": "object",
                        },
                        "type": "array",
                    },
                },
                "required": ["listings"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_paragon_hub.GetCharactersParagonHubSkinrResponse,
                strict=True,
            )
        },
        one_of_decoders={
            200: {
                ("properties", "listings", "items", "properties", "price"): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_paragon_hub.CharactersParagonHubSkinrItemPriceOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_paragon_hub.CharactersParagonHubSkinrItemPriceOption2,
                        strict=True,
                    ),
                },
                ("properties", "listings", "items", "properties", "target"): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_paragon_hub.CharactersParagonHubSkinrItemTargetOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_paragon_hub.CharactersParagonHubSkinrItemTargetOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_paragon_hub.CharactersParagonHubSkinrItemTargetOption3,
                        strict=True,
                    ),
                    3: lambda value: msgspec.convert(
                        value,
                        type=_models_paragon_hub.CharactersParagonHubSkinrItemTargetOption4,
                        strict=True,
                    ),
                },
            }
        },
        one_of_tags={
            200: {
                ("properties", "listings", "items", "properties", "price"): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCharactersParagonHubSkinr:200:properties/listings/items/properties/price:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCharactersParagonHubSkinr:200:properties/listings/items/properties/price:1",
                    ),
                },
                ("properties", "listings", "items", "properties", "target"): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCharactersParagonHubSkinr:200:properties/listings/items/properties/target:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCharactersParagonHubSkinr:200:properties/listings/items/properties/target:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCharactersParagonHubSkinr:200:properties/listings/items/properties/target:2",
                    ),
                    3: (
                        "_eve_link_oneof_tag",
                        "GetCharactersParagonHubSkinr:200:properties/listings/items/properties/target:3",
                    ),
                },
            }
        },
    )
    return result


def validate_get_paragon_hub_skinr_alliances(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_paragon_hub.GetParagonHubSkinrAlliancesResponse]
    | ValidationFailure
):
    """Validate successful responses for GetParagonHubSkinrAlliances.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_paragon_hub.GetParagonHubSkinrAlliancesResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetParagonHubSkinrAlliances",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "cursor": {
                        "properties": {
                            "after": {
                                "description": "Cursor to use as 'after' in your next request, to continue walking forwards in time.",
                                "type": "string",
                            },
                            "before": {
                                "description": "Cursor to use as 'before' in your next request, to continue walking backwards in time.",
                                "type": "string",
                            },
                        },
                        "type": "object",
                    },
                    "listings": {
                        "description": "Page of SKINR listings targeted at the alliance",
                        "items": {
                            "properties": {
                                "created": {
                                    "description": "When the listing was created",
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "expires": {
                                    "description": "When the listing expires",
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "id": {
                                    "examples": [
                                        "3868eaed-8278-4cb7-9709-7d7de9c20dc7"
                                    ],
                                    "format": "uuid",
                                    "type": "string",
                                    "x-common-model": "true",
                                },
                                "last_modified": {
                                    "description": "When this listing was last retrieved from the game",
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "price": {
                                    "description": "Asking price of the listing",
                                    "oneOf": [
                                        {
                                            "properties": {
                                                "isk": {
                                                    "description": "Price in ISK",
                                                    "format": "double",
                                                    "type": "number",
                                                }
                                            },
                                            "title": "isk",
                                            "type": "object",
                                        },
                                        {
                                            "properties": {
                                                "plex": {
                                                    "description": "Price in PLEX",
                                                    "format": "int64",
                                                    "type": "integer",
                                                }
                                            },
                                            "title": "plex",
                                            "type": "object",
                                        },
                                    ],
                                },
                                "quantity": {
                                    "description": "How many licenses remain in this listing",
                                    "examples": [3],
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "seller_id": {
                                    "examples": [90000001],
                                    "format": "int64",
                                    "type": "integer",
                                    "x-common-model": "true",
                                },
                                "skinr_id": {
                                    "examples": [
                                        "00cbd91c168563120464ebe2eef0afadbe9c997774d353a9d3d6d78beb01b8c5"
                                    ],
                                    "type": "string",
                                },
                                "state": {
                                    "description": "Lifecycle state of the listing",
                                    "enum": [
                                        "listed",
                                        "sold_out",
                                        "expired",
                                        "removed",
                                    ],
                                    "type": "string",
                                    "x-enum-descriptions": [
                                        "The listing is live and has licenses available",
                                        "All licenses in the listing have been sold",
                                        "The listing reached its expiry time",
                                        "The listing was cancelled",
                                    ],
                                },
                            },
                            "required": [
                                "id",
                                "state",
                                "last_modified",
                                "seller_id",
                                "skinr_id",
                                "created",
                                "expires",
                                "quantity",
                                "price",
                            ],
                            "type": "object",
                        },
                        "type": "array",
                    },
                },
                "required": ["listings"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_paragon_hub.GetParagonHubSkinrAlliancesResponse,
                strict=True,
            )
        },
        one_of_decoders={
            200: {
                ("properties", "listings", "items", "properties", "price"): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_paragon_hub.ParagonHubSkinrInternalItemPriceOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_paragon_hub.ParagonHubSkinrInternalItemPriceOption2,
                        strict=True,
                    ),
                }
            }
        },
        one_of_tags={
            200: {
                ("properties", "listings", "items", "properties", "price"): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetParagonHubSkinrAlliances:200:properties/listings/items/properties/price:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetParagonHubSkinrAlliances:200:properties/listings/items/properties/price:1",
                    ),
                }
            }
        },
    )
    return result


def validate_get_paragon_hub_skinr_characters(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_paragon_hub.GetParagonHubSkinrCharactersResponse]
    | ValidationFailure
):
    """Validate successful responses for GetParagonHubSkinrCharacters.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_paragon_hub.GetParagonHubSkinrCharactersResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetParagonHubSkinrCharacters",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "cursor": {
                        "properties": {
                            "after": {
                                "description": "Cursor to use as 'after' in your next request, to continue walking forwards in time.",
                                "type": "string",
                            },
                            "before": {
                                "description": "Cursor to use as 'before' in your next request, to continue walking backwards in time.",
                                "type": "string",
                            },
                        },
                        "type": "object",
                    },
                    "listings": {
                        "description": "Page of SKINR listings targeted at the character",
                        "items": {
                            "properties": {
                                "created": {
                                    "description": "When the listing was created",
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "expires": {
                                    "description": "When the listing expires",
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "id": {
                                    "examples": [
                                        "3868eaed-8278-4cb7-9709-7d7de9c20dc7"
                                    ],
                                    "format": "uuid",
                                    "type": "string",
                                    "x-common-model": "true",
                                },
                                "last_modified": {
                                    "description": "When this listing was last retrieved from the game",
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "price": {
                                    "description": "Asking price of the listing",
                                    "oneOf": [
                                        {
                                            "properties": {
                                                "isk": {
                                                    "description": "Price in ISK",
                                                    "format": "double",
                                                    "type": "number",
                                                }
                                            },
                                            "title": "isk",
                                            "type": "object",
                                        },
                                        {
                                            "properties": {
                                                "plex": {
                                                    "description": "Price in PLEX",
                                                    "format": "int64",
                                                    "type": "integer",
                                                }
                                            },
                                            "title": "plex",
                                            "type": "object",
                                        },
                                    ],
                                },
                                "quantity": {
                                    "description": "How many licenses remain in this listing",
                                    "examples": [3],
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "seller_id": {
                                    "examples": [90000001],
                                    "format": "int64",
                                    "type": "integer",
                                    "x-common-model": "true",
                                },
                                "skinr_id": {
                                    "examples": [
                                        "00cbd91c168563120464ebe2eef0afadbe9c997774d353a9d3d6d78beb01b8c5"
                                    ],
                                    "type": "string",
                                },
                                "state": {
                                    "description": "Lifecycle state of the listing",
                                    "enum": [
                                        "listed",
                                        "sold_out",
                                        "expired",
                                        "removed",
                                    ],
                                    "type": "string",
                                    "x-enum-descriptions": [
                                        "The listing is live and has licenses available",
                                        "All licenses in the listing have been sold",
                                        "The listing reached its expiry time",
                                        "The listing was cancelled",
                                    ],
                                },
                            },
                            "required": [
                                "id",
                                "state",
                                "last_modified",
                                "seller_id",
                                "skinr_id",
                                "created",
                                "expires",
                                "quantity",
                                "price",
                            ],
                            "type": "object",
                        },
                        "type": "array",
                    },
                },
                "required": ["listings"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_paragon_hub.GetParagonHubSkinrCharactersResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_paragon_hub_skinr_corporations(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_paragon_hub.GetParagonHubSkinrCorporationsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetParagonHubSkinrCorporations.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_paragon_hub.GetParagonHubSkinrCorporationsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetParagonHubSkinrCorporations",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "cursor": {
                        "properties": {
                            "after": {
                                "description": "Cursor to use as 'after' in your next request, to continue walking forwards in time.",
                                "type": "string",
                            },
                            "before": {
                                "description": "Cursor to use as 'before' in your next request, to continue walking backwards in time.",
                                "type": "string",
                            },
                        },
                        "type": "object",
                    },
                    "listings": {
                        "description": "Page of SKINR listings targeted at the corporation",
                        "items": {
                            "properties": {
                                "created": {
                                    "description": "When the listing was created",
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "expires": {
                                    "description": "When the listing expires",
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "id": {
                                    "examples": [
                                        "3868eaed-8278-4cb7-9709-7d7de9c20dc7"
                                    ],
                                    "format": "uuid",
                                    "type": "string",
                                    "x-common-model": "true",
                                },
                                "last_modified": {
                                    "description": "When this listing was last retrieved from the game",
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "price": {
                                    "description": "Asking price of the listing",
                                    "oneOf": [
                                        {
                                            "properties": {
                                                "isk": {
                                                    "description": "Price in ISK",
                                                    "format": "double",
                                                    "type": "number",
                                                }
                                            },
                                            "title": "isk",
                                            "type": "object",
                                        },
                                        {
                                            "properties": {
                                                "plex": {
                                                    "description": "Price in PLEX",
                                                    "format": "int64",
                                                    "type": "integer",
                                                }
                                            },
                                            "title": "plex",
                                            "type": "object",
                                        },
                                    ],
                                },
                                "quantity": {
                                    "description": "How many licenses remain in this listing",
                                    "examples": [3],
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "seller_id": {
                                    "examples": [90000001],
                                    "format": "int64",
                                    "type": "integer",
                                    "x-common-model": "true",
                                },
                                "skinr_id": {
                                    "examples": [
                                        "00cbd91c168563120464ebe2eef0afadbe9c997774d353a9d3d6d78beb01b8c5"
                                    ],
                                    "type": "string",
                                },
                                "state": {
                                    "description": "Lifecycle state of the listing",
                                    "enum": [
                                        "listed",
                                        "sold_out",
                                        "expired",
                                        "removed",
                                    ],
                                    "type": "string",
                                    "x-enum-descriptions": [
                                        "The listing is live and has licenses available",
                                        "All licenses in the listing have been sold",
                                        "The listing reached its expiry time",
                                        "The listing was cancelled",
                                    ],
                                },
                            },
                            "required": [
                                "id",
                                "state",
                                "last_modified",
                                "seller_id",
                                "skinr_id",
                                "created",
                                "expires",
                                "quantity",
                                "price",
                            ],
                            "type": "object",
                        },
                        "type": "array",
                    },
                },
                "required": ["listings"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_paragon_hub.GetParagonHubSkinrCorporationsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_paragon_hub_skinr(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_paragon_hub.GetParagonHubSkinrResponse] | ValidationFailure
):
    """Validate successful responses for GetParagonHubSkinr.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_paragon_hub.GetParagonHubSkinrResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetParagonHubSkinr",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "cursor": {
                        "properties": {
                            "after": {
                                "description": "Cursor to use as 'after' in your next request, to continue walking forwards in time.",
                                "type": "string",
                            },
                            "before": {
                                "description": "Cursor to use as 'before' in your next request, to continue walking backwards in time.",
                                "type": "string",
                            },
                        },
                        "type": "object",
                    },
                    "listings": {
                        "description": "Page of public SKINR listings",
                        "items": {
                            "properties": {
                                "created": {
                                    "description": "When the listing was created",
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "expires": {
                                    "description": "When the listing expires",
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "id": {
                                    "examples": [
                                        "3868eaed-8278-4cb7-9709-7d7de9c20dc7"
                                    ],
                                    "format": "uuid",
                                    "type": "string",
                                    "x-common-model": "true",
                                },
                                "last_modified": {
                                    "description": "When this listing was last retrieved from the game",
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "price": {
                                    "description": "Asking price of the listing",
                                    "oneOf": [
                                        {
                                            "properties": {
                                                "isk": {
                                                    "description": "Price in ISK",
                                                    "format": "double",
                                                    "type": "number",
                                                }
                                            },
                                            "title": "isk",
                                            "type": "object",
                                        },
                                        {
                                            "properties": {
                                                "plex": {
                                                    "description": "Price in PLEX",
                                                    "format": "int64",
                                                    "type": "integer",
                                                }
                                            },
                                            "title": "plex",
                                            "type": "object",
                                        },
                                    ],
                                },
                                "quantity": {
                                    "description": "How many licenses remain in this listing",
                                    "examples": [3],
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "seller_id": {
                                    "examples": [90000001],
                                    "format": "int64",
                                    "type": "integer",
                                    "x-common-model": "true",
                                },
                                "skinr_id": {
                                    "examples": [
                                        "00cbd91c168563120464ebe2eef0afadbe9c997774d353a9d3d6d78beb01b8c5"
                                    ],
                                    "type": "string",
                                },
                                "state": {
                                    "description": "Lifecycle state of the listing",
                                    "enum": [
                                        "listed",
                                        "sold_out",
                                        "expired",
                                        "removed",
                                    ],
                                    "type": "string",
                                    "x-enum-descriptions": [
                                        "The listing is live and has licenses available",
                                        "All licenses in the listing have been sold",
                                        "The listing reached its expiry time",
                                        "The listing was cancelled",
                                    ],
                                },
                            },
                            "required": [
                                "id",
                                "state",
                                "last_modified",
                                "seller_id",
                                "skinr_id",
                                "created",
                                "expires",
                                "quantity",
                                "price",
                            ],
                            "type": "object",
                        },
                        "type": "array",
                    },
                },
                "required": ["listings"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_paragon_hub.GetParagonHubSkinrResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_characters_paragon_hub_skinr",
    "validate_get_paragon_hub_skinr",
    "validate_get_paragon_hub_skinr_alliances",
    "validate_get_paragon_hub_skinr_characters",
    "validate_get_paragon_hub_skinr_corporations",
]
