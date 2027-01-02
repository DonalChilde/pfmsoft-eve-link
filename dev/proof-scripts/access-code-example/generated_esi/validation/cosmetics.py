"""Generated response validators for the Cosmetics tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import cosmetics as _models_cosmetics


def validate_get_characters_cosmetics_skinr_components(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_cosmetics.GetCharactersCosmeticsSkinrComponentsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCosmeticsSkinrComponents.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_cosmetics.GetCharactersCosmeticsSkinrComponentsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCosmeticsSkinrComponents",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "licenses": {
                        "description": "SKINR component licenses the character owns",
                        "items": {
                            "properties": {
                                "component_id": {
                                    "description": "ID of the component (see SDE for details)",
                                    "examples": [67890],
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "runs": {
                                    "description": "Remaining uses of this license",
                                    "oneOf": [
                                        {
                                            "properties": {
                                                "remaining": {
                                                    "description": "Runs remaining on license",
                                                    "format": "int64",
                                                    "type": "integer",
                                                }
                                            },
                                            "title": "remaining",
                                            "type": "object",
                                        },
                                        {
                                            "properties": {
                                                "unlimited": {
                                                    "description": "Whether the license has unlimited uses",
                                                    "type": "boolean",
                                                }
                                            },
                                            "title": "unlimited",
                                            "type": "object",
                                        },
                                    ],
                                },
                                "type": {
                                    "description": "Kind of component",
                                    "enum": ["nanocoating", "pattern"],
                                    "type": "string",
                                    "x-enum-descriptions": [
                                        "Nanocoating component",
                                        "Pattern component",
                                    ],
                                },
                            },
                            "required": ["component_id", "type", "runs"],
                            "type": "object",
                        },
                        "type": "array",
                    }
                },
                "required": ["licenses"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_cosmetics.GetCharactersCosmeticsSkinrComponentsResponse,
                strict=True,
            )
        },
        one_of_decoders={
            200: {
                ("properties", "licenses", "items", "properties", "runs"): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_cosmetics.CharactersCosmeticsSkinrComponentsItemRunsOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_cosmetics.CharactersCosmeticsSkinrComponentsItemRunsOption2,
                        strict=True,
                    ),
                }
            }
        },
        one_of_tags={
            200: {
                ("properties", "licenses", "items", "properties", "runs"): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCharactersCosmeticsSkinrComponents:200:properties/licenses/items/properties/runs:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCharactersCosmeticsSkinrComponents:200:properties/licenses/items/properties/runs:1",
                    ),
                }
            }
        },
    )
    return result


def validate_get_characters_cosmetics_skinr(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_cosmetics.GetCharactersCosmeticsSkinrResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCosmeticsSkinr.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_cosmetics.GetCharactersCosmeticsSkinrResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCosmeticsSkinr",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "licenses": {
                        "description": "SKINR licenses the character owns",
                        "items": {
                            "properties": {
                                "activated": {
                                    "description": "Whether this SKINR is activated",
                                    "type": "boolean",
                                },
                                "skinr_id": {
                                    "examples": [
                                        "00cbd91c168563120464ebe2eef0afadbe9c997774d353a9d3d6d78beb01b8c5"
                                    ],
                                    "type": "string",
                                },
                                "unactivated": {
                                    "description": "Number of unactivated copies of this SKINR",
                                    "examples": [3],
                                    "format": "int64",
                                    "type": "integer",
                                },
                            },
                            "required": ["skinr_id", "activated", "unactivated"],
                            "type": "object",
                        },
                        "type": "array",
                    }
                },
                "required": ["licenses"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_cosmetics.GetCharactersCosmeticsSkinrResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_cosmetics_skinr(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_cosmetics.GetCosmeticsSkinrResponse] | ValidationFailure:
    """Validate successful responses for GetCosmeticsSkinr.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_cosmetics.GetCosmeticsSkinrResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCosmeticsSkinr",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "creator_id": {
                        "examples": [90000001],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "id": {
                        "examples": [
                            "00cbd91c168563120464ebe2eef0afadbe9c997774d353a9d3d6d78beb01b8c5"
                        ],
                        "type": "string",
                    },
                    "layout": {
                        "properties": {
                            "pattern_blend_mode": {
                                "description": "Blend mode to use when compositing patterns",
                                "enum": [
                                    "normal",
                                    "subtract",
                                    "exclusion",
                                    "nested",
                                    "nested_inverted",
                                ],
                                "type": "string",
                                "x-enum-descriptions": [
                                    "Normal (overlay) blend mode",
                                    "Subtract blend mode",
                                    "Exclusion blend mode",
                                    "Nested blend mode",
                                    "Nested inverted blend mode",
                                ],
                            },
                            "slots": {
                                "description": "Cosmetic slots in the layout",
                                "items": {
                                    "properties": {
                                        "configuration": {
                                            "description": "Configuration of the cosmetic slot",
                                            "oneOf": [
                                                {
                                                    "properties": {
                                                        "nanocoating": {
                                                            "properties": {
                                                                "id": {
                                                                    "description": "ID of nanocoating component (see SDE for details)",
                                                                    "examples": [67890],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                }
                                                            },
                                                            "required": ["id"],
                                                            "type": "object",
                                                        }
                                                    },
                                                    "title": "nanocoating",
                                                    "type": "object",
                                                },
                                                {
                                                    "properties": {
                                                        "pattern": {
                                                            "properties": {
                                                                "configuration": {
                                                                    "properties": {
                                                                        "mirrored": {
                                                                            "description": "Whether to mirror the UV coordinates",
                                                                            "type": "boolean",
                                                                        },
                                                                        "projection": {
                                                                            "properties": {
                                                                                "slot1": {
                                                                                    "description": "Whether the pattern is projected on cosmetic slot 1",
                                                                                    "type": "boolean",
                                                                                },
                                                                                "slot2": {
                                                                                    "description": "Whether the pattern is projected on cosmetic slot 2",
                                                                                    "type": "boolean",
                                                                                },
                                                                                "slot3": {
                                                                                    "description": "Whether the pattern is projected on cosmetic slot 3",
                                                                                    "type": "boolean",
                                                                                },
                                                                                "slot4": {
                                                                                    "description": "Whether the pattern is projected on cosmetic slot 4",
                                                                                    "type": "boolean",
                                                                                },
                                                                            },
                                                                            "required": [
                                                                                "slot1",
                                                                                "slot2",
                                                                                "slot3",
                                                                                "slot4",
                                                                            ],
                                                                            "type": "object",
                                                                        },
                                                                        "transform": {
                                                                            "properties": {
                                                                                "position": {
                                                                                    "properties": {
                                                                                        "x": {
                                                                                            "description": "X coordinate",
                                                                                            "examples": [
                                                                                                0
                                                                                            ],
                                                                                            "format": "double",
                                                                                            "type": "number",
                                                                                        },
                                                                                        "y": {
                                                                                            "description": "Y coordinate",
                                                                                            "examples": [
                                                                                                0
                                                                                            ],
                                                                                            "format": "double",
                                                                                            "type": "number",
                                                                                        },
                                                                                        "z": {
                                                                                            "description": "Z coordinate",
                                                                                            "examples": [
                                                                                                0
                                                                                            ],
                                                                                            "format": "double",
                                                                                            "type": "number",
                                                                                        },
                                                                                    },
                                                                                    "required": [
                                                                                        "x",
                                                                                        "y",
                                                                                        "z",
                                                                                    ],
                                                                                    "type": "object",
                                                                                },
                                                                                "rotation": {
                                                                                    "properties": {
                                                                                        "w": {
                                                                                            "description": "W coordinate",
                                                                                            "examples": [
                                                                                                1
                                                                                            ],
                                                                                            "format": "double",
                                                                                            "type": "number",
                                                                                        },
                                                                                        "x": {
                                                                                            "description": "X coordinate",
                                                                                            "examples": [
                                                                                                1
                                                                                            ],
                                                                                            "format": "double",
                                                                                            "type": "number",
                                                                                        },
                                                                                        "y": {
                                                                                            "description": "Y coordinate",
                                                                                            "examples": [
                                                                                                0
                                                                                            ],
                                                                                            "format": "double",
                                                                                            "type": "number",
                                                                                        },
                                                                                        "z": {
                                                                                            "description": "Z coordinate",
                                                                                            "examples": [
                                                                                                0
                                                                                            ],
                                                                                            "format": "double",
                                                                                            "type": "number",
                                                                                        },
                                                                                    },
                                                                                    "required": [
                                                                                        "x",
                                                                                        "y",
                                                                                        "z",
                                                                                        "w",
                                                                                    ],
                                                                                    "type": "object",
                                                                                },
                                                                                "scaling": {
                                                                                    "properties": {
                                                                                        "x": {
                                                                                            "description": "X coordinate",
                                                                                            "examples": [
                                                                                                0
                                                                                            ],
                                                                                            "format": "double",
                                                                                            "type": "number",
                                                                                        },
                                                                                        "y": {
                                                                                            "description": "Y coordinate",
                                                                                            "examples": [
                                                                                                0
                                                                                            ],
                                                                                            "format": "double",
                                                                                            "type": "number",
                                                                                        },
                                                                                        "z": {
                                                                                            "description": "Z coordinate",
                                                                                            "examples": [
                                                                                                0
                                                                                            ],
                                                                                            "format": "double",
                                                                                            "type": "number",
                                                                                        },
                                                                                    },
                                                                                    "required": [
                                                                                        "x",
                                                                                        "y",
                                                                                        "z",
                                                                                    ],
                                                                                    "type": "object",
                                                                                },
                                                                            },
                                                                            "required": [
                                                                                "position",
                                                                                "rotation",
                                                                                "scaling",
                                                                            ],
                                                                            "type": "object",
                                                                        },
                                                                    },
                                                                    "required": [
                                                                        "projection",
                                                                        "transform",
                                                                        "mirrored",
                                                                    ],
                                                                    "type": "object",
                                                                },
                                                                "id": {
                                                                    "description": "ID of pattern component (see SDE for details)",
                                                                    "examples": [67890],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                },
                                                            },
                                                            "required": [
                                                                "id",
                                                                "configuration",
                                                            ],
                                                            "type": "object",
                                                        }
                                                    },
                                                    "title": "pattern",
                                                    "type": "object",
                                                },
                                            ],
                                        },
                                        "id": {
                                            "description": "ID of cosmetic slot (see SDE for details)",
                                            "examples": [1],
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "required": ["id", "configuration"],
                                    "type": "object",
                                },
                                "type": "array",
                            },
                        },
                        "required": ["slots", "pattern_blend_mode"],
                        "type": "object",
                    },
                    "line": {"description": "SKINR line name", "type": "string"},
                    "name": {"description": "SKINR name", "type": "string"},
                    "ship_type_id": {
                        "examples": [587],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "tier": {
                        "properties": {
                            "level": {
                                "description": "SKINR tier level",
                                "examples": [1],
                                "format": "int64",
                                "type": "integer",
                            }
                        },
                        "required": ["level"],
                        "type": "object",
                    },
                },
                "required": [
                    "id",
                    "name",
                    "creator_id",
                    "ship_type_id",
                    "tier",
                    "layout",
                ],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_cosmetics.GetCosmeticsSkinrResponse, strict=True
            )
        },
        one_of_decoders={
            200: {
                (
                    "properties",
                    "layout",
                    "properties",
                    "slots",
                    "items",
                    "properties",
                    "configuration",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_cosmetics.CosmeticsSkinrLayoutslotConfigurationOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_cosmetics.CosmeticsSkinrLayoutslotConfigurationOption2,
                        strict=True,
                    ),
                }
            }
        },
        one_of_tags={
            200: {
                (
                    "properties",
                    "layout",
                    "properties",
                    "slots",
                    "items",
                    "properties",
                    "configuration",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCosmeticsSkinr:200:properties/layout/properties/slots/items/properties/configuration:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCosmeticsSkinr:200:properties/layout/properties/slots/items/properties/configuration:1",
                    ),
                }
            }
        },
    )
    return result


__all__ = [
    "validate_get_characters_cosmetics_skinr",
    "validate_get_characters_cosmetics_skinr_components",
    "validate_get_cosmetics_skinr",
]
