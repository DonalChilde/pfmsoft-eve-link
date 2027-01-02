"""Generated response models for Cosmetics."""

from typing import Literal

import msgspec


class CharactersCosmeticsSkinrComponentsItemRunsOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCharactersCosmeticsSkinrComponents:200:properties/licenses/items/properties/runs:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCharactersCosmeticsSkinrComponents."""

    remaining: int | msgspec.UnsetType = msgspec.UNSET


class CharactersCosmeticsSkinrComponentsItemRunsOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCharactersCosmeticsSkinrComponents:200:properties/licenses/items/properties/runs:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCharactersCosmeticsSkinrComponents."""

    unlimited: bool | msgspec.UnsetType = msgspec.UNSET


type CharactersCosmeticsSkinrComponentsItemTypeEnum = Literal["nanocoating", "pattern"]


class CharactersCosmeticsSkinrComponentsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCosmeticsSkinrComponents."""

    component_id: int
    runs: (
        CharactersCosmeticsSkinrComponentsItemRunsOption1
        | CharactersCosmeticsSkinrComponentsItemRunsOption2
    )
    type: CharactersCosmeticsSkinrComponentsItemTypeEnum


class GetCharactersCosmeticsSkinrComponentsResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCosmeticsSkinrComponents."""

    licenses: list[CharactersCosmeticsSkinrComponentsItem]


class CharactersCosmeticsSkinrItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCosmeticsSkinr."""

    activated: bool
    skinr_id: str
    unactivated: int


class GetCharactersCosmeticsSkinrResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCosmeticsSkinr."""

    licenses: list[CharactersCosmeticsSkinrItem]


type CosmeticsSkinrLayoutPatternBlendModeEnum = Literal[
    "normal", "subtract", "exclusion", "nested", "nested_inverted"
]


class CosmeticsSkinrSlotnanocoating(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCosmeticsSkinr."""

    id: int


class CosmeticsSkinrLayoutslotConfigurationOption1(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCosmeticsSkinr:200:properties/layout/properties/slots/items/properties/configuration:0",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCosmeticsSkinr."""

    nanocoating: CosmeticsSkinrSlotnanocoating | msgspec.UnsetType = msgspec.UNSET


class CosmeticsSkinrPatternprojection(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCosmeticsSkinr."""

    slot1: bool
    slot2: bool
    slot3: bool
    slot4: bool


class CosmeticsSkinrVector3(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCosmeticsSkinr."""

    x: float
    y: float
    z: float


class CosmeticsSkinrVector4(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCosmeticsSkinr."""

    w: float
    x: float
    y: float
    z: float


class CosmeticsSkinrPatterntransform(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCosmeticsSkinr."""

    position: CosmeticsSkinrVector3
    rotation: CosmeticsSkinrVector4
    scaling: CosmeticsSkinrVector3


class CosmeticsSkinrPatternconfiguration(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCosmeticsSkinr."""

    mirrored: bool
    projection: CosmeticsSkinrPatternprojection
    transform: CosmeticsSkinrPatterntransform


class CosmeticsSkinrSlotpattern(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCosmeticsSkinr."""

    configuration: CosmeticsSkinrPatternconfiguration
    id: int


class CosmeticsSkinrLayoutslotConfigurationOption2(
    msgspec.Struct,
    frozen=True,
    forbid_unknown_fields=True,
    kw_only=True,
    tag="GetCosmeticsSkinr:200:properties/layout/properties/slots/items/properties/configuration:1",
    tag_field="_eve_link_oneof_tag",
):
    """Response object for GetCosmeticsSkinr."""

    pattern: CosmeticsSkinrSlotpattern | msgspec.UnsetType = msgspec.UNSET


class CosmeticsSkinrLayoutslot(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCosmeticsSkinr."""

    configuration: (
        CosmeticsSkinrLayoutslotConfigurationOption1
        | CosmeticsSkinrLayoutslotConfigurationOption2
    )
    id: int


class CosmeticsSkinrLayout(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCosmeticsSkinr."""

    pattern_blend_mode: CosmeticsSkinrLayoutPatternBlendModeEnum
    slots: list[CosmeticsSkinrLayoutslot]


class CosmeticsSkinrTier(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCosmeticsSkinr."""

    level: int


class GetCosmeticsSkinrResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCosmeticsSkinr."""

    creator_id: int
    id: str
    layout: CosmeticsSkinrLayout
    line: str | msgspec.UnsetType = msgspec.UNSET
    name: str
    ship_type_id: int
    tier: CosmeticsSkinrTier


__all__ = [
    "CharactersCosmeticsSkinrComponentsItem",
    "CharactersCosmeticsSkinrComponentsItemRunsOption1",
    "CharactersCosmeticsSkinrComponentsItemRunsOption2",
    "CharactersCosmeticsSkinrComponentsItemTypeEnum",
    "CharactersCosmeticsSkinrItem",
    "CosmeticsSkinrLayout",
    "CosmeticsSkinrLayoutPatternBlendModeEnum",
    "CosmeticsSkinrLayoutslot",
    "CosmeticsSkinrLayoutslotConfigurationOption1",
    "CosmeticsSkinrLayoutslotConfigurationOption2",
    "CosmeticsSkinrPatternconfiguration",
    "CosmeticsSkinrPatternprojection",
    "CosmeticsSkinrPatterntransform",
    "CosmeticsSkinrSlotnanocoating",
    "CosmeticsSkinrSlotpattern",
    "CosmeticsSkinrTier",
    "CosmeticsSkinrVector3",
    "CosmeticsSkinrVector4",
    "GetCharactersCosmeticsSkinrComponentsResponse",
    "GetCharactersCosmeticsSkinrResponse",
    "GetCosmeticsSkinrResponse",
]
