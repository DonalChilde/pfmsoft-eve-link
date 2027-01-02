"""Generated response models for Corporation."""

from typing import Literal

import msgspec


class GetCorporationsCorporationIdAlliancehistoryResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdAlliancehistory."""

    alliance_id: int | msgspec.UnsetType = msgspec.UNSET
    is_deleted: bool | msgspec.UnsetType = msgspec.UNSET
    record_id: int
    start_date: str


type GetCorporationsCorporationIdAlliancehistoryResponse = list[
    GetCorporationsCorporationIdAlliancehistoryResponseItem
]

type GetCorporationsCorporationIdBlueprintsResponseItemLocationFlagEnum = Literal[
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


class GetCorporationsCorporationIdBlueprintsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdBlueprints."""

    item_id: int
    location_flag: GetCorporationsCorporationIdBlueprintsResponseItemLocationFlagEnum
    location_id: int
    material_efficiency: int
    quantity: int
    runs: int
    time_efficiency: int
    type_id: int


type GetCorporationsCorporationIdBlueprintsResponse = list[
    GetCorporationsCorporationIdBlueprintsResponseItem
]

type GetCorporationsCorporationIdContainersLogsResponseItemActionEnum = Literal[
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
]

type GetCorporationsCorporationIdContainersLogsResponseItemLocationFlagEnum = Literal[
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

type GetCorporationsCorporationIdContainersLogsResponseItemPasswordTypeEnum = Literal[
    "config", "general"
]


class GetCorporationsCorporationIdContainersLogsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdContainersLogs."""

    action: GetCorporationsCorporationIdContainersLogsResponseItemActionEnum
    character_id: int
    container_id: int
    container_type_id: int
    location_flag: (
        GetCorporationsCorporationIdContainersLogsResponseItemLocationFlagEnum
    )
    location_id: int
    logged_at: str
    new_config_bitmask: int | msgspec.UnsetType = msgspec.UNSET
    old_config_bitmask: int | msgspec.UnsetType = msgspec.UNSET
    password_type: (
        GetCorporationsCorporationIdContainersLogsResponseItemPasswordTypeEnum
        | msgspec.UnsetType
    ) = msgspec.UNSET
    quantity: int | msgspec.UnsetType = msgspec.UNSET
    type_id: int | msgspec.UnsetType = msgspec.UNSET


type GetCorporationsCorporationIdContainersLogsResponse = list[
    GetCorporationsCorporationIdContainersLogsResponseItem
]


class GetCorporationsCorporationIdDivisionsResponseHangarItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdDivisions.

    hangar object
    """

    division: int | msgspec.UnsetType = msgspec.UNSET
    name: str | msgspec.UnsetType = msgspec.UNSET


class GetCorporationsCorporationIdDivisionsResponseWalletItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdDivisions.

    wallet object
    """

    division: int | msgspec.UnsetType = msgspec.UNSET
    name: str | msgspec.UnsetType = msgspec.UNSET


class GetCorporationsCorporationIdDivisionsResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdDivisions."""

    hangar: (
        list[GetCorporationsCorporationIdDivisionsResponseHangarItem]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    wallet: (
        list[GetCorporationsCorporationIdDivisionsResponseWalletItem]
        | msgspec.UnsetType
    ) = msgspec.UNSET


class GetCorporationsCorporationIdFacilitiesResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdFacilities."""

    facility_id: int
    system_id: int
    type_id: int


type GetCorporationsCorporationIdFacilitiesResponse = list[
    GetCorporationsCorporationIdFacilitiesResponseItem
]


class GetCorporationsCorporationIdIconsResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdIcons."""

    px128x128: str | msgspec.UnsetType = msgspec.UNSET
    px256x256: str | msgspec.UnsetType = msgspec.UNSET
    px64x64: str | msgspec.UnsetType = msgspec.UNSET


type GetCorporationsCorporationIdMedalsIssuedResponseItemStatusEnum = Literal[
    "private", "public"
]


class GetCorporationsCorporationIdMedalsIssuedResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdMedalsIssued."""

    character_id: int
    issued_at: str
    issuer_id: int
    medal_id: int
    reason: str
    status: GetCorporationsCorporationIdMedalsIssuedResponseItemStatusEnum


type GetCorporationsCorporationIdMedalsIssuedResponse = list[
    GetCorporationsCorporationIdMedalsIssuedResponseItem
]


class GetCorporationsCorporationIdMedalsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdMedals."""

    created_at: str
    creator_id: int
    description: str
    medal_id: int
    title: str


type GetCorporationsCorporationIdMedalsResponse = list[
    GetCorporationsCorporationIdMedalsResponseItem
]

type GetCorporationsCorporationIdMembersLimitResponse = int

type GetCorporationsCorporationIdMembersResponse = list[int]


class GetCorporationsCorporationIdMembersTitlesResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdMembersTitles."""

    character_id: int
    titles: list[int]


type GetCorporationsCorporationIdMembersTitlesResponse = list[
    GetCorporationsCorporationIdMembersTitlesResponseItem
]


class GetCorporationsCorporationIdMembertrackingResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdMembertracking."""

    base_id: int | msgspec.UnsetType = msgspec.UNSET
    character_id: int
    location_id: int | msgspec.UnsetType = msgspec.UNSET
    logoff_date: str | msgspec.UnsetType = msgspec.UNSET
    logon_date: str | msgspec.UnsetType = msgspec.UNSET
    ship_type_id: int | msgspec.UnsetType = msgspec.UNSET
    start_date: str | msgspec.UnsetType = msgspec.UNSET


type GetCorporationsCorporationIdMembertrackingResponse = list[
    GetCorporationsCorporationIdMembertrackingResponseItem
]

type GetCorporationsCorporationIdResponseFriendlyFireEnum = Literal["legal", "illegal"]


class CorporationsDetailPalette(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationId."""

    main_color: str
    secondary_color: str | msgspec.UnsetType = msgspec.UNSET
    tertiary_color: str | msgspec.UnsetType = msgspec.UNSET


type GetCorporationsCorporationIdResponseStateEnum = Literal["active", "closed"]


class CorporationsDetailTaxrates(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationId."""

    isk: float
    loyalty_point: float


type GetCorporationsCorporationIdResponseTypeEnum = Literal["player_owned", "npc_owned"]


class GetCorporationsCorporationIdResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationId."""

    alliance_id: int | msgspec.UnsetType = msgspec.UNSET
    ceo_id: int | msgspec.UnsetType = msgspec.UNSET
    creator_id: int | msgspec.UnsetType = msgspec.UNSET
    date_founded: str | msgspec.UnsetType = msgspec.UNSET
    description: str
    enlisted_faction_id: int | msgspec.UnsetType = msgspec.UNSET
    friendly_fire: GetCorporationsCorporationIdResponseFriendlyFireEnum
    home_station_id: int
    member_count: int
    name: str
    palette: CorporationsDetailPalette | msgspec.UnsetType = msgspec.UNSET
    shares: int
    state: GetCorporationsCorporationIdResponseStateEnum
    tax_rates: CorporationsDetailTaxrates
    ticker: str
    type: GetCorporationsCorporationIdResponseTypeEnum
    url: str | msgspec.UnsetType = msgspec.UNSET
    war_eligible: bool


type GetCorporationsCorporationIdRolesHistoryResponseItemNewRolesItemEnum = Literal[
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
]

type GetCorporationsCorporationIdRolesHistoryResponseItemOldRolesItemEnum = Literal[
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
]

type GetCorporationsCorporationIdRolesHistoryResponseItemRoleTypeEnum = Literal[
    "grantable_roles",
    "grantable_roles_at_base",
    "grantable_roles_at_hq",
    "grantable_roles_at_other",
    "roles",
    "roles_at_base",
    "roles_at_hq",
    "roles_at_other",
]


class GetCorporationsCorporationIdRolesHistoryResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdRolesHistory."""

    changed_at: str
    character_id: int
    issuer_id: int
    new_roles: list[
        GetCorporationsCorporationIdRolesHistoryResponseItemNewRolesItemEnum
    ]
    old_roles: list[
        GetCorporationsCorporationIdRolesHistoryResponseItemOldRolesItemEnum
    ]
    role_type: GetCorporationsCorporationIdRolesHistoryResponseItemRoleTypeEnum


type GetCorporationsCorporationIdRolesHistoryResponse = list[
    GetCorporationsCorporationIdRolesHistoryResponseItem
]

type GetCorporationsCorporationIdRolesResponseItemGrantableRolesItemEnum = Literal[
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
]

type GetCorporationsCorporationIdRolesResponseItemGrantableRolesAtBaseItemEnum = (
    Literal[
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
    ]
)

type GetCorporationsCorporationIdRolesResponseItemGrantableRolesAtHqItemEnum = Literal[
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
]

type GetCorporationsCorporationIdRolesResponseItemGrantableRolesAtOtherItemEnum = (
    Literal[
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
    ]
)

type GetCorporationsCorporationIdRolesResponseItemRolesItemEnum = Literal[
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
]

type GetCorporationsCorporationIdRolesResponseItemRolesAtBaseItemEnum = Literal[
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
]

type GetCorporationsCorporationIdRolesResponseItemRolesAtHqItemEnum = Literal[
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
]

type GetCorporationsCorporationIdRolesResponseItemRolesAtOtherItemEnum = Literal[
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
]


class GetCorporationsCorporationIdRolesResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdRoles."""

    character_id: int
    grantable_roles: (
        list[GetCorporationsCorporationIdRolesResponseItemGrantableRolesItemEnum]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    grantable_roles_at_base: (
        list[GetCorporationsCorporationIdRolesResponseItemGrantableRolesAtBaseItemEnum]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    grantable_roles_at_hq: (
        list[GetCorporationsCorporationIdRolesResponseItemGrantableRolesAtHqItemEnum]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    grantable_roles_at_other: (
        list[GetCorporationsCorporationIdRolesResponseItemGrantableRolesAtOtherItemEnum]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    roles: (
        list[GetCorporationsCorporationIdRolesResponseItemRolesItemEnum]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    roles_at_base: (
        list[GetCorporationsCorporationIdRolesResponseItemRolesAtBaseItemEnum]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    roles_at_hq: (
        list[GetCorporationsCorporationIdRolesResponseItemRolesAtHqItemEnum]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    roles_at_other: (
        list[GetCorporationsCorporationIdRolesResponseItemRolesAtOtherItemEnum]
        | msgspec.UnsetType
    ) = msgspec.UNSET


type GetCorporationsCorporationIdRolesResponse = list[
    GetCorporationsCorporationIdRolesResponseItem
]

type GetCorporationsCorporationIdShareholdersResponseItemShareholderTypeEnum = Literal[
    "character", "corporation"
]


class GetCorporationsCorporationIdShareholdersResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdShareholders."""

    share_count: int
    shareholder_id: int
    shareholder_type: (
        GetCorporationsCorporationIdShareholdersResponseItemShareholderTypeEnum
    )


type GetCorporationsCorporationIdShareholdersResponse = list[
    GetCorporationsCorporationIdShareholdersResponseItem
]

type GetCorporationsCorporationIdStandingsResponseItemFromTypeEnum = Literal[
    "agent", "npc_corp", "faction"
]


class GetCorporationsCorporationIdStandingsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdStandings."""

    from_id: int
    from_type: GetCorporationsCorporationIdStandingsResponseItemFromTypeEnum
    standing: float


type GetCorporationsCorporationIdStandingsResponse = list[
    GetCorporationsCorporationIdStandingsResponseItem
]

type GetCorporationsCorporationIdStarbasesResponseItemStateEnum = Literal[
    "offline", "online", "onlining", "reinforced", "unanchoring"
]


class GetCorporationsCorporationIdStarbasesResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdStarbases."""

    moon_id: int | msgspec.UnsetType = msgspec.UNSET
    onlined_since: str | msgspec.UnsetType = msgspec.UNSET
    reinforced_until: str | msgspec.UnsetType = msgspec.UNSET
    starbase_id: int
    state: (
        GetCorporationsCorporationIdStarbasesResponseItemStateEnum | msgspec.UnsetType
    ) = msgspec.UNSET
    system_id: int
    type_id: int
    unanchor_at: str | msgspec.UnsetType = msgspec.UNSET


type GetCorporationsCorporationIdStarbasesResponse = list[
    GetCorporationsCorporationIdStarbasesResponseItem
]

type GetCorporationsCorporationIdStarbasesStarbaseIdResponseAnchorEnum = Literal[
    "alliance_member",
    "config_starbase_equipment_role",
    "corporation_member",
    "starbase_fuel_technician_role",
]

type GetCorporationsCorporationIdStarbasesStarbaseIdResponseFuelBayTakeEnum = Literal[
    "alliance_member",
    "config_starbase_equipment_role",
    "corporation_member",
    "starbase_fuel_technician_role",
]

type GetCorporationsCorporationIdStarbasesStarbaseIdResponseFuelBayViewEnum = Literal[
    "alliance_member",
    "config_starbase_equipment_role",
    "corporation_member",
    "starbase_fuel_technician_role",
]


class GetCorporationsCorporationIdStarbasesStarbaseIdResponseFuelsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdStarbasesStarbaseId.

    fuel object
    """

    quantity: int
    type_id: int


type GetCorporationsCorporationIdStarbasesStarbaseIdResponseOfflineEnum = Literal[
    "alliance_member",
    "config_starbase_equipment_role",
    "corporation_member",
    "starbase_fuel_technician_role",
]

type GetCorporationsCorporationIdStarbasesStarbaseIdResponseOnlineEnum = Literal[
    "alliance_member",
    "config_starbase_equipment_role",
    "corporation_member",
    "starbase_fuel_technician_role",
]

type GetCorporationsCorporationIdStarbasesStarbaseIdResponseUnanchorEnum = Literal[
    "alliance_member",
    "config_starbase_equipment_role",
    "corporation_member",
    "starbase_fuel_technician_role",
]


class GetCorporationsCorporationIdStarbasesStarbaseIdResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdStarbasesStarbaseId."""

    allow_alliance_members: bool
    allow_corporation_members: bool
    anchor: GetCorporationsCorporationIdStarbasesStarbaseIdResponseAnchorEnum
    attack_if_at_war: bool
    attack_if_other_security_status_dropping: bool
    attack_security_status_threshold: float | msgspec.UnsetType = msgspec.UNSET
    attack_standing_threshold: float | msgspec.UnsetType = msgspec.UNSET
    fuel_bay_take: (
        GetCorporationsCorporationIdStarbasesStarbaseIdResponseFuelBayTakeEnum
    )
    fuel_bay_view: (
        GetCorporationsCorporationIdStarbasesStarbaseIdResponseFuelBayViewEnum
    )
    fuels: (
        list[GetCorporationsCorporationIdStarbasesStarbaseIdResponseFuelsItem]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    offline: GetCorporationsCorporationIdStarbasesStarbaseIdResponseOfflineEnum
    online: GetCorporationsCorporationIdStarbasesStarbaseIdResponseOnlineEnum
    unanchor: GetCorporationsCorporationIdStarbasesStarbaseIdResponseUnanchorEnum
    use_alliance_standings: bool


type GetCorporationsCorporationIdStructuresResponseItemServicesItemStateEnum = Literal[
    "online", "offline", "cleanup"
]


class GetCorporationsCorporationIdStructuresResponseItemServicesItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdStructures.

    service object
    """

    name: str
    state: GetCorporationsCorporationIdStructuresResponseItemServicesItemStateEnum


type GetCorporationsCorporationIdStructuresResponseItemStateEnum = Literal[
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
]


class GetCorporationsCorporationIdStructuresResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdStructures."""

    corporation_id: int
    fuel_expires: str | msgspec.UnsetType = msgspec.UNSET
    name: str | msgspec.UnsetType = msgspec.UNSET
    next_reinforce_apply: str | msgspec.UnsetType = msgspec.UNSET
    next_reinforce_hour: int | msgspec.UnsetType = msgspec.UNSET
    profile_id: int
    reinforce_hour: int | msgspec.UnsetType = msgspec.UNSET
    services: (
        list[GetCorporationsCorporationIdStructuresResponseItemServicesItem]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    state: GetCorporationsCorporationIdStructuresResponseItemStateEnum
    state_timer_end: str | msgspec.UnsetType = msgspec.UNSET
    state_timer_start: str | msgspec.UnsetType = msgspec.UNSET
    structure_id: int
    system_id: int
    type_id: int
    unanchors_at: str | msgspec.UnsetType = msgspec.UNSET


type GetCorporationsCorporationIdStructuresResponse = list[
    GetCorporationsCorporationIdStructuresResponseItem
]

type GetCorporationsCorporationIdTitlesResponseItemGrantableRolesItemEnum = Literal[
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
]

type GetCorporationsCorporationIdTitlesResponseItemGrantableRolesAtBaseItemEnum = (
    Literal[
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
    ]
)

type GetCorporationsCorporationIdTitlesResponseItemGrantableRolesAtHqItemEnum = Literal[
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
]

type GetCorporationsCorporationIdTitlesResponseItemGrantableRolesAtOtherItemEnum = (
    Literal[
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
    ]
)

type GetCorporationsCorporationIdTitlesResponseItemRolesItemEnum = Literal[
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
]

type GetCorporationsCorporationIdTitlesResponseItemRolesAtBaseItemEnum = Literal[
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
]

type GetCorporationsCorporationIdTitlesResponseItemRolesAtHqItemEnum = Literal[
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
]

type GetCorporationsCorporationIdTitlesResponseItemRolesAtOtherItemEnum = Literal[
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
]


class GetCorporationsCorporationIdTitlesResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdTitles."""

    grantable_roles: (
        list[GetCorporationsCorporationIdTitlesResponseItemGrantableRolesItemEnum]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    grantable_roles_at_base: (
        list[GetCorporationsCorporationIdTitlesResponseItemGrantableRolesAtBaseItemEnum]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    grantable_roles_at_hq: (
        list[GetCorporationsCorporationIdTitlesResponseItemGrantableRolesAtHqItemEnum]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    grantable_roles_at_other: (
        list[
            GetCorporationsCorporationIdTitlesResponseItemGrantableRolesAtOtherItemEnum
        ]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    name: str | msgspec.UnsetType = msgspec.UNSET
    roles: (
        list[GetCorporationsCorporationIdTitlesResponseItemRolesItemEnum]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    roles_at_base: (
        list[GetCorporationsCorporationIdTitlesResponseItemRolesAtBaseItemEnum]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    roles_at_hq: (
        list[GetCorporationsCorporationIdTitlesResponseItemRolesAtHqItemEnum]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    roles_at_other: (
        list[GetCorporationsCorporationIdTitlesResponseItemRolesAtOtherItemEnum]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    title_id: int | msgspec.UnsetType = msgspec.UNSET


type GetCorporationsCorporationIdTitlesResponse = list[
    GetCorporationsCorporationIdTitlesResponseItem
]

type GetCorporationsNpccorpsResponse = list[int]

__all__ = [
    "CorporationsDetailPalette",
    "CorporationsDetailTaxrates",
    "GetCorporationsCorporationIdAlliancehistoryResponse",
    "GetCorporationsCorporationIdAlliancehistoryResponseItem",
    "GetCorporationsCorporationIdBlueprintsResponse",
    "GetCorporationsCorporationIdBlueprintsResponseItem",
    "GetCorporationsCorporationIdBlueprintsResponseItemLocationFlagEnum",
    "GetCorporationsCorporationIdContainersLogsResponse",
    "GetCorporationsCorporationIdContainersLogsResponseItem",
    "GetCorporationsCorporationIdContainersLogsResponseItemActionEnum",
    "GetCorporationsCorporationIdContainersLogsResponseItemLocationFlagEnum",
    "GetCorporationsCorporationIdContainersLogsResponseItemPasswordTypeEnum",
    "GetCorporationsCorporationIdDivisionsResponse",
    "GetCorporationsCorporationIdDivisionsResponseHangarItem",
    "GetCorporationsCorporationIdDivisionsResponseWalletItem",
    "GetCorporationsCorporationIdFacilitiesResponse",
    "GetCorporationsCorporationIdFacilitiesResponseItem",
    "GetCorporationsCorporationIdIconsResponse",
    "GetCorporationsCorporationIdMedalsIssuedResponse",
    "GetCorporationsCorporationIdMedalsIssuedResponseItem",
    "GetCorporationsCorporationIdMedalsIssuedResponseItemStatusEnum",
    "GetCorporationsCorporationIdMedalsResponse",
    "GetCorporationsCorporationIdMedalsResponseItem",
    "GetCorporationsCorporationIdMembersLimitResponse",
    "GetCorporationsCorporationIdMembersResponse",
    "GetCorporationsCorporationIdMembersTitlesResponse",
    "GetCorporationsCorporationIdMembersTitlesResponseItem",
    "GetCorporationsCorporationIdMembertrackingResponse",
    "GetCorporationsCorporationIdMembertrackingResponseItem",
    "GetCorporationsCorporationIdResponse",
    "GetCorporationsCorporationIdResponseFriendlyFireEnum",
    "GetCorporationsCorporationIdResponseStateEnum",
    "GetCorporationsCorporationIdResponseTypeEnum",
    "GetCorporationsCorporationIdRolesHistoryResponse",
    "GetCorporationsCorporationIdRolesHistoryResponseItem",
    "GetCorporationsCorporationIdRolesHistoryResponseItemNewRolesItemEnum",
    "GetCorporationsCorporationIdRolesHistoryResponseItemOldRolesItemEnum",
    "GetCorporationsCorporationIdRolesHistoryResponseItemRoleTypeEnum",
    "GetCorporationsCorporationIdRolesResponse",
    "GetCorporationsCorporationIdRolesResponseItem",
    "GetCorporationsCorporationIdRolesResponseItemGrantableRolesAtBaseItemEnum",
    "GetCorporationsCorporationIdRolesResponseItemGrantableRolesAtHqItemEnum",
    "GetCorporationsCorporationIdRolesResponseItemGrantableRolesAtOtherItemEnum",
    "GetCorporationsCorporationIdRolesResponseItemGrantableRolesItemEnum",
    "GetCorporationsCorporationIdRolesResponseItemRolesAtBaseItemEnum",
    "GetCorporationsCorporationIdRolesResponseItemRolesAtHqItemEnum",
    "GetCorporationsCorporationIdRolesResponseItemRolesAtOtherItemEnum",
    "GetCorporationsCorporationIdRolesResponseItemRolesItemEnum",
    "GetCorporationsCorporationIdShareholdersResponse",
    "GetCorporationsCorporationIdShareholdersResponseItem",
    "GetCorporationsCorporationIdShareholdersResponseItemShareholderTypeEnum",
    "GetCorporationsCorporationIdStandingsResponse",
    "GetCorporationsCorporationIdStandingsResponseItem",
    "GetCorporationsCorporationIdStandingsResponseItemFromTypeEnum",
    "GetCorporationsCorporationIdStarbasesResponse",
    "GetCorporationsCorporationIdStarbasesResponseItem",
    "GetCorporationsCorporationIdStarbasesResponseItemStateEnum",
    "GetCorporationsCorporationIdStarbasesStarbaseIdResponse",
    "GetCorporationsCorporationIdStarbasesStarbaseIdResponseAnchorEnum",
    "GetCorporationsCorporationIdStarbasesStarbaseIdResponseFuelBayTakeEnum",
    "GetCorporationsCorporationIdStarbasesStarbaseIdResponseFuelBayViewEnum",
    "GetCorporationsCorporationIdStarbasesStarbaseIdResponseFuelsItem",
    "GetCorporationsCorporationIdStarbasesStarbaseIdResponseOfflineEnum",
    "GetCorporationsCorporationIdStarbasesStarbaseIdResponseOnlineEnum",
    "GetCorporationsCorporationIdStarbasesStarbaseIdResponseUnanchorEnum",
    "GetCorporationsCorporationIdStructuresResponse",
    "GetCorporationsCorporationIdStructuresResponseItem",
    "GetCorporationsCorporationIdStructuresResponseItemServicesItem",
    "GetCorporationsCorporationIdStructuresResponseItemServicesItemStateEnum",
    "GetCorporationsCorporationIdStructuresResponseItemStateEnum",
    "GetCorporationsCorporationIdTitlesResponse",
    "GetCorporationsCorporationIdTitlesResponseItem",
    "GetCorporationsCorporationIdTitlesResponseItemGrantableRolesAtBaseItemEnum",
    "GetCorporationsCorporationIdTitlesResponseItemGrantableRolesAtHqItemEnum",
    "GetCorporationsCorporationIdTitlesResponseItemGrantableRolesAtOtherItemEnum",
    "GetCorporationsCorporationIdTitlesResponseItemGrantableRolesItemEnum",
    "GetCorporationsCorporationIdTitlesResponseItemRolesAtBaseItemEnum",
    "GetCorporationsCorporationIdTitlesResponseItemRolesAtHqItemEnum",
    "GetCorporationsCorporationIdTitlesResponseItemRolesAtOtherItemEnum",
    "GetCorporationsCorporationIdTitlesResponseItemRolesItemEnum",
    "GetCorporationsNpccorpsResponse",
]
