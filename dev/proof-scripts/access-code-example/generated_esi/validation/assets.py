"""Generated response validators for the Assets tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import assets as _models_assets


def validate_get_characters_character_id_assets(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_assets.GetCharactersCharacterIdAssetsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdAssets.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_assets.GetCharactersCharacterIdAssetsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdAssets",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "is_blueprint_copy": {"type": "boolean"},
                        "is_singleton": {"type": "boolean"},
                        "item_id": {"format": "int64", "type": "integer"},
                        "location_flag": {
                            "enum": [
                                "AssetSafety",
                                "AutoFit",
                                "BoosterBay",
                                "CapsuleerDeliveries",
                                "Cargo",
                                "CorporationGoalDeliveries",
                                "CorpseBay",
                                "Deliveries",
                                "DroneBay",
                                "ExpeditionHold",
                                "FighterBay",
                                "FighterTube0",
                                "FighterTube1",
                                "FighterTube2",
                                "FighterTube3",
                                "FighterTube4",
                                "FleetHangar",
                                "FrigateEscapeBay",
                                "Hangar",
                                "HangarAll",
                                "HiSlot0",
                                "HiSlot1",
                                "HiSlot2",
                                "HiSlot3",
                                "HiSlot4",
                                "HiSlot5",
                                "HiSlot6",
                                "HiSlot7",
                                "HiddenModifiers",
                                "Implant",
                                "InfrastructureHangar",
                                "LoSlot0",
                                "LoSlot1",
                                "LoSlot2",
                                "LoSlot3",
                                "LoSlot4",
                                "LoSlot5",
                                "LoSlot6",
                                "LoSlot7",
                                "Locked",
                                "MedSlot0",
                                "MedSlot1",
                                "MedSlot2",
                                "MedSlot3",
                                "MedSlot4",
                                "MedSlot5",
                                "MedSlot6",
                                "MedSlot7",
                                "MobileDepotHold",
                                "MoonMaterialBay",
                                "QuafeBay",
                                "RigSlot0",
                                "RigSlot1",
                                "RigSlot2",
                                "RigSlot3",
                                "RigSlot4",
                                "RigSlot5",
                                "RigSlot6",
                                "RigSlot7",
                                "ShipHangar",
                                "Skill",
                                "SpecializedAmmoHold",
                                "SpecializedAsteroidHold",
                                "SpecializedCommandCenterHold",
                                "SpecializedFuelBay",
                                "SpecializedGasHold",
                                "SpecializedIceHold",
                                "SpecializedIndustrialShipHold",
                                "SpecializedLargeShipHold",
                                "SpecializedMaterialBay",
                                "SpecializedMediumShipHold",
                                "SpecializedMineralHold",
                                "SpecializedOreHold",
                                "SpecializedPlanetaryCommoditiesHold",
                                "SpecializedSalvageHold",
                                "SpecializedShipHold",
                                "SpecializedSmallShipHold",
                                "StructureDeedBay",
                                "SubSystemBay",
                                "SubSystemSlot0",
                                "SubSystemSlot1",
                                "SubSystemSlot2",
                                "SubSystemSlot3",
                                "SubSystemSlot4",
                                "SubSystemSlot5",
                                "SubSystemSlot6",
                                "SubSystemSlot7",
                                "Unlocked",
                                "Wardrobe",
                            ],
                            "type": "string",
                        },
                        "location_id": {"format": "int64", "type": "integer"},
                        "location_type": {
                            "enum": ["station", "solar_system", "item", "other"],
                            "type": "string",
                        },
                        "quantity": {"format": "int64", "type": "integer"},
                        "type_id": {"format": "int64", "type": "integer"},
                    },
                    "required": [
                        "type_id",
                        "quantity",
                        "location_id",
                        "location_type",
                        "item_id",
                        "location_flag",
                        "is_singleton",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_assets.GetCharactersCharacterIdAssetsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_assets(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_assets.GetCorporationsCorporationIdAssetsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdAssets.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_assets.GetCorporationsCorporationIdAssetsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdAssets",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "is_blueprint_copy": {"type": "boolean"},
                        "is_singleton": {"type": "boolean"},
                        "item_id": {"format": "int64", "type": "integer"},
                        "location_flag": {
                            "enum": [
                                "AssetSafety",
                                "AutoFit",
                                "Bonus",
                                "Booster",
                                "BoosterBay",
                                "Capsule",
                                "CapsuleerDeliveries",
                                "Cargo",
                                "CorpDeliveries",
                                "CorpSAG1",
                                "CorpSAG2",
                                "CorpSAG3",
                                "CorpSAG4",
                                "CorpSAG5",
                                "CorpSAG6",
                                "CorpSAG7",
                                "CorporationGoalDeliveries",
                                "CrateLoot",
                                "Deliveries",
                                "DroneBay",
                                "DustBattle",
                                "DustDatabank",
                                "ExpeditionHold",
                                "FighterBay",
                                "FighterTube0",
                                "FighterTube1",
                                "FighterTube2",
                                "FighterTube3",
                                "FighterTube4",
                                "FleetHangar",
                                "FrigateEscapeBay",
                                "Hangar",
                                "HangarAll",
                                "HiSlot0",
                                "HiSlot1",
                                "HiSlot2",
                                "HiSlot3",
                                "HiSlot4",
                                "HiSlot5",
                                "HiSlot6",
                                "HiSlot7",
                                "HiddenModifiers",
                                "Implant",
                                "Impounded",
                                "InfrastructureHangar",
                                "JunkyardReprocessed",
                                "JunkyardTrashed",
                                "LoSlot0",
                                "LoSlot1",
                                "LoSlot2",
                                "LoSlot3",
                                "LoSlot4",
                                "LoSlot5",
                                "LoSlot6",
                                "LoSlot7",
                                "Locked",
                                "MedSlot0",
                                "MedSlot1",
                                "MedSlot2",
                                "MedSlot3",
                                "MedSlot4",
                                "MedSlot5",
                                "MedSlot6",
                                "MedSlot7",
                                "MobileDepotHold",
                                "MoonMaterialBay",
                                "OfficeFolder",
                                "Pilot",
                                "PlanetSurface",
                                "QuafeBay",
                                "QuantumCoreRoom",
                                "Reward",
                                "RigSlot0",
                                "RigSlot1",
                                "RigSlot2",
                                "RigSlot3",
                                "RigSlot4",
                                "RigSlot5",
                                "RigSlot6",
                                "RigSlot7",
                                "SecondaryStorage",
                                "ServiceSlot0",
                                "ServiceSlot1",
                                "ServiceSlot2",
                                "ServiceSlot3",
                                "ServiceSlot4",
                                "ServiceSlot5",
                                "ServiceSlot6",
                                "ServiceSlot7",
                                "ShipHangar",
                                "ShipOffline",
                                "Skill",
                                "SkillInTraining",
                                "SpecializedAmmoHold",
                                "SpecializedAsteroidHold",
                                "SpecializedCommandCenterHold",
                                "SpecializedFuelBay",
                                "SpecializedGasHold",
                                "SpecializedIceHold",
                                "SpecializedIndustrialShipHold",
                                "SpecializedLargeShipHold",
                                "SpecializedMaterialBay",
                                "SpecializedMediumShipHold",
                                "SpecializedMineralHold",
                                "SpecializedOreHold",
                                "SpecializedPlanetaryCommoditiesHold",
                                "SpecializedSalvageHold",
                                "SpecializedShipHold",
                                "SpecializedSmallShipHold",
                                "StructureActive",
                                "StructureFuel",
                                "StructureInactive",
                                "StructureOffline",
                                "SubSystemBay",
                                "SubSystemSlot0",
                                "SubSystemSlot1",
                                "SubSystemSlot2",
                                "SubSystemSlot3",
                                "SubSystemSlot4",
                                "SubSystemSlot5",
                                "SubSystemSlot6",
                                "SubSystemSlot7",
                                "Unlocked",
                                "Wallet",
                                "Wardrobe",
                            ],
                            "type": "string",
                        },
                        "location_id": {"format": "int64", "type": "integer"},
                        "location_type": {
                            "enum": ["station", "solar_system", "item", "other"],
                            "type": "string",
                        },
                        "quantity": {"format": "int64", "type": "integer"},
                        "type_id": {"format": "int64", "type": "integer"},
                    },
                    "required": [
                        "type_id",
                        "quantity",
                        "location_id",
                        "location_type",
                        "item_id",
                        "location_flag",
                        "is_singleton",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_assets.GetCorporationsCorporationIdAssetsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_post_characters_character_id_assets_locations(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_assets.PostCharactersCharacterIdAssetsLocationsResponse]
    | ValidationFailure
):
    """Validate successful responses for PostCharactersCharacterIdAssetsLocations.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_assets.PostCharactersCharacterIdAssetsLocationsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PostCharactersCharacterIdAssetsLocations",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "item_id": {"format": "int64", "type": "integer"},
                        "position": {
                            "properties": {
                                "x": {"format": "double", "type": "number"},
                                "y": {"format": "double", "type": "number"},
                                "z": {"format": "double", "type": "number"},
                            },
                            "required": ["x", "y", "z"],
                            "type": "object",
                        },
                    },
                    "required": ["item_id", "position"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_assets.PostCharactersCharacterIdAssetsLocationsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_post_characters_character_id_assets_names(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_assets.PostCharactersCharacterIdAssetsNamesResponse]
    | ValidationFailure
):
    """Validate successful responses for PostCharactersCharacterIdAssetsNames.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_assets.PostCharactersCharacterIdAssetsNamesResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PostCharactersCharacterIdAssetsNames",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "item_id": {"format": "int64", "type": "integer"},
                        "name": {"type": "string"},
                    },
                    "required": ["item_id", "name"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_assets.PostCharactersCharacterIdAssetsNamesResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_post_corporations_corporation_id_assets_locations(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_assets.PostCorporationsCorporationIdAssetsLocationsResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for PostCorporationsCorporationIdAssetsLocations.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_assets.PostCorporationsCorporationIdAssetsLocationsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PostCorporationsCorporationIdAssetsLocations",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "item_id": {"format": "int64", "type": "integer"},
                        "position": {
                            "properties": {
                                "x": {"format": "double", "type": "number"},
                                "y": {"format": "double", "type": "number"},
                                "z": {"format": "double", "type": "number"},
                            },
                            "required": ["x", "y", "z"],
                            "type": "object",
                        },
                    },
                    "required": ["item_id", "position"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_assets.PostCorporationsCorporationIdAssetsLocationsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_post_corporations_corporation_id_assets_names(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_assets.PostCorporationsCorporationIdAssetsNamesResponse]
    | ValidationFailure
):
    """Validate successful responses for PostCorporationsCorporationIdAssetsNames.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_assets.PostCorporationsCorporationIdAssetsNamesResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PostCorporationsCorporationIdAssetsNames",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "item_id": {"format": "int64", "type": "integer"},
                        "name": {"type": "string"},
                    },
                    "required": ["item_id", "name"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_assets.PostCorporationsCorporationIdAssetsNamesResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_characters_character_id_assets",
    "validate_get_corporations_corporation_id_assets",
    "validate_post_characters_character_id_assets_locations",
    "validate_post_characters_character_id_assets_names",
    "validate_post_corporations_corporation_id_assets_locations",
    "validate_post_corporations_corporation_id_assets_names",
]
