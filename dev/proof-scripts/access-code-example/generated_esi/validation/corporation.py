"""Generated response validators for the Corporation tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import corporation as _models_corporation


def validate_get_corporations_corporation_id_alliancehistory(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_corporation.GetCorporationsCorporationIdAlliancehistoryResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdAlliancehistory.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_corporation.GetCorporationsCorporationIdAlliancehistoryResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdAlliancehistory",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "alliance_id": {"format": "int64", "type": "integer"},
                        "is_deleted": {
                            "description": "True if the alliance has been closed",
                            "type": "boolean",
                        },
                        "record_id": {
                            "description": "An incrementing ID that can be used to canonically establish order of records in cases where dates may be ambiguous",
                            "format": "int64",
                            "type": "integer",
                        },
                        "start_date": {"format": "date-time", "type": "string"},
                    },
                    "required": ["start_date", "record_id"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsCorporationIdAlliancehistoryResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_blueprints(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_corporation.GetCorporationsCorporationIdBlueprintsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdBlueprints.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_corporation.GetCorporationsCorporationIdBlueprintsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdBlueprints",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "item_id": {
                            "description": "Unique ID for this item.",
                            "format": "int64",
                            "type": "integer",
                        },
                        "location_flag": {
                            "description": "Type of the location_id",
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
                        "location_id": {
                            "description": "References a station, a ship or an item_id if this blueprint is located within a container.",
                            "format": "int64",
                            "type": "integer",
                        },
                        "material_efficiency": {
                            "description": "Material Efficiency Level of the blueprint.",
                            "format": "int64",
                            "type": "integer",
                        },
                        "quantity": {
                            "description": "A range of numbers with a minimum of -2 and no maximum value where -1 is an original and -2 is a copy. It can be a positive integer if it is a stack of blueprint originals fresh from the market (e.g. no activities performed on them yet).",
                            "format": "int64",
                            "type": "integer",
                        },
                        "runs": {
                            "description": "Number of runs remaining if the blueprint is a copy, -1 if it is an original.",
                            "format": "int64",
                            "type": "integer",
                        },
                        "time_efficiency": {
                            "description": "Time Efficiency Level of the blueprint.",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type_id": {"format": "int64", "type": "integer"},
                    },
                    "required": [
                        "item_id",
                        "type_id",
                        "location_id",
                        "location_flag",
                        "quantity",
                        "time_efficiency",
                        "material_efficiency",
                        "runs",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsCorporationIdBlueprintsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_containers_logs(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_corporation.GetCorporationsCorporationIdContainersLogsResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdContainersLogs.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_corporation.GetCorporationsCorporationIdContainersLogsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdContainersLogs",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "action": {
                            "enum": [
                                "add",
                                "assemble",
                                "configure",
                                "enter_password",
                                "lock",
                                "move",
                                "repackage",
                                "set_name",
                                "set_password",
                                "unlock",
                            ],
                            "type": "string",
                        },
                        "character_id": {
                            "description": "ID of the character who performed the action.",
                            "format": "int64",
                            "type": "integer",
                        },
                        "container_id": {
                            "description": "ID of the container",
                            "format": "int64",
                            "type": "integer",
                        },
                        "container_type_id": {
                            "description": "Type ID of the container",
                            "format": "int64",
                            "type": "integer",
                        },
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
                        "logged_at": {
                            "description": "Timestamp when this log was created",
                            "format": "date-time",
                            "type": "string",
                        },
                        "new_config_bitmask": {"format": "int64", "type": "integer"},
                        "old_config_bitmask": {"format": "int64", "type": "integer"},
                        "password_type": {
                            "description": "Type of password set if action is of type SetPassword or EnterPassword",
                            "enum": ["config", "general"],
                            "type": "string",
                        },
                        "quantity": {
                            "description": "Quantity of the item being acted upon",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type_id": {
                            "description": "Type ID of the item being acted upon",
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": [
                        "logged_at",
                        "container_id",
                        "container_type_id",
                        "character_id",
                        "location_id",
                        "action",
                        "location_flag",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsCorporationIdContainersLogsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_divisions(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_corporation.GetCorporationsCorporationIdDivisionsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdDivisions.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_corporation.GetCorporationsCorporationIdDivisionsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdDivisions",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "hangar": {
                        "items": {
                            "description": "hangar object",
                            "properties": {
                                "division": {"format": "int64", "type": "integer"},
                                "name": {"type": "string"},
                            },
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "wallet": {
                        "items": {
                            "description": "wallet object",
                            "properties": {
                                "division": {"format": "int64", "type": "integer"},
                                "name": {"type": "string"},
                            },
                            "type": "object",
                        },
                        "type": "array",
                    },
                },
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsCorporationIdDivisionsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_facilities(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_corporation.GetCorporationsCorporationIdFacilitiesResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdFacilities.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_corporation.GetCorporationsCorporationIdFacilitiesResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdFacilities",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "facility_id": {"format": "int64", "type": "integer"},
                        "system_id": {"format": "int64", "type": "integer"},
                        "type_id": {"format": "int64", "type": "integer"},
                    },
                    "required": ["facility_id", "type_id", "system_id"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsCorporationIdFacilitiesResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_icons(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_corporation.GetCorporationsCorporationIdIconsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdIcons.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_corporation.GetCorporationsCorporationIdIconsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdIcons",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "px128x128": {"type": "string"},
                    "px256x256": {"type": "string"},
                    "px64x64": {"type": "string"},
                },
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsCorporationIdIconsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_medals_issued(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_corporation.GetCorporationsCorporationIdMedalsIssuedResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdMedalsIssued.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_corporation.GetCorporationsCorporationIdMedalsIssuedResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdMedalsIssued",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "character_id": {
                            "description": "ID of the character who was rewarded this medal",
                            "format": "int64",
                            "type": "integer",
                        },
                        "issued_at": {"format": "date-time", "type": "string"},
                        "issuer_id": {
                            "description": "ID of the character who issued the medal",
                            "format": "int64",
                            "type": "integer",
                        },
                        "medal_id": {"format": "int64", "type": "integer"},
                        "reason": {"type": "string"},
                        "status": {"enum": ["private", "public"], "type": "string"},
                    },
                    "required": [
                        "medal_id",
                        "character_id",
                        "reason",
                        "status",
                        "issuer_id",
                        "issued_at",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsCorporationIdMedalsIssuedResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_medals(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_corporation.GetCorporationsCorporationIdMedalsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdMedals.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_corporation.GetCorporationsCorporationIdMedalsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdMedals",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "created_at": {"format": "date-time", "type": "string"},
                        "creator_id": {
                            "description": "ID of the character who created this medal",
                            "format": "int64",
                            "type": "integer",
                        },
                        "description": {"type": "string"},
                        "medal_id": {"format": "int64", "type": "integer"},
                        "title": {"type": "string"},
                    },
                    "required": [
                        "medal_id",
                        "title",
                        "description",
                        "creator_id",
                        "created_at",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsCorporationIdMedalsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_members_limit(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_corporation.GetCorporationsCorporationIdMembersLimitResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdMembersLimit.

    Success response shapes:
    - 200: JSON integer - OK
    """
    result: (
        ValidatedSuccess[
            _models_corporation.GetCorporationsCorporationIdMembersLimitResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdMembersLimit",
        compatibility_date="2026-11-19",
        response_schemas={200: {"format": "int64", "type": "integer"}},
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsCorporationIdMembersLimitResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_members(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_corporation.GetCorporationsCorporationIdMembersResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdMembers.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_corporation.GetCorporationsCorporationIdMembersResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdMembers",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "description": "A list of character IDs",
                "items": {"format": "int64", "type": "integer"},
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsCorporationIdMembersResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_members_titles(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_corporation.GetCorporationsCorporationIdMembersTitlesResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdMembersTitles.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_corporation.GetCorporationsCorporationIdMembersTitlesResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdMembersTitles",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "character_id": {"format": "int64", "type": "integer"},
                        "titles": {
                            "description": "A list of title_id",
                            "items": {
                                "description": "title integer",
                                "format": "int64",
                                "type": "integer",
                            },
                            "type": "array",
                        },
                    },
                    "required": ["character_id", "titles"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsCorporationIdMembersTitlesResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_membertracking(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_corporation.GetCorporationsCorporationIdMembertrackingResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdMembertracking.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_corporation.GetCorporationsCorporationIdMembertrackingResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdMembertracking",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "base_id": {"format": "int64", "type": "integer"},
                        "character_id": {"format": "int64", "type": "integer"},
                        "location_id": {"format": "int64", "type": "integer"},
                        "logoff_date": {"format": "date-time", "type": "string"},
                        "logon_date": {"format": "date-time", "type": "string"},
                        "ship_type_id": {"format": "int64", "type": "integer"},
                        "start_date": {"format": "date-time", "type": "string"},
                    },
                    "required": ["character_id"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsCorporationIdMembertrackingResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_corporation.GetCorporationsCorporationIdResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationId.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_corporation.GetCorporationsCorporationIdResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationId",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "alliance_id": {
                        "examples": [99000001],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "ceo_id": {
                        "examples": [90000001],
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
                        "description": "Corporation's founding date",
                        "format": "date-time",
                        "type": "string",
                    },
                    "description": {
                        "description": "Corporation's description",
                        "type": "string",
                    },
                    "enlisted_faction_id": {
                        "examples": [500002],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "friendly_fire": {
                        "description": "Corporation's friendly fire status",
                        "enum": ["legal", "illegal"],
                        "type": "string",
                        "x-enum-descriptions": [
                            "Friendly fire is legal",
                            "Friendly fire is illegal",
                        ],
                    },
                    "home_station_id": {
                        "examples": [60000001],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "member_count": {
                        "description": "Corporation's member count",
                        "examples": [100],
                        "format": "int64",
                        "type": "integer",
                    },
                    "name": {"description": "Corporation's name", "type": "string"},
                    "palette": {
                        "properties": {
                            "main_color": {
                                "description": "Main palette color (#rrggbb)",
                                "type": "string",
                            },
                            "secondary_color": {
                                "description": "Secondary palette color (#rrggbb)",
                                "type": "string",
                            },
                            "tertiary_color": {
                                "description": "Tertiary palette color (#rrggbb)",
                                "type": "string",
                            },
                        },
                        "required": ["main_color"],
                        "type": "object",
                    },
                    "shares": {
                        "description": "Corporation's shares",
                        "examples": [1000],
                        "format": "int64",
                        "type": "integer",
                    },
                    "state": {
                        "description": "Corporation's state",
                        "enum": ["active", "closed"],
                        "type": "string",
                        "x-enum-descriptions": [
                            "Corporation is active",
                            "Corporation is closed",
                        ],
                    },
                    "tax_rates": {
                        "properties": {
                            "isk": {
                                "description": "ISK tax rate (0.0% - 100.0%)",
                                "examples": [10],
                                "format": "double",
                                "type": "number",
                            },
                            "loyalty_point": {
                                "description": "Loyalty point tax rate (0.0% - 100.0%)",
                                "examples": [5.6],
                                "format": "double",
                                "type": "number",
                            },
                        },
                        "required": ["isk", "loyalty_point"],
                        "type": "object",
                    },
                    "ticker": {
                        "description": "Corporation's short name",
                        "type": "string",
                    },
                    "type": {
                        "description": "Corporation's type",
                        "enum": ["player_owned", "npc_owned"],
                        "type": "string",
                        "x-enum-descriptions": [
                            "Corporation is owned by players",
                            "Corporation is owned by NPCs",
                        ],
                    },
                    "url": {"description": "Corporation's URL", "type": "string"},
                    "war_eligible": {
                        "description": "Corporation's war eligible",
                        "type": "boolean",
                    },
                },
                "required": [
                    "state",
                    "type",
                    "name",
                    "ticker",
                    "description",
                    "home_station_id",
                    "member_count",
                    "tax_rates",
                    "shares",
                    "war_eligible",
                    "friendly_fire",
                ],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsCorporationIdResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_roles_history(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_corporation.GetCorporationsCorporationIdRolesHistoryResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdRolesHistory.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_corporation.GetCorporationsCorporationIdRolesHistoryResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdRolesHistory",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "changed_at": {"format": "date-time", "type": "string"},
                        "character_id": {
                            "description": "The character whose roles are changed",
                            "format": "int64",
                            "type": "integer",
                        },
                        "issuer_id": {
                            "description": "ID of the character who issued this change",
                            "format": "int64",
                            "type": "integer",
                        },
                        "new_roles": {
                            "items": {
                                "description": "new_role string",
                                "enum": [
                                    "Account_Take_1",
                                    "Account_Take_2",
                                    "Account_Take_3",
                                    "Account_Take_4",
                                    "Account_Take_5",
                                    "Account_Take_6",
                                    "Account_Take_7",
                                    "Accountant",
                                    "Auditor",
                                    "Brand_Manager",
                                    "Communications_Officer",
                                    "Config_Equipment",
                                    "Config_Starbase_Equipment",
                                    "Container_Take_1",
                                    "Container_Take_2",
                                    "Container_Take_3",
                                    "Container_Take_4",
                                    "Container_Take_5",
                                    "Container_Take_6",
                                    "Container_Take_7",
                                    "Contract_Manager",
                                    "Deliveries_Container_Take",
                                    "Deliveries_Query",
                                    "Deliveries_Take",
                                    "Diplomat",
                                    "Director",
                                    "Factory_Manager",
                                    "Fitting_Manager",
                                    "Hangar_Query_1",
                                    "Hangar_Query_2",
                                    "Hangar_Query_3",
                                    "Hangar_Query_4",
                                    "Hangar_Query_5",
                                    "Hangar_Query_6",
                                    "Hangar_Query_7",
                                    "Hangar_Take_1",
                                    "Hangar_Take_2",
                                    "Hangar_Take_3",
                                    "Hangar_Take_4",
                                    "Hangar_Take_5",
                                    "Hangar_Take_6",
                                    "Hangar_Take_7",
                                    "Junior_Accountant",
                                    "Personnel_Manager",
                                    "Project_Manager",
                                    "Rent_Factory_Facility",
                                    "Rent_Office",
                                    "Rent_Research_Facility",
                                    "Security_Officer",
                                    "Skill_Plan_Manager",
                                    "Starbase_Defense_Operator",
                                    "Starbase_Fuel_Technician",
                                    "Station_Manager",
                                    "Trader",
                                ],
                                "type": "string",
                            },
                            "type": "array",
                            "uniqueItems": True,
                        },
                        "old_roles": {
                            "items": {
                                "description": "old_role string",
                                "enum": [
                                    "Account_Take_1",
                                    "Account_Take_2",
                                    "Account_Take_3",
                                    "Account_Take_4",
                                    "Account_Take_5",
                                    "Account_Take_6",
                                    "Account_Take_7",
                                    "Accountant",
                                    "Auditor",
                                    "Brand_Manager",
                                    "Communications_Officer",
                                    "Config_Equipment",
                                    "Config_Starbase_Equipment",
                                    "Container_Take_1",
                                    "Container_Take_2",
                                    "Container_Take_3",
                                    "Container_Take_4",
                                    "Container_Take_5",
                                    "Container_Take_6",
                                    "Container_Take_7",
                                    "Contract_Manager",
                                    "Deliveries_Container_Take",
                                    "Deliveries_Query",
                                    "Deliveries_Take",
                                    "Diplomat",
                                    "Director",
                                    "Factory_Manager",
                                    "Fitting_Manager",
                                    "Hangar_Query_1",
                                    "Hangar_Query_2",
                                    "Hangar_Query_3",
                                    "Hangar_Query_4",
                                    "Hangar_Query_5",
                                    "Hangar_Query_6",
                                    "Hangar_Query_7",
                                    "Hangar_Take_1",
                                    "Hangar_Take_2",
                                    "Hangar_Take_3",
                                    "Hangar_Take_4",
                                    "Hangar_Take_5",
                                    "Hangar_Take_6",
                                    "Hangar_Take_7",
                                    "Junior_Accountant",
                                    "Personnel_Manager",
                                    "Project_Manager",
                                    "Rent_Factory_Facility",
                                    "Rent_Office",
                                    "Rent_Research_Facility",
                                    "Security_Officer",
                                    "Skill_Plan_Manager",
                                    "Starbase_Defense_Operator",
                                    "Starbase_Fuel_Technician",
                                    "Station_Manager",
                                    "Trader",
                                ],
                                "type": "string",
                            },
                            "type": "array",
                            "uniqueItems": True,
                        },
                        "role_type": {
                            "enum": [
                                "grantable_roles",
                                "grantable_roles_at_base",
                                "grantable_roles_at_hq",
                                "grantable_roles_at_other",
                                "roles",
                                "roles_at_base",
                                "roles_at_hq",
                                "roles_at_other",
                            ],
                            "type": "string",
                        },
                    },
                    "required": [
                        "character_id",
                        "changed_at",
                        "issuer_id",
                        "role_type",
                        "old_roles",
                        "new_roles",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsCorporationIdRolesHistoryResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_roles(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_corporation.GetCorporationsCorporationIdRolesResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdRoles.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_corporation.GetCorporationsCorporationIdRolesResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdRoles",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "character_id": {"format": "int64", "type": "integer"},
                        "grantable_roles": {
                            "items": {
                                "description": "grantable_role string",
                                "enum": [
                                    "Account_Take_1",
                                    "Account_Take_2",
                                    "Account_Take_3",
                                    "Account_Take_4",
                                    "Account_Take_5",
                                    "Account_Take_6",
                                    "Account_Take_7",
                                    "Accountant",
                                    "Auditor",
                                    "Brand_Manager",
                                    "Communications_Officer",
                                    "Config_Equipment",
                                    "Config_Starbase_Equipment",
                                    "Container_Take_1",
                                    "Container_Take_2",
                                    "Container_Take_3",
                                    "Container_Take_4",
                                    "Container_Take_5",
                                    "Container_Take_6",
                                    "Container_Take_7",
                                    "Contract_Manager",
                                    "Deliveries_Container_Take",
                                    "Deliveries_Query",
                                    "Deliveries_Take",
                                    "Diplomat",
                                    "Director",
                                    "Factory_Manager",
                                    "Fitting_Manager",
                                    "Hangar_Query_1",
                                    "Hangar_Query_2",
                                    "Hangar_Query_3",
                                    "Hangar_Query_4",
                                    "Hangar_Query_5",
                                    "Hangar_Query_6",
                                    "Hangar_Query_7",
                                    "Hangar_Take_1",
                                    "Hangar_Take_2",
                                    "Hangar_Take_3",
                                    "Hangar_Take_4",
                                    "Hangar_Take_5",
                                    "Hangar_Take_6",
                                    "Hangar_Take_7",
                                    "Junior_Accountant",
                                    "Personnel_Manager",
                                    "Project_Manager",
                                    "Rent_Factory_Facility",
                                    "Rent_Office",
                                    "Rent_Research_Facility",
                                    "Security_Officer",
                                    "Skill_Plan_Manager",
                                    "Starbase_Defense_Operator",
                                    "Starbase_Fuel_Technician",
                                    "Station_Manager",
                                    "Trader",
                                ],
                                "type": "string",
                            },
                            "type": "array",
                            "uniqueItems": True,
                        },
                        "grantable_roles_at_base": {
                            "items": {
                                "description": "grantable_roles_at_base string",
                                "enum": [
                                    "Account_Take_1",
                                    "Account_Take_2",
                                    "Account_Take_3",
                                    "Account_Take_4",
                                    "Account_Take_5",
                                    "Account_Take_6",
                                    "Account_Take_7",
                                    "Accountant",
                                    "Auditor",
                                    "Brand_Manager",
                                    "Communications_Officer",
                                    "Config_Equipment",
                                    "Config_Starbase_Equipment",
                                    "Container_Take_1",
                                    "Container_Take_2",
                                    "Container_Take_3",
                                    "Container_Take_4",
                                    "Container_Take_5",
                                    "Container_Take_6",
                                    "Container_Take_7",
                                    "Contract_Manager",
                                    "Deliveries_Container_Take",
                                    "Deliveries_Query",
                                    "Deliveries_Take",
                                    "Diplomat",
                                    "Director",
                                    "Factory_Manager",
                                    "Fitting_Manager",
                                    "Hangar_Query_1",
                                    "Hangar_Query_2",
                                    "Hangar_Query_3",
                                    "Hangar_Query_4",
                                    "Hangar_Query_5",
                                    "Hangar_Query_6",
                                    "Hangar_Query_7",
                                    "Hangar_Take_1",
                                    "Hangar_Take_2",
                                    "Hangar_Take_3",
                                    "Hangar_Take_4",
                                    "Hangar_Take_5",
                                    "Hangar_Take_6",
                                    "Hangar_Take_7",
                                    "Junior_Accountant",
                                    "Personnel_Manager",
                                    "Project_Manager",
                                    "Rent_Factory_Facility",
                                    "Rent_Office",
                                    "Rent_Research_Facility",
                                    "Security_Officer",
                                    "Skill_Plan_Manager",
                                    "Starbase_Defense_Operator",
                                    "Starbase_Fuel_Technician",
                                    "Station_Manager",
                                    "Trader",
                                ],
                                "type": "string",
                            },
                            "type": "array",
                            "uniqueItems": True,
                        },
                        "grantable_roles_at_hq": {
                            "items": {
                                "description": "grantable_roles_at_hq string",
                                "enum": [
                                    "Account_Take_1",
                                    "Account_Take_2",
                                    "Account_Take_3",
                                    "Account_Take_4",
                                    "Account_Take_5",
                                    "Account_Take_6",
                                    "Account_Take_7",
                                    "Accountant",
                                    "Auditor",
                                    "Brand_Manager",
                                    "Communications_Officer",
                                    "Config_Equipment",
                                    "Config_Starbase_Equipment",
                                    "Container_Take_1",
                                    "Container_Take_2",
                                    "Container_Take_3",
                                    "Container_Take_4",
                                    "Container_Take_5",
                                    "Container_Take_6",
                                    "Container_Take_7",
                                    "Contract_Manager",
                                    "Deliveries_Container_Take",
                                    "Deliveries_Query",
                                    "Deliveries_Take",
                                    "Diplomat",
                                    "Director",
                                    "Factory_Manager",
                                    "Fitting_Manager",
                                    "Hangar_Query_1",
                                    "Hangar_Query_2",
                                    "Hangar_Query_3",
                                    "Hangar_Query_4",
                                    "Hangar_Query_5",
                                    "Hangar_Query_6",
                                    "Hangar_Query_7",
                                    "Hangar_Take_1",
                                    "Hangar_Take_2",
                                    "Hangar_Take_3",
                                    "Hangar_Take_4",
                                    "Hangar_Take_5",
                                    "Hangar_Take_6",
                                    "Hangar_Take_7",
                                    "Junior_Accountant",
                                    "Personnel_Manager",
                                    "Project_Manager",
                                    "Rent_Factory_Facility",
                                    "Rent_Office",
                                    "Rent_Research_Facility",
                                    "Security_Officer",
                                    "Skill_Plan_Manager",
                                    "Starbase_Defense_Operator",
                                    "Starbase_Fuel_Technician",
                                    "Station_Manager",
                                    "Trader",
                                ],
                                "type": "string",
                            },
                            "type": "array",
                            "uniqueItems": True,
                        },
                        "grantable_roles_at_other": {
                            "items": {
                                "description": "grantable_roles_at_other string",
                                "enum": [
                                    "Account_Take_1",
                                    "Account_Take_2",
                                    "Account_Take_3",
                                    "Account_Take_4",
                                    "Account_Take_5",
                                    "Account_Take_6",
                                    "Account_Take_7",
                                    "Accountant",
                                    "Auditor",
                                    "Brand_Manager",
                                    "Communications_Officer",
                                    "Config_Equipment",
                                    "Config_Starbase_Equipment",
                                    "Container_Take_1",
                                    "Container_Take_2",
                                    "Container_Take_3",
                                    "Container_Take_4",
                                    "Container_Take_5",
                                    "Container_Take_6",
                                    "Container_Take_7",
                                    "Contract_Manager",
                                    "Deliveries_Container_Take",
                                    "Deliveries_Query",
                                    "Deliveries_Take",
                                    "Diplomat",
                                    "Director",
                                    "Factory_Manager",
                                    "Fitting_Manager",
                                    "Hangar_Query_1",
                                    "Hangar_Query_2",
                                    "Hangar_Query_3",
                                    "Hangar_Query_4",
                                    "Hangar_Query_5",
                                    "Hangar_Query_6",
                                    "Hangar_Query_7",
                                    "Hangar_Take_1",
                                    "Hangar_Take_2",
                                    "Hangar_Take_3",
                                    "Hangar_Take_4",
                                    "Hangar_Take_5",
                                    "Hangar_Take_6",
                                    "Hangar_Take_7",
                                    "Junior_Accountant",
                                    "Personnel_Manager",
                                    "Project_Manager",
                                    "Rent_Factory_Facility",
                                    "Rent_Office",
                                    "Rent_Research_Facility",
                                    "Security_Officer",
                                    "Skill_Plan_Manager",
                                    "Starbase_Defense_Operator",
                                    "Starbase_Fuel_Technician",
                                    "Station_Manager",
                                    "Trader",
                                ],
                                "type": "string",
                            },
                            "type": "array",
                            "uniqueItems": True,
                        },
                        "roles": {
                            "items": {
                                "description": "role string",
                                "enum": [
                                    "Account_Take_1",
                                    "Account_Take_2",
                                    "Account_Take_3",
                                    "Account_Take_4",
                                    "Account_Take_5",
                                    "Account_Take_6",
                                    "Account_Take_7",
                                    "Accountant",
                                    "Auditor",
                                    "Brand_Manager",
                                    "Communications_Officer",
                                    "Config_Equipment",
                                    "Config_Starbase_Equipment",
                                    "Container_Take_1",
                                    "Container_Take_2",
                                    "Container_Take_3",
                                    "Container_Take_4",
                                    "Container_Take_5",
                                    "Container_Take_6",
                                    "Container_Take_7",
                                    "Contract_Manager",
                                    "Deliveries_Container_Take",
                                    "Deliveries_Query",
                                    "Deliveries_Take",
                                    "Diplomat",
                                    "Director",
                                    "Factory_Manager",
                                    "Fitting_Manager",
                                    "Hangar_Query_1",
                                    "Hangar_Query_2",
                                    "Hangar_Query_3",
                                    "Hangar_Query_4",
                                    "Hangar_Query_5",
                                    "Hangar_Query_6",
                                    "Hangar_Query_7",
                                    "Hangar_Take_1",
                                    "Hangar_Take_2",
                                    "Hangar_Take_3",
                                    "Hangar_Take_4",
                                    "Hangar_Take_5",
                                    "Hangar_Take_6",
                                    "Hangar_Take_7",
                                    "Junior_Accountant",
                                    "Personnel_Manager",
                                    "Project_Manager",
                                    "Rent_Factory_Facility",
                                    "Rent_Office",
                                    "Rent_Research_Facility",
                                    "Security_Officer",
                                    "Skill_Plan_Manager",
                                    "Starbase_Defense_Operator",
                                    "Starbase_Fuel_Technician",
                                    "Station_Manager",
                                    "Trader",
                                ],
                                "type": "string",
                            },
                            "type": "array",
                            "uniqueItems": True,
                        },
                        "roles_at_base": {
                            "items": {
                                "description": "roles_at_base string",
                                "enum": [
                                    "Account_Take_1",
                                    "Account_Take_2",
                                    "Account_Take_3",
                                    "Account_Take_4",
                                    "Account_Take_5",
                                    "Account_Take_6",
                                    "Account_Take_7",
                                    "Accountant",
                                    "Auditor",
                                    "Brand_Manager",
                                    "Communications_Officer",
                                    "Config_Equipment",
                                    "Config_Starbase_Equipment",
                                    "Container_Take_1",
                                    "Container_Take_2",
                                    "Container_Take_3",
                                    "Container_Take_4",
                                    "Container_Take_5",
                                    "Container_Take_6",
                                    "Container_Take_7",
                                    "Contract_Manager",
                                    "Deliveries_Container_Take",
                                    "Deliveries_Query",
                                    "Deliveries_Take",
                                    "Diplomat",
                                    "Director",
                                    "Factory_Manager",
                                    "Fitting_Manager",
                                    "Hangar_Query_1",
                                    "Hangar_Query_2",
                                    "Hangar_Query_3",
                                    "Hangar_Query_4",
                                    "Hangar_Query_5",
                                    "Hangar_Query_6",
                                    "Hangar_Query_7",
                                    "Hangar_Take_1",
                                    "Hangar_Take_2",
                                    "Hangar_Take_3",
                                    "Hangar_Take_4",
                                    "Hangar_Take_5",
                                    "Hangar_Take_6",
                                    "Hangar_Take_7",
                                    "Junior_Accountant",
                                    "Personnel_Manager",
                                    "Project_Manager",
                                    "Rent_Factory_Facility",
                                    "Rent_Office",
                                    "Rent_Research_Facility",
                                    "Security_Officer",
                                    "Skill_Plan_Manager",
                                    "Starbase_Defense_Operator",
                                    "Starbase_Fuel_Technician",
                                    "Station_Manager",
                                    "Trader",
                                ],
                                "type": "string",
                            },
                            "type": "array",
                            "uniqueItems": True,
                        },
                        "roles_at_hq": {
                            "items": {
                                "description": "roles_at_hq string",
                                "enum": [
                                    "Account_Take_1",
                                    "Account_Take_2",
                                    "Account_Take_3",
                                    "Account_Take_4",
                                    "Account_Take_5",
                                    "Account_Take_6",
                                    "Account_Take_7",
                                    "Accountant",
                                    "Auditor",
                                    "Brand_Manager",
                                    "Communications_Officer",
                                    "Config_Equipment",
                                    "Config_Starbase_Equipment",
                                    "Container_Take_1",
                                    "Container_Take_2",
                                    "Container_Take_3",
                                    "Container_Take_4",
                                    "Container_Take_5",
                                    "Container_Take_6",
                                    "Container_Take_7",
                                    "Contract_Manager",
                                    "Deliveries_Container_Take",
                                    "Deliveries_Query",
                                    "Deliveries_Take",
                                    "Diplomat",
                                    "Director",
                                    "Factory_Manager",
                                    "Fitting_Manager",
                                    "Hangar_Query_1",
                                    "Hangar_Query_2",
                                    "Hangar_Query_3",
                                    "Hangar_Query_4",
                                    "Hangar_Query_5",
                                    "Hangar_Query_6",
                                    "Hangar_Query_7",
                                    "Hangar_Take_1",
                                    "Hangar_Take_2",
                                    "Hangar_Take_3",
                                    "Hangar_Take_4",
                                    "Hangar_Take_5",
                                    "Hangar_Take_6",
                                    "Hangar_Take_7",
                                    "Junior_Accountant",
                                    "Personnel_Manager",
                                    "Project_Manager",
                                    "Rent_Factory_Facility",
                                    "Rent_Office",
                                    "Rent_Research_Facility",
                                    "Security_Officer",
                                    "Skill_Plan_Manager",
                                    "Starbase_Defense_Operator",
                                    "Starbase_Fuel_Technician",
                                    "Station_Manager",
                                    "Trader",
                                ],
                                "type": "string",
                            },
                            "type": "array",
                            "uniqueItems": True,
                        },
                        "roles_at_other": {
                            "items": {
                                "description": "roles_at_other string",
                                "enum": [
                                    "Account_Take_1",
                                    "Account_Take_2",
                                    "Account_Take_3",
                                    "Account_Take_4",
                                    "Account_Take_5",
                                    "Account_Take_6",
                                    "Account_Take_7",
                                    "Accountant",
                                    "Auditor",
                                    "Brand_Manager",
                                    "Communications_Officer",
                                    "Config_Equipment",
                                    "Config_Starbase_Equipment",
                                    "Container_Take_1",
                                    "Container_Take_2",
                                    "Container_Take_3",
                                    "Container_Take_4",
                                    "Container_Take_5",
                                    "Container_Take_6",
                                    "Container_Take_7",
                                    "Contract_Manager",
                                    "Deliveries_Container_Take",
                                    "Deliveries_Query",
                                    "Deliveries_Take",
                                    "Diplomat",
                                    "Director",
                                    "Factory_Manager",
                                    "Fitting_Manager",
                                    "Hangar_Query_1",
                                    "Hangar_Query_2",
                                    "Hangar_Query_3",
                                    "Hangar_Query_4",
                                    "Hangar_Query_5",
                                    "Hangar_Query_6",
                                    "Hangar_Query_7",
                                    "Hangar_Take_1",
                                    "Hangar_Take_2",
                                    "Hangar_Take_3",
                                    "Hangar_Take_4",
                                    "Hangar_Take_5",
                                    "Hangar_Take_6",
                                    "Hangar_Take_7",
                                    "Junior_Accountant",
                                    "Personnel_Manager",
                                    "Project_Manager",
                                    "Rent_Factory_Facility",
                                    "Rent_Office",
                                    "Rent_Research_Facility",
                                    "Security_Officer",
                                    "Skill_Plan_Manager",
                                    "Starbase_Defense_Operator",
                                    "Starbase_Fuel_Technician",
                                    "Station_Manager",
                                    "Trader",
                                ],
                                "type": "string",
                            },
                            "type": "array",
                            "uniqueItems": True,
                        },
                    },
                    "required": ["character_id"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsCorporationIdRolesResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_shareholders(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_corporation.GetCorporationsCorporationIdShareholdersResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdShareholders.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_corporation.GetCorporationsCorporationIdShareholdersResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdShareholders",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "description": "List of shareholders",
                "items": {
                    "properties": {
                        "share_count": {"format": "int64", "type": "integer"},
                        "shareholder_id": {"format": "int64", "type": "integer"},
                        "shareholder_type": {
                            "enum": ["character", "corporation"],
                            "type": "string",
                        },
                    },
                    "required": ["shareholder_id", "shareholder_type", "share_count"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsCorporationIdShareholdersResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_standings(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_corporation.GetCorporationsCorporationIdStandingsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdStandings.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_corporation.GetCorporationsCorporationIdStandingsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdStandings",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "from_id": {"format": "int64", "type": "integer"},
                        "from_type": {
                            "enum": ["agent", "npc_corp", "faction"],
                            "type": "string",
                        },
                        "standing": {"format": "double", "type": "number"},
                    },
                    "required": ["from_id", "from_type", "standing"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsCorporationIdStandingsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_starbases(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_corporation.GetCorporationsCorporationIdStarbasesResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdStarbases.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_corporation.GetCorporationsCorporationIdStarbasesResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdStarbases",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "moon_id": {
                            "description": "The moon this starbase (POS) is anchored on, unanchored POSes do not have this information",
                            "format": "int64",
                            "type": "integer",
                        },
                        "onlined_since": {
                            "description": "When the POS onlined, for starbases (POSes) in online state",
                            "format": "date-time",
                            "type": "string",
                        },
                        "reinforced_until": {
                            "description": "When the POS will be out of reinforcement, for starbases (POSes) in reinforced state",
                            "format": "date-time",
                            "type": "string",
                        },
                        "starbase_id": {
                            "description": "Unique ID for this starbase (POS)",
                            "format": "int64",
                            "type": "integer",
                        },
                        "state": {
                            "enum": [
                                "offline",
                                "online",
                                "onlining",
                                "reinforced",
                                "unanchoring",
                            ],
                            "type": "string",
                        },
                        "system_id": {
                            "description": "The solar system this starbase (POS) is in, unanchored POSes have this information",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type_id": {
                            "description": "Starbase (POS) type",
                            "format": "int64",
                            "type": "integer",
                        },
                        "unanchor_at": {
                            "description": "When the POS started unanchoring, for starbases (POSes) in unanchoring state",
                            "format": "date-time",
                            "type": "string",
                        },
                    },
                    "required": ["starbase_id", "type_id", "system_id"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsCorporationIdStarbasesResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_starbases_starbase_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_corporation.GetCorporationsCorporationIdStarbasesStarbaseIdResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdStarbasesStarbaseId.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_corporation.GetCorporationsCorporationIdStarbasesStarbaseIdResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdStarbasesStarbaseId",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "allow_alliance_members": {"type": "boolean"},
                    "allow_corporation_members": {"type": "boolean"},
                    "anchor": {
                        "description": "Who can anchor starbase (POS) and its structures",
                        "enum": [
                            "alliance_member",
                            "config_starbase_equipment_role",
                            "corporation_member",
                            "starbase_fuel_technician_role",
                        ],
                        "type": "string",
                    },
                    "attack_if_at_war": {"type": "boolean"},
                    "attack_if_other_security_status_dropping": {"type": "boolean"},
                    "attack_security_status_threshold": {
                        "description": "Starbase (POS) will attack if target's security standing is lower than this value",
                        "format": "double",
                        "type": "number",
                    },
                    "attack_standing_threshold": {
                        "description": "Starbase (POS) will attack if target's standing is lower than this value",
                        "format": "double",
                        "type": "number",
                    },
                    "fuel_bay_take": {
                        "description": "Who can take fuel blocks out of the starbase (POS)'s fuel bay",
                        "enum": [
                            "alliance_member",
                            "config_starbase_equipment_role",
                            "corporation_member",
                            "starbase_fuel_technician_role",
                        ],
                        "type": "string",
                    },
                    "fuel_bay_view": {
                        "description": "Who can view the starbase (POS)'s fule bay. Characters either need to have required role or belong to the starbase (POS) owner's corporation or alliance, as described by the enum, all other access settings follows the same scheme",
                        "enum": [
                            "alliance_member",
                            "config_starbase_equipment_role",
                            "corporation_member",
                            "starbase_fuel_technician_role",
                        ],
                        "type": "string",
                    },
                    "fuels": {
                        "description": "Fuel blocks and other things that will be consumed when operating a starbase (POS)",
                        "items": {
                            "description": "fuel object",
                            "properties": {
                                "quantity": {"format": "int64", "type": "integer"},
                                "type_id": {"format": "int64", "type": "integer"},
                            },
                            "required": ["type_id", "quantity"],
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "offline": {
                        "description": "Who can offline starbase (POS) and its structures",
                        "enum": [
                            "alliance_member",
                            "config_starbase_equipment_role",
                            "corporation_member",
                            "starbase_fuel_technician_role",
                        ],
                        "type": "string",
                    },
                    "online": {
                        "description": "Who can online starbase (POS) and its structures",
                        "enum": [
                            "alliance_member",
                            "config_starbase_equipment_role",
                            "corporation_member",
                            "starbase_fuel_technician_role",
                        ],
                        "type": "string",
                    },
                    "unanchor": {
                        "description": "Who can unanchor starbase (POS) and its structures",
                        "enum": [
                            "alliance_member",
                            "config_starbase_equipment_role",
                            "corporation_member",
                            "starbase_fuel_technician_role",
                        ],
                        "type": "string",
                    },
                    "use_alliance_standings": {
                        "description": "True if the starbase (POS) is using alliance standings, otherwise using corporation's",
                        "type": "boolean",
                    },
                },
                "required": [
                    "fuel_bay_view",
                    "fuel_bay_take",
                    "anchor",
                    "unanchor",
                    "online",
                    "offline",
                    "allow_corporation_members",
                    "allow_alliance_members",
                    "use_alliance_standings",
                    "attack_if_other_security_status_dropping",
                    "attack_if_at_war",
                ],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsCorporationIdStarbasesStarbaseIdResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_structures(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_corporation.GetCorporationsCorporationIdStructuresResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdStructures.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_corporation.GetCorporationsCorporationIdStructuresResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdStructures",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "corporation_id": {
                            "description": "ID of the corporation that owns the structure",
                            "format": "int64",
                            "type": "integer",
                        },
                        "fuel_expires": {
                            "description": "Date on which the structure will run out of fuel",
                            "format": "date-time",
                            "type": "string",
                        },
                        "name": {"description": "The structure name", "type": "string"},
                        "next_reinforce_apply": {
                            "description": "The date and time when the structure's newly requested reinforcement times (e.g. next_reinforce_hour and next_reinforce_day) will take effect",
                            "format": "date-time",
                            "type": "string",
                        },
                        "next_reinforce_hour": {
                            "description": "The requested change to reinforce_hour that will take effect at the time shown by next_reinforce_apply",
                            "format": "int64",
                            "type": "integer",
                        },
                        "profile_id": {
                            "description": "The id of the ACL profile for this citadel",
                            "format": "int64",
                            "type": "integer",
                        },
                        "reinforce_hour": {
                            "description": "The hour of day that determines the four hour window when the structure will randomly exit its reinforcement periods and become vulnerable to attack against its armor and/or hull. The structure will become vulnerable at a random time that is +/- 2 hours centered on the value of this property",
                            "format": "int64",
                            "type": "integer",
                        },
                        "services": {
                            "description": "Contains a list of service upgrades, and their state",
                            "items": {
                                "description": "service object",
                                "properties": {
                                    "name": {"type": "string"},
                                    "state": {
                                        "enum": ["online", "offline", "cleanup"],
                                        "type": "string",
                                    },
                                },
                                "required": ["name", "state"],
                                "type": "object",
                            },
                            "type": "array",
                        },
                        "state": {
                            "enum": [
                                "anchor_vulnerable",
                                "anchoring",
                                "armor_reinforce",
                                "armor_vulnerable",
                                "deploy_vulnerable",
                                "fitting_invulnerable",
                                "hull_reinforce",
                                "hull_vulnerable",
                                "online_deprecated",
                                "onlining_vulnerable",
                                "shield_vulnerable",
                                "unanchored",
                                "unknown",
                            ],
                            "type": "string",
                        },
                        "state_timer_end": {
                            "description": "Date at which the structure will move to it's next state",
                            "format": "date-time",
                            "type": "string",
                        },
                        "state_timer_start": {
                            "description": "Date at which the structure entered it's current state",
                            "format": "date-time",
                            "type": "string",
                        },
                        "structure_id": {
                            "description": "The Item ID of the structure",
                            "format": "int64",
                            "type": "integer",
                        },
                        "system_id": {
                            "description": "The solar system the structure is in",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type_id": {
                            "description": "The type id of the structure",
                            "format": "int64",
                            "type": "integer",
                        },
                        "unanchors_at": {
                            "description": "Date at which the structure will unanchor",
                            "format": "date-time",
                            "type": "string",
                        },
                    },
                    "required": [
                        "structure_id",
                        "type_id",
                        "corporation_id",
                        "system_id",
                        "profile_id",
                        "state",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsCorporationIdStructuresResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_titles(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_corporation.GetCorporationsCorporationIdTitlesResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdTitles.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_corporation.GetCorporationsCorporationIdTitlesResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdTitles",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "grantable_roles": {
                            "items": {
                                "description": "grantable_role string",
                                "enum": [
                                    "Account_Take_1",
                                    "Account_Take_2",
                                    "Account_Take_3",
                                    "Account_Take_4",
                                    "Account_Take_5",
                                    "Account_Take_6",
                                    "Account_Take_7",
                                    "Accountant",
                                    "Auditor",
                                    "Brand_Manager",
                                    "Communications_Officer",
                                    "Config_Equipment",
                                    "Config_Starbase_Equipment",
                                    "Container_Take_1",
                                    "Container_Take_2",
                                    "Container_Take_3",
                                    "Container_Take_4",
                                    "Container_Take_5",
                                    "Container_Take_6",
                                    "Container_Take_7",
                                    "Contract_Manager",
                                    "Deliveries_Container_Take",
                                    "Deliveries_Query",
                                    "Deliveries_Take",
                                    "Diplomat",
                                    "Director",
                                    "Factory_Manager",
                                    "Fitting_Manager",
                                    "Hangar_Query_1",
                                    "Hangar_Query_2",
                                    "Hangar_Query_3",
                                    "Hangar_Query_4",
                                    "Hangar_Query_5",
                                    "Hangar_Query_6",
                                    "Hangar_Query_7",
                                    "Hangar_Take_1",
                                    "Hangar_Take_2",
                                    "Hangar_Take_3",
                                    "Hangar_Take_4",
                                    "Hangar_Take_5",
                                    "Hangar_Take_6",
                                    "Hangar_Take_7",
                                    "Junior_Accountant",
                                    "Personnel_Manager",
                                    "Project_Manager",
                                    "Rent_Factory_Facility",
                                    "Rent_Office",
                                    "Rent_Research_Facility",
                                    "Security_Officer",
                                    "Skill_Plan_Manager",
                                    "Starbase_Defense_Operator",
                                    "Starbase_Fuel_Technician",
                                    "Station_Manager",
                                    "Trader",
                                ],
                                "type": "string",
                            },
                            "type": "array",
                            "uniqueItems": True,
                        },
                        "grantable_roles_at_base": {
                            "items": {
                                "description": "grantable_roles_at_base string",
                                "enum": [
                                    "Account_Take_1",
                                    "Account_Take_2",
                                    "Account_Take_3",
                                    "Account_Take_4",
                                    "Account_Take_5",
                                    "Account_Take_6",
                                    "Account_Take_7",
                                    "Accountant",
                                    "Auditor",
                                    "Brand_Manager",
                                    "Communications_Officer",
                                    "Config_Equipment",
                                    "Config_Starbase_Equipment",
                                    "Container_Take_1",
                                    "Container_Take_2",
                                    "Container_Take_3",
                                    "Container_Take_4",
                                    "Container_Take_5",
                                    "Container_Take_6",
                                    "Container_Take_7",
                                    "Contract_Manager",
                                    "Deliveries_Container_Take",
                                    "Deliveries_Query",
                                    "Deliveries_Take",
                                    "Diplomat",
                                    "Director",
                                    "Factory_Manager",
                                    "Fitting_Manager",
                                    "Hangar_Query_1",
                                    "Hangar_Query_2",
                                    "Hangar_Query_3",
                                    "Hangar_Query_4",
                                    "Hangar_Query_5",
                                    "Hangar_Query_6",
                                    "Hangar_Query_7",
                                    "Hangar_Take_1",
                                    "Hangar_Take_2",
                                    "Hangar_Take_3",
                                    "Hangar_Take_4",
                                    "Hangar_Take_5",
                                    "Hangar_Take_6",
                                    "Hangar_Take_7",
                                    "Junior_Accountant",
                                    "Personnel_Manager",
                                    "Project_Manager",
                                    "Rent_Factory_Facility",
                                    "Rent_Office",
                                    "Rent_Research_Facility",
                                    "Security_Officer",
                                    "Skill_Plan_Manager",
                                    "Starbase_Defense_Operator",
                                    "Starbase_Fuel_Technician",
                                    "Station_Manager",
                                    "Trader",
                                ],
                                "type": "string",
                            },
                            "type": "array",
                            "uniqueItems": True,
                        },
                        "grantable_roles_at_hq": {
                            "items": {
                                "description": "grantable_roles_at_hq string",
                                "enum": [
                                    "Account_Take_1",
                                    "Account_Take_2",
                                    "Account_Take_3",
                                    "Account_Take_4",
                                    "Account_Take_5",
                                    "Account_Take_6",
                                    "Account_Take_7",
                                    "Accountant",
                                    "Auditor",
                                    "Brand_Manager",
                                    "Communications_Officer",
                                    "Config_Equipment",
                                    "Config_Starbase_Equipment",
                                    "Container_Take_1",
                                    "Container_Take_2",
                                    "Container_Take_3",
                                    "Container_Take_4",
                                    "Container_Take_5",
                                    "Container_Take_6",
                                    "Container_Take_7",
                                    "Contract_Manager",
                                    "Deliveries_Container_Take",
                                    "Deliveries_Query",
                                    "Deliveries_Take",
                                    "Diplomat",
                                    "Director",
                                    "Factory_Manager",
                                    "Fitting_Manager",
                                    "Hangar_Query_1",
                                    "Hangar_Query_2",
                                    "Hangar_Query_3",
                                    "Hangar_Query_4",
                                    "Hangar_Query_5",
                                    "Hangar_Query_6",
                                    "Hangar_Query_7",
                                    "Hangar_Take_1",
                                    "Hangar_Take_2",
                                    "Hangar_Take_3",
                                    "Hangar_Take_4",
                                    "Hangar_Take_5",
                                    "Hangar_Take_6",
                                    "Hangar_Take_7",
                                    "Junior_Accountant",
                                    "Personnel_Manager",
                                    "Project_Manager",
                                    "Rent_Factory_Facility",
                                    "Rent_Office",
                                    "Rent_Research_Facility",
                                    "Security_Officer",
                                    "Skill_Plan_Manager",
                                    "Starbase_Defense_Operator",
                                    "Starbase_Fuel_Technician",
                                    "Station_Manager",
                                    "Trader",
                                ],
                                "type": "string",
                            },
                            "type": "array",
                            "uniqueItems": True,
                        },
                        "grantable_roles_at_other": {
                            "items": {
                                "description": "grantable_roles_at_other string",
                                "enum": [
                                    "Account_Take_1",
                                    "Account_Take_2",
                                    "Account_Take_3",
                                    "Account_Take_4",
                                    "Account_Take_5",
                                    "Account_Take_6",
                                    "Account_Take_7",
                                    "Accountant",
                                    "Auditor",
                                    "Brand_Manager",
                                    "Communications_Officer",
                                    "Config_Equipment",
                                    "Config_Starbase_Equipment",
                                    "Container_Take_1",
                                    "Container_Take_2",
                                    "Container_Take_3",
                                    "Container_Take_4",
                                    "Container_Take_5",
                                    "Container_Take_6",
                                    "Container_Take_7",
                                    "Contract_Manager",
                                    "Deliveries_Container_Take",
                                    "Deliveries_Query",
                                    "Deliveries_Take",
                                    "Diplomat",
                                    "Director",
                                    "Factory_Manager",
                                    "Fitting_Manager",
                                    "Hangar_Query_1",
                                    "Hangar_Query_2",
                                    "Hangar_Query_3",
                                    "Hangar_Query_4",
                                    "Hangar_Query_5",
                                    "Hangar_Query_6",
                                    "Hangar_Query_7",
                                    "Hangar_Take_1",
                                    "Hangar_Take_2",
                                    "Hangar_Take_3",
                                    "Hangar_Take_4",
                                    "Hangar_Take_5",
                                    "Hangar_Take_6",
                                    "Hangar_Take_7",
                                    "Junior_Accountant",
                                    "Personnel_Manager",
                                    "Project_Manager",
                                    "Rent_Factory_Facility",
                                    "Rent_Office",
                                    "Rent_Research_Facility",
                                    "Security_Officer",
                                    "Skill_Plan_Manager",
                                    "Starbase_Defense_Operator",
                                    "Starbase_Fuel_Technician",
                                    "Station_Manager",
                                    "Trader",
                                ],
                                "type": "string",
                            },
                            "type": "array",
                            "uniqueItems": True,
                        },
                        "name": {"type": "string"},
                        "roles": {
                            "items": {
                                "description": "role string",
                                "enum": [
                                    "Account_Take_1",
                                    "Account_Take_2",
                                    "Account_Take_3",
                                    "Account_Take_4",
                                    "Account_Take_5",
                                    "Account_Take_6",
                                    "Account_Take_7",
                                    "Accountant",
                                    "Auditor",
                                    "Brand_Manager",
                                    "Communications_Officer",
                                    "Config_Equipment",
                                    "Config_Starbase_Equipment",
                                    "Container_Take_1",
                                    "Container_Take_2",
                                    "Container_Take_3",
                                    "Container_Take_4",
                                    "Container_Take_5",
                                    "Container_Take_6",
                                    "Container_Take_7",
                                    "Contract_Manager",
                                    "Deliveries_Container_Take",
                                    "Deliveries_Query",
                                    "Deliveries_Take",
                                    "Diplomat",
                                    "Director",
                                    "Factory_Manager",
                                    "Fitting_Manager",
                                    "Hangar_Query_1",
                                    "Hangar_Query_2",
                                    "Hangar_Query_3",
                                    "Hangar_Query_4",
                                    "Hangar_Query_5",
                                    "Hangar_Query_6",
                                    "Hangar_Query_7",
                                    "Hangar_Take_1",
                                    "Hangar_Take_2",
                                    "Hangar_Take_3",
                                    "Hangar_Take_4",
                                    "Hangar_Take_5",
                                    "Hangar_Take_6",
                                    "Hangar_Take_7",
                                    "Junior_Accountant",
                                    "Personnel_Manager",
                                    "Project_Manager",
                                    "Rent_Factory_Facility",
                                    "Rent_Office",
                                    "Rent_Research_Facility",
                                    "Security_Officer",
                                    "Skill_Plan_Manager",
                                    "Starbase_Defense_Operator",
                                    "Starbase_Fuel_Technician",
                                    "Station_Manager",
                                    "Trader",
                                ],
                                "type": "string",
                            },
                            "type": "array",
                            "uniqueItems": True,
                        },
                        "roles_at_base": {
                            "items": {
                                "description": "roles_at_base string",
                                "enum": [
                                    "Account_Take_1",
                                    "Account_Take_2",
                                    "Account_Take_3",
                                    "Account_Take_4",
                                    "Account_Take_5",
                                    "Account_Take_6",
                                    "Account_Take_7",
                                    "Accountant",
                                    "Auditor",
                                    "Brand_Manager",
                                    "Communications_Officer",
                                    "Config_Equipment",
                                    "Config_Starbase_Equipment",
                                    "Container_Take_1",
                                    "Container_Take_2",
                                    "Container_Take_3",
                                    "Container_Take_4",
                                    "Container_Take_5",
                                    "Container_Take_6",
                                    "Container_Take_7",
                                    "Contract_Manager",
                                    "Deliveries_Container_Take",
                                    "Deliveries_Query",
                                    "Deliveries_Take",
                                    "Diplomat",
                                    "Director",
                                    "Factory_Manager",
                                    "Fitting_Manager",
                                    "Hangar_Query_1",
                                    "Hangar_Query_2",
                                    "Hangar_Query_3",
                                    "Hangar_Query_4",
                                    "Hangar_Query_5",
                                    "Hangar_Query_6",
                                    "Hangar_Query_7",
                                    "Hangar_Take_1",
                                    "Hangar_Take_2",
                                    "Hangar_Take_3",
                                    "Hangar_Take_4",
                                    "Hangar_Take_5",
                                    "Hangar_Take_6",
                                    "Hangar_Take_7",
                                    "Junior_Accountant",
                                    "Personnel_Manager",
                                    "Project_Manager",
                                    "Rent_Factory_Facility",
                                    "Rent_Office",
                                    "Rent_Research_Facility",
                                    "Security_Officer",
                                    "Skill_Plan_Manager",
                                    "Starbase_Defense_Operator",
                                    "Starbase_Fuel_Technician",
                                    "Station_Manager",
                                    "Trader",
                                ],
                                "type": "string",
                            },
                            "type": "array",
                            "uniqueItems": True,
                        },
                        "roles_at_hq": {
                            "items": {
                                "description": "roles_at_hq string",
                                "enum": [
                                    "Account_Take_1",
                                    "Account_Take_2",
                                    "Account_Take_3",
                                    "Account_Take_4",
                                    "Account_Take_5",
                                    "Account_Take_6",
                                    "Account_Take_7",
                                    "Accountant",
                                    "Auditor",
                                    "Brand_Manager",
                                    "Communications_Officer",
                                    "Config_Equipment",
                                    "Config_Starbase_Equipment",
                                    "Container_Take_1",
                                    "Container_Take_2",
                                    "Container_Take_3",
                                    "Container_Take_4",
                                    "Container_Take_5",
                                    "Container_Take_6",
                                    "Container_Take_7",
                                    "Contract_Manager",
                                    "Deliveries_Container_Take",
                                    "Deliveries_Query",
                                    "Deliveries_Take",
                                    "Diplomat",
                                    "Director",
                                    "Factory_Manager",
                                    "Fitting_Manager",
                                    "Hangar_Query_1",
                                    "Hangar_Query_2",
                                    "Hangar_Query_3",
                                    "Hangar_Query_4",
                                    "Hangar_Query_5",
                                    "Hangar_Query_6",
                                    "Hangar_Query_7",
                                    "Hangar_Take_1",
                                    "Hangar_Take_2",
                                    "Hangar_Take_3",
                                    "Hangar_Take_4",
                                    "Hangar_Take_5",
                                    "Hangar_Take_6",
                                    "Hangar_Take_7",
                                    "Junior_Accountant",
                                    "Personnel_Manager",
                                    "Project_Manager",
                                    "Rent_Factory_Facility",
                                    "Rent_Office",
                                    "Rent_Research_Facility",
                                    "Security_Officer",
                                    "Skill_Plan_Manager",
                                    "Starbase_Defense_Operator",
                                    "Starbase_Fuel_Technician",
                                    "Station_Manager",
                                    "Trader",
                                ],
                                "type": "string",
                            },
                            "type": "array",
                            "uniqueItems": True,
                        },
                        "roles_at_other": {
                            "items": {
                                "description": "roles_at_other string",
                                "enum": [
                                    "Account_Take_1",
                                    "Account_Take_2",
                                    "Account_Take_3",
                                    "Account_Take_4",
                                    "Account_Take_5",
                                    "Account_Take_6",
                                    "Account_Take_7",
                                    "Accountant",
                                    "Auditor",
                                    "Brand_Manager",
                                    "Communications_Officer",
                                    "Config_Equipment",
                                    "Config_Starbase_Equipment",
                                    "Container_Take_1",
                                    "Container_Take_2",
                                    "Container_Take_3",
                                    "Container_Take_4",
                                    "Container_Take_5",
                                    "Container_Take_6",
                                    "Container_Take_7",
                                    "Contract_Manager",
                                    "Deliveries_Container_Take",
                                    "Deliveries_Query",
                                    "Deliveries_Take",
                                    "Diplomat",
                                    "Director",
                                    "Factory_Manager",
                                    "Fitting_Manager",
                                    "Hangar_Query_1",
                                    "Hangar_Query_2",
                                    "Hangar_Query_3",
                                    "Hangar_Query_4",
                                    "Hangar_Query_5",
                                    "Hangar_Query_6",
                                    "Hangar_Query_7",
                                    "Hangar_Take_1",
                                    "Hangar_Take_2",
                                    "Hangar_Take_3",
                                    "Hangar_Take_4",
                                    "Hangar_Take_5",
                                    "Hangar_Take_6",
                                    "Hangar_Take_7",
                                    "Junior_Accountant",
                                    "Personnel_Manager",
                                    "Project_Manager",
                                    "Rent_Factory_Facility",
                                    "Rent_Office",
                                    "Rent_Research_Facility",
                                    "Security_Officer",
                                    "Skill_Plan_Manager",
                                    "Starbase_Defense_Operator",
                                    "Starbase_Fuel_Technician",
                                    "Station_Manager",
                                    "Trader",
                                ],
                                "type": "string",
                            },
                            "type": "array",
                            "uniqueItems": True,
                        },
                        "title_id": {"format": "int64", "type": "integer"},
                    },
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsCorporationIdTitlesResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_npccorps(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_corporation.GetCorporationsNpccorpsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsNpccorps.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_corporation.GetCorporationsNpccorpsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsNpccorps",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {"items": {"format": "int64", "type": "integer"}, "type": "array"}
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation.GetCorporationsNpccorpsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_corporations_corporation_id",
    "validate_get_corporations_corporation_id_alliancehistory",
    "validate_get_corporations_corporation_id_blueprints",
    "validate_get_corporations_corporation_id_containers_logs",
    "validate_get_corporations_corporation_id_divisions",
    "validate_get_corporations_corporation_id_facilities",
    "validate_get_corporations_corporation_id_icons",
    "validate_get_corporations_corporation_id_medals",
    "validate_get_corporations_corporation_id_medals_issued",
    "validate_get_corporations_corporation_id_members",
    "validate_get_corporations_corporation_id_members_limit",
    "validate_get_corporations_corporation_id_members_titles",
    "validate_get_corporations_corporation_id_membertracking",
    "validate_get_corporations_corporation_id_roles",
    "validate_get_corporations_corporation_id_roles_history",
    "validate_get_corporations_corporation_id_shareholders",
    "validate_get_corporations_corporation_id_standings",
    "validate_get_corporations_corporation_id_starbases",
    "validate_get_corporations_corporation_id_starbases_starbase_id",
    "validate_get_corporations_corporation_id_structures",
    "validate_get_corporations_corporation_id_titles",
    "validate_get_corporations_npccorps",
]
