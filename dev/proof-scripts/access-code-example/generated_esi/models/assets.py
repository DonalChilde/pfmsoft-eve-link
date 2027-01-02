"""Generated response models for Assets."""

from typing import Literal

import msgspec

type GetCharactersCharacterIdAssetsResponseItemLocationFlagEnum = Literal[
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
]

type GetCharactersCharacterIdAssetsResponseItemLocationTypeEnum = Literal[
    "station", "solar_system", "item", "other"
]


class GetCharactersCharacterIdAssetsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdAssets."""

    is_blueprint_copy: bool | msgspec.UnsetType = msgspec.UNSET
    is_singleton: bool
    item_id: int
    location_flag: GetCharactersCharacterIdAssetsResponseItemLocationFlagEnum
    location_id: int
    location_type: GetCharactersCharacterIdAssetsResponseItemLocationTypeEnum
    quantity: int
    type_id: int


type GetCharactersCharacterIdAssetsResponse = list[
    GetCharactersCharacterIdAssetsResponseItem
]

type GetCorporationsCorporationIdAssetsResponseItemLocationFlagEnum = Literal[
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
]

type GetCorporationsCorporationIdAssetsResponseItemLocationTypeEnum = Literal[
    "station", "solar_system", "item", "other"
]


class GetCorporationsCorporationIdAssetsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdAssets."""

    is_blueprint_copy: bool | msgspec.UnsetType = msgspec.UNSET
    is_singleton: bool
    item_id: int
    location_flag: GetCorporationsCorporationIdAssetsResponseItemLocationFlagEnum
    location_id: int
    location_type: GetCorporationsCorporationIdAssetsResponseItemLocationTypeEnum
    quantity: int
    type_id: int


type GetCorporationsCorporationIdAssetsResponse = list[
    GetCorporationsCorporationIdAssetsResponseItem
]


class PostCharactersCharacterIdAssetsLocationsResponseItemPosition(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostCharactersCharacterIdAssetsLocations."""

    x: float
    y: float
    z: float


class PostCharactersCharacterIdAssetsLocationsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostCharactersCharacterIdAssetsLocations."""

    item_id: int
    position: PostCharactersCharacterIdAssetsLocationsResponseItemPosition


type PostCharactersCharacterIdAssetsLocationsResponse = list[
    PostCharactersCharacterIdAssetsLocationsResponseItem
]


class PostCharactersCharacterIdAssetsNamesResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostCharactersCharacterIdAssetsNames."""

    item_id: int
    name: str


type PostCharactersCharacterIdAssetsNamesResponse = list[
    PostCharactersCharacterIdAssetsNamesResponseItem
]


class PostCorporationsCorporationIdAssetsLocationsResponseItemPosition(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostCorporationsCorporationIdAssetsLocations."""

    x: float
    y: float
    z: float


class PostCorporationsCorporationIdAssetsLocationsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostCorporationsCorporationIdAssetsLocations."""

    item_id: int
    position: PostCorporationsCorporationIdAssetsLocationsResponseItemPosition


type PostCorporationsCorporationIdAssetsLocationsResponse = list[
    PostCorporationsCorporationIdAssetsLocationsResponseItem
]


class PostCorporationsCorporationIdAssetsNamesResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostCorporationsCorporationIdAssetsNames."""

    item_id: int
    name: str


type PostCorporationsCorporationIdAssetsNamesResponse = list[
    PostCorporationsCorporationIdAssetsNamesResponseItem
]

__all__ = [
    "GetCharactersCharacterIdAssetsResponse",
    "GetCharactersCharacterIdAssetsResponseItem",
    "GetCharactersCharacterIdAssetsResponseItemLocationFlagEnum",
    "GetCharactersCharacterIdAssetsResponseItemLocationTypeEnum",
    "GetCorporationsCorporationIdAssetsResponse",
    "GetCorporationsCorporationIdAssetsResponseItem",
    "GetCorporationsCorporationIdAssetsResponseItemLocationFlagEnum",
    "GetCorporationsCorporationIdAssetsResponseItemLocationTypeEnum",
    "PostCharactersCharacterIdAssetsLocationsResponse",
    "PostCharactersCharacterIdAssetsLocationsResponseItem",
    "PostCharactersCharacterIdAssetsLocationsResponseItemPosition",
    "PostCharactersCharacterIdAssetsNamesResponse",
    "PostCharactersCharacterIdAssetsNamesResponseItem",
    "PostCorporationsCorporationIdAssetsLocationsResponse",
    "PostCorporationsCorporationIdAssetsLocationsResponseItem",
    "PostCorporationsCorporationIdAssetsLocationsResponseItemPosition",
    "PostCorporationsCorporationIdAssetsNamesResponse",
    "PostCorporationsCorporationIdAssetsNamesResponseItem",
]
