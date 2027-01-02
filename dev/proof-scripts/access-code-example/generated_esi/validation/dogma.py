"""Generated response validators for the Dogma tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import dogma as _models_dogma


def validate_get_dogma_attributes_attribute_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_dogma.GetDogmaAttributesAttributeIdResponse]
    | ValidationFailure
):
    """Validate successful responses for GetDogmaAttributesAttributeId.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_dogma.GetDogmaAttributesAttributeIdResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetDogmaAttributesAttributeId",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "attribute_id": {"format": "int64", "type": "integer"},
                    "default_value": {"format": "double", "type": "number"},
                    "description": {"type": "string"},
                    "display_name": {"type": "string"},
                    "high_is_good": {"type": "boolean"},
                    "icon_id": {"format": "int64", "type": "integer"},
                    "name": {"type": "string"},
                    "published": {"type": "boolean"},
                    "stackable": {"type": "boolean"},
                    "unit_id": {"format": "int64", "type": "integer"},
                },
                "required": ["attribute_id"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_dogma.GetDogmaAttributesAttributeIdResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_dogma_attributes(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_dogma.GetDogmaAttributesResponse] | ValidationFailure:
    """Validate successful responses for GetDogmaAttributes.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_dogma.GetDogmaAttributesResponse] | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetDogmaAttributes",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {"items": {"format": "int64", "type": "integer"}, "type": "array"}
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_dogma.GetDogmaAttributesResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_dogma_dynamic_items_type_id_item_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_dogma.GetDogmaDynamicItemsTypeIdItemIdResponse]
    | ValidationFailure
):
    """Validate successful responses for GetDogmaDynamicItemsTypeIdItemId.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_dogma.GetDogmaDynamicItemsTypeIdItemIdResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetDogmaDynamicItemsTypeIdItemId",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "created_by": {
                        "description": "The ID of the character who created the item",
                        "format": "int64",
                        "type": "integer",
                    },
                    "dogma_attributes": {
                        "items": {
                            "description": "dogma_attribute object",
                            "properties": {
                                "attribute_id": {"format": "int64", "type": "integer"},
                                "value": {"format": "double", "type": "number"},
                            },
                            "required": ["attribute_id", "value"],
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "dogma_effects": {
                        "items": {
                            "description": "dogma_effect object",
                            "properties": {
                                "effect_id": {"format": "int64", "type": "integer"},
                                "is_default": {"type": "boolean"},
                            },
                            "required": ["effect_id", "is_default"],
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "mutator_type_id": {
                        "description": "The type ID of the mutator used to generate the dynamic item.",
                        "format": "int64",
                        "type": "integer",
                    },
                    "source_type_id": {
                        "description": "The type ID of the source item the mutator was applied to create the dynamic item.",
                        "format": "int64",
                        "type": "integer",
                    },
                },
                "required": [
                    "dogma_attributes",
                    "dogma_effects",
                    "created_by",
                    "source_type_id",
                    "mutator_type_id",
                ],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_dogma.GetDogmaDynamicItemsTypeIdItemIdResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_dogma_effects_effect_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_dogma.GetDogmaEffectsEffectIdResponse] | ValidationFailure
):
    """Validate successful responses for GetDogmaEffectsEffectId.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_dogma.GetDogmaEffectsEffectIdResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetDogmaEffectsEffectId",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "description": {"type": "string"},
                    "disallow_auto_repeat": {"type": "boolean"},
                    "discharge_attribute_id": {"format": "int64", "type": "integer"},
                    "display_name": {"type": "string"},
                    "duration_attribute_id": {"format": "int64", "type": "integer"},
                    "effect_category": {"format": "int64", "type": "integer"},
                    "effect_id": {"format": "int64", "type": "integer"},
                    "electronic_chance": {"type": "boolean"},
                    "falloff_attribute_id": {"format": "int64", "type": "integer"},
                    "icon_id": {"format": "int64", "type": "integer"},
                    "is_assistance": {"type": "boolean"},
                    "is_offensive": {"type": "boolean"},
                    "is_warp_safe": {"type": "boolean"},
                    "modifiers": {
                        "items": {
                            "description": "modifier object",
                            "properties": {
                                "domain": {"type": "string"},
                                "effect_id": {"format": "int64", "type": "integer"},
                                "func": {"type": "string"},
                                "modified_attribute_id": {
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "modifying_attribute_id": {
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "operator": {"format": "int64", "type": "integer"},
                            },
                            "required": ["func"],
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "name": {"type": "string"},
                    "post_expression": {"format": "int64", "type": "integer"},
                    "pre_expression": {"format": "int64", "type": "integer"},
                    "published": {"type": "boolean"},
                    "range_attribute_id": {"format": "int64", "type": "integer"},
                    "range_chance": {"type": "boolean"},
                    "tracking_speed_attribute_id": {
                        "format": "int64",
                        "type": "integer",
                    },
                },
                "required": ["effect_id"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_dogma.GetDogmaEffectsEffectIdResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_dogma_effects(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_dogma.GetDogmaEffectsResponse] | ValidationFailure:
    """Validate successful responses for GetDogmaEffects.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_dogma.GetDogmaEffectsResponse] | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetDogmaEffects",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {"items": {"format": "int64", "type": "integer"}, "type": "array"}
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_dogma.GetDogmaEffectsResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_dogma_attributes",
    "validate_get_dogma_attributes_attribute_id",
    "validate_get_dogma_dynamic_items_type_id_item_id",
    "validate_get_dogma_effects",
    "validate_get_dogma_effects_effect_id",
]
