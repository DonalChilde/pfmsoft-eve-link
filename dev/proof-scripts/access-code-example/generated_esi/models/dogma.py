"""Generated response models for Dogma."""

import msgspec


class GetDogmaAttributesAttributeIdResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetDogmaAttributesAttributeId."""

    attribute_id: int
    default_value: float | msgspec.UnsetType = msgspec.UNSET
    description: str | msgspec.UnsetType = msgspec.UNSET
    display_name: str | msgspec.UnsetType = msgspec.UNSET
    high_is_good: bool | msgspec.UnsetType = msgspec.UNSET
    icon_id: int | msgspec.UnsetType = msgspec.UNSET
    name: str | msgspec.UnsetType = msgspec.UNSET
    published: bool | msgspec.UnsetType = msgspec.UNSET
    stackable: bool | msgspec.UnsetType = msgspec.UNSET
    unit_id: int | msgspec.UnsetType = msgspec.UNSET


type GetDogmaAttributesResponse = list[int]


class GetDogmaDynamicItemsTypeIdItemIdResponseDogmaAttributesItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetDogmaDynamicItemsTypeIdItemId.

    dogma_attribute object
    """

    attribute_id: int
    value: float


class GetDogmaDynamicItemsTypeIdItemIdResponseDogmaEffectsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetDogmaDynamicItemsTypeIdItemId.

    dogma_effect object
    """

    effect_id: int
    is_default: bool


class GetDogmaDynamicItemsTypeIdItemIdResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetDogmaDynamicItemsTypeIdItemId."""

    created_by: int
    dogma_attributes: list[GetDogmaDynamicItemsTypeIdItemIdResponseDogmaAttributesItem]
    dogma_effects: list[GetDogmaDynamicItemsTypeIdItemIdResponseDogmaEffectsItem]
    mutator_type_id: int
    source_type_id: int


class GetDogmaEffectsEffectIdResponseModifiersItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetDogmaEffectsEffectId.

    modifier object
    """

    domain: str | msgspec.UnsetType = msgspec.UNSET
    effect_id: int | msgspec.UnsetType = msgspec.UNSET
    func: str
    modified_attribute_id: int | msgspec.UnsetType = msgspec.UNSET
    modifying_attribute_id: int | msgspec.UnsetType = msgspec.UNSET
    operator: int | msgspec.UnsetType = msgspec.UNSET


class GetDogmaEffectsEffectIdResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetDogmaEffectsEffectId."""

    description: str | msgspec.UnsetType = msgspec.UNSET
    disallow_auto_repeat: bool | msgspec.UnsetType = msgspec.UNSET
    discharge_attribute_id: int | msgspec.UnsetType = msgspec.UNSET
    display_name: str | msgspec.UnsetType = msgspec.UNSET
    duration_attribute_id: int | msgspec.UnsetType = msgspec.UNSET
    effect_category: int | msgspec.UnsetType = msgspec.UNSET
    effect_id: int
    electronic_chance: bool | msgspec.UnsetType = msgspec.UNSET
    falloff_attribute_id: int | msgspec.UnsetType = msgspec.UNSET
    icon_id: int | msgspec.UnsetType = msgspec.UNSET
    is_assistance: bool | msgspec.UnsetType = msgspec.UNSET
    is_offensive: bool | msgspec.UnsetType = msgspec.UNSET
    is_warp_safe: bool | msgspec.UnsetType = msgspec.UNSET
    modifiers: (
        list[GetDogmaEffectsEffectIdResponseModifiersItem] | msgspec.UnsetType
    ) = msgspec.UNSET
    name: str | msgspec.UnsetType = msgspec.UNSET
    post_expression: int | msgspec.UnsetType = msgspec.UNSET
    pre_expression: int | msgspec.UnsetType = msgspec.UNSET
    published: bool | msgspec.UnsetType = msgspec.UNSET
    range_attribute_id: int | msgspec.UnsetType = msgspec.UNSET
    range_chance: bool | msgspec.UnsetType = msgspec.UNSET
    tracking_speed_attribute_id: int | msgspec.UnsetType = msgspec.UNSET


type GetDogmaEffectsResponse = list[int]

__all__ = [
    "GetDogmaAttributesAttributeIdResponse",
    "GetDogmaAttributesResponse",
    "GetDogmaDynamicItemsTypeIdItemIdResponse",
    "GetDogmaDynamicItemsTypeIdItemIdResponseDogmaAttributesItem",
    "GetDogmaDynamicItemsTypeIdItemIdResponseDogmaEffectsItem",
    "GetDogmaEffectsEffectIdResponse",
    "GetDogmaEffectsEffectIdResponseModifiersItem",
    "GetDogmaEffectsResponse",
]
