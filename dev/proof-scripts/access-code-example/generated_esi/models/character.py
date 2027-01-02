"""Generated response models for Character."""

from typing import Literal

import msgspec


class GetCharactersCharacterIdAgentsResearchResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdAgentsResearch."""

    agent_id: int
    points_per_day: float
    remainder_points: float
    skill_type_id: int
    started_at: str


type GetCharactersCharacterIdAgentsResearchResponse = list[
    GetCharactersCharacterIdAgentsResearchResponseItem
]

type GetCharactersCharacterIdBlueprintsResponseItemLocationFlagEnum = Literal[
    "AutoFit",
    "Cargo",
    "CorpseBay",
    "DroneBay",
    "FleetHangar",
    "Deliveries",
    "HiddenModifiers",
    "Hangar",
    "HangarAll",
    "LoSlot0",
    "LoSlot1",
    "LoSlot2",
    "LoSlot3",
    "LoSlot4",
    "LoSlot5",
    "LoSlot6",
    "LoSlot7",
    "MedSlot0",
    "MedSlot1",
    "MedSlot2",
    "MedSlot3",
    "MedSlot4",
    "MedSlot5",
    "MedSlot6",
    "MedSlot7",
    "HiSlot0",
    "HiSlot1",
    "HiSlot2",
    "HiSlot3",
    "HiSlot4",
    "HiSlot5",
    "HiSlot6",
    "HiSlot7",
    "AssetSafety",
    "Locked",
    "Unlocked",
    "Implant",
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
    "SpecializedFuelBay",
    "SpecializedOreHold",
    "SpecializedGasHold",
    "SpecializedMineralHold",
    "SpecializedSalvageHold",
    "SpecializedShipHold",
    "SpecializedSmallShipHold",
    "SpecializedMediumShipHold",
    "SpecializedLargeShipHold",
    "SpecializedIndustrialShipHold",
    "SpecializedAmmoHold",
    "SpecializedCommandCenterHold",
    "SpecializedPlanetaryCommoditiesHold",
    "SpecializedMaterialBay",
    "SubSystemSlot0",
    "SubSystemSlot1",
    "SubSystemSlot2",
    "SubSystemSlot3",
    "SubSystemSlot4",
    "SubSystemSlot5",
    "SubSystemSlot6",
    "SubSystemSlot7",
    "FighterBay",
    "FighterTube0",
    "FighterTube1",
    "FighterTube2",
    "FighterTube3",
    "FighterTube4",
    "Module",
]


class GetCharactersCharacterIdBlueprintsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdBlueprints."""

    item_id: int
    location_flag: GetCharactersCharacterIdBlueprintsResponseItemLocationFlagEnum
    location_id: int
    material_efficiency: int
    quantity: int
    runs: int
    time_efficiency: int
    type_id: int


type GetCharactersCharacterIdBlueprintsResponse = list[
    GetCharactersCharacterIdBlueprintsResponseItem
]


class GetCharactersCharacterIdCorporationhistoryResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdCorporationhistory."""

    corporation_id: int
    is_deleted: bool | msgspec.UnsetType = msgspec.UNSET
    record_id: int
    start_date: str


type GetCharactersCharacterIdCorporationhistoryResponse = list[
    GetCharactersCharacterIdCorporationhistoryResponseItem
]


class GetCharactersCharacterIdFatigueResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdFatigue."""

    jump_fatigue_expire_date: str | msgspec.UnsetType = msgspec.UNSET
    last_jump_date: str | msgspec.UnsetType = msgspec.UNSET
    last_update_date: str | msgspec.UnsetType = msgspec.UNSET


class GetCharactersCharacterIdMedalsResponseItemGraphicsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdMedals.

    graphic object
    """

    color: int | msgspec.UnsetType = msgspec.UNSET
    graphic: str
    layer: int
    part: int


type GetCharactersCharacterIdMedalsResponseItemStatusEnum = Literal["public", "private"]


class GetCharactersCharacterIdMedalsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdMedals."""

    corporation_id: int
    date: str
    description: str
    graphics: list[GetCharactersCharacterIdMedalsResponseItemGraphicsItem]
    issuer_id: int
    medal_id: int
    reason: str
    status: GetCharactersCharacterIdMedalsResponseItemStatusEnum
    title: str


type GetCharactersCharacterIdMedalsResponse = list[
    GetCharactersCharacterIdMedalsResponseItem
]


class GetCharactersCharacterIdNotificationsContactsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdNotificationsContacts."""

    message: str
    notification_id: int
    send_date: str
    sender_character_id: int
    standing_level: float


type GetCharactersCharacterIdNotificationsContactsResponse = list[
    GetCharactersCharacterIdNotificationsContactsResponseItem
]

type GetCharactersCharacterIdNotificationsResponseItemSenderTypeEnum = Literal[
    "character", "corporation", "alliance", "faction", "other"
]

type GetCharactersCharacterIdNotificationsResponseItemTypeEnum = Literal[
    "AcceptedAlly",
    "AcceptedSurrender",
    "AgentRetiredTrigravian",
    "AllAnchoringMsg",
    "AllMaintenanceBillMsg",
    "AllStrucInvulnerableMsg",
    "AllStructVulnerableMsg",
    "AllWarCorpJoinedAllianceMsg",
    "AllWarDeclaredMsg",
    "AllWarInvalidatedMsg",
    "AllWarRetractedMsg",
    "AllWarSurrenderMsg",
    "AllianceCapitalChanged",
    "AllianceWarDeclaredV2",
    "AllyContractCancelled",
    "AllyJoinedWarAggressorMsg",
    "AllyJoinedWarAllyMsg",
    "AllyJoinedWarDefenderMsg",
    "BattlePunishFriendlyFire",
    "BillOutOfMoneyMsg",
    "BillPaidCorpAllMsg",
    "BountyClaimMsg",
    "BountyESSShared",
    "BountyESSTaken",
    "BountyPlacedAlliance",
    "BountyPlacedChar",
    "BountyPlacedCorp",
    "BountyYourBountyClaimed",
    "BuddyConnectContactAdd",
    "CharAppAcceptMsg",
    "CharAppRejectMsg",
    "CharAppWithdrawMsg",
    "CharLeftCorpMsg",
    "CharMedalMsg",
    "CharTerminationMsg",
    "CloneActivationMsg",
    "CloneActivationMsg2",
    "CloneMovedMsg",
    "CloneRevokedMsg1",
    "CloneRevokedMsg2",
    "CombatOperationFinished",
    "ContactAdd",
    "ContactEdit",
    "ContainerPasswordMsg",
    "ContractRegionChangedToPochven",
    "CorpAllBillMsg",
    "CorpAppAcceptMsg",
    "CorpAppInvitedMsg",
    "CorpAppNewMsg",
    "CorpAppRejectCustomMsg",
    "CorpAppRejectMsg",
    "CorpBecameWarEligible",
    "CorpDividendMsg",
    "CorpFriendlyFireDisableTimerCompleted",
    "CorpFriendlyFireDisableTimerStarted",
    "CorpFriendlyFireEnableTimerCompleted",
    "CorpFriendlyFireEnableTimerStarted",
    "CorpKicked",
    "CorpLiquidationMsg",
    "CorpNewCEOMsg",
    "CorpNewsMsg",
    "CorpNoLongerWarEligible",
    "CorpOfficeExpirationMsg",
    "CorpStructLostMsg",
    "CorpTaxChangeMsg",
    "CorpVoteCEORevokedMsg",
    "CorpVoteMsg",
    "CorpWarDeclaredMsg",
    "CorpWarDeclaredV2",
    "CorpWarFightingLegalMsg",
    "CorpWarInvalidatedMsg",
    "CorpWarRetractedMsg",
    "CorpWarSurrenderMsg",
    "CorporationGoalClosed",
    "CorporationGoalCompleted",
    "CorporationGoalCreated",
    "CorporationGoalExpired",
    "CorporationGoalLimitReached",
    "CorporationGoalNameChange",
    "CorporationLeft",
    "CustomsMsg",
    "DailyItemRewardAutoClaimed",
    "DeclareWar",
    "DistrictAttacked",
    "DustAppAcceptedMsg",
    "ESSMainBankLink",
    "EntosisCaptureStarted",
    "ExpertSystemExpired",
    "ExpertSystemExpiryImminent",
    "FWAllianceKickCeoIndividualStandingWarning",
    "FWAllianceKickMsg",
    "FWAllianceKickedCeoIndividualStanding",
    "FWAllianceWarningMsg",
    "FWCharKickMsg",
    "FWCharRankGainMsg",
    "FWCharRankLossMsg",
    "FWCharWarningMsg",
    "FWCharacterKickFromCorpIndividualStandingWarning",
    "FWCharacterKickedFromCorpIndividualStanding",
    "FWCorpJoinMsg",
    "FWCorpKickMsg",
    "FWCorpLeaveMsg",
    "FWCorpWarningMsg",
    "FWCorporationKickCeoIndividualStandingWarning",
    "FWCorporationKickedCeoIndividualStanding",
    "FacWarCorpJoinRequestMsg",
    "FacWarCorpJoinWithdrawMsg",
    "FacWarCorpLeaveRequestMsg",
    "FacWarCorpLeaveWithdrawMsg",
    "FacWarDirectEnlistmentRevoked",
    "FacWarLPDisqualifiedEvent",
    "FacWarLPDisqualifiedKill",
    "FacWarLPPayoutEvent",
    "FacWarLPPayoutKill",
    "FreelanceProjectACLDeleted",
    "FreelanceProjectClosed",
    "FreelanceProjectCompleted",
    "FreelanceProjectCreated",
    "FreelanceProjectExpired",
    "FreelanceProjectLimitReached",
    "FreelanceProjectParticipantKicked",
    "GameTimeAdded",
    "GameTimeReceived",
    "GameTimeSent",
    "GiftReceived",
    "IHubDestroyedByBillFailure",
    "IncursionCompletedMsg",
    "IndustryOperationFinished",
    "IndustryTeamAuctionLost",
    "IndustryTeamAuctionWon",
    "InfrastructureHubBillAboutToExpire",
    "InsuranceExpirationMsg",
    "InsuranceFirstShipMsg",
    "InsuranceInvalidatedMsg",
    "InsuranceIssuedMsg",
    "InsurancePayoutMsg",
    "InvasionCompletedMsg",
    "InvasionSystemLogin",
    "InvasionSystemStart",
    "JumpCloneDeletedMsg1",
    "JumpCloneDeletedMsg2",
    "KillReportFinalBlow",
    "KillReportVictim",
    "KillRightAvailable",
    "KillRightAvailableOpen",
    "KillRightEarned",
    "KillRightUnavailable",
    "KillRightUnavailableOpen",
    "KillRightUsed",
    "LPAutoRedeemed",
    "LocateCharMsg",
    "MadeWarMutual",
    "MercOfferRetractedMsg",
    "MercOfferedNegotiationMsg",
    "MercenaryDenAttacked",
    "MercenaryDenNewMTO",
    "MercenaryDenReinforced",
    "MissionCanceledTriglavian",
    "MissionOfferExpirationMsg",
    "MissionTimeoutMsg",
    "MoonminingAutomaticFracture",
    "MoonminingExtractionCancelled",
    "MoonminingExtractionFinished",
    "MoonminingExtractionStarted",
    "MoonminingLaserFired",
    "MutualWarExpired",
    "MutualWarInviteAccepted",
    "MutualWarInviteRejected",
    "MutualWarInviteSent",
    "NPCStandingsGained",
    "NPCStandingsLost",
    "OfferToAllyRetracted",
    "OfferedSurrender",
    "OfferedToAlly",
    "OfficeLeaseCanceledInsufficientStandings",
    "OldLscMessages",
    "OperationFinished",
    "OrbitalAttacked",
    "OrbitalReinforced",
    "OwnershipTransferred",
    "RaffleCreated",
    "RaffleExpired",
    "RaffleFinished",
    "ReimbursementMsg",
    "ResearchMissionAvailableMsg",
    "RetractsWar",
    "SPAutoRedeemed",
    "SeasonalChallengeCompleted",
    "SkinSequencingCompleted",
    "SkyhookDeployed",
    "SkyhookDestroyed",
    "SkyhookLostShields",
    "SkyhookOnline",
    "SkyhookUnderAttack",
    "SovAllClaimAquiredMsg",
    "SovAllClaimLostMsg",
    "SovCommandNodeEventStarted",
    "SovCorpBillLateMsg",
    "SovCorpClaimFailMsg",
    "SovDisruptorMsg",
    "SovStationEnteredFreeport",
    "SovStructureDestroyed",
    "SovStructureReinforced",
    "SovStructureSelfDestructCancel",
    "SovStructureSelfDestructFinished",
    "SovStructureSelfDestructRequested",
    "SovereigntyIHDamageMsg",
    "SovereigntySBUDamageMsg",
    "SovereigntyTCUDamageMsg",
    "StationAggressionMsg1",
    "StationAggressionMsg2",
    "StationConquerMsg",
    "StationServiceDisabled",
    "StationServiceEnabled",
    "StationStateChangeMsg",
    "StoryLineMissionAvailableMsg",
    "StructureAnchoring",
    "StructureCourierContractChanged",
    "StructureDestroyed",
    "StructureFuelAlert",
    "StructureImpendingAbandonmentAssetsAtRisk",
    "StructureItemsDelivered",
    "StructureItemsMovedToSafety",
    "StructureLostArmor",
    "StructureLostShields",
    "StructureLowReagentsAlert",
    "StructureNoReagentsAlert",
    "StructureOnline",
    "StructurePaintPurchased",
    "StructureServicesOffline",
    "StructureUnanchoring",
    "StructureUnderAttack",
    "StructureWentHighPower",
    "StructureWentLowPower",
    "StructuresJobsCancelled",
    "StructuresJobsPaused",
    "StructuresReinforcementChanged",
    "TowerAlertMsg",
    "TowerResourceAlertMsg",
    "TransactionReversalMsg",
    "TutorialMsg",
    "WarAdopted ",
    "WarAllyInherited",
    "WarAllyOfferDeclinedMsg",
    "WarConcordInvalidates",
    "WarDeclared",
    "WarEndedHqSecurityDrop",
    "WarHQRemovedFromSpace",
    "WarInherited",
    "WarInvalid",
    "WarRetracted",
    "WarRetractedByConcord",
    "WarSurrenderDeclinedMsg",
    "WarSurrenderOfferMsg",
]


class GetCharactersCharacterIdNotificationsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdNotifications."""

    is_read: bool | msgspec.UnsetType = msgspec.UNSET
    notification_id: int
    sender_id: int
    sender_type: GetCharactersCharacterIdNotificationsResponseItemSenderTypeEnum
    text: str | msgspec.UnsetType = msgspec.UNSET
    timestamp: str
    type: GetCharactersCharacterIdNotificationsResponseItemTypeEnum


type GetCharactersCharacterIdNotificationsResponse = list[
    GetCharactersCharacterIdNotificationsResponseItem
]


class GetCharactersCharacterIdPortraitResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdPortrait."""

    px128x128: str | msgspec.UnsetType = msgspec.UNSET
    px256x256: str | msgspec.UnsetType = msgspec.UNSET
    px512x512: str | msgspec.UnsetType = msgspec.UNSET
    px64x64: str | msgspec.UnsetType = msgspec.UNSET


type GetCharactersCharacterIdRolesResponseRolesItemEnum = Literal[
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

type GetCharactersCharacterIdRolesResponseRolesAtBaseItemEnum = Literal[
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

type GetCharactersCharacterIdRolesResponseRolesAtHqItemEnum = Literal[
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

type GetCharactersCharacterIdRolesResponseRolesAtOtherItemEnum = Literal[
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


class GetCharactersCharacterIdRolesResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdRoles."""

    roles: (
        list[GetCharactersCharacterIdRolesResponseRolesItemEnum] | msgspec.UnsetType
    ) = msgspec.UNSET
    roles_at_base: (
        list[GetCharactersCharacterIdRolesResponseRolesAtBaseItemEnum]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    roles_at_hq: (
        list[GetCharactersCharacterIdRolesResponseRolesAtHqItemEnum] | msgspec.UnsetType
    ) = msgspec.UNSET
    roles_at_other: (
        list[GetCharactersCharacterIdRolesResponseRolesAtOtherItemEnum]
        | msgspec.UnsetType
    ) = msgspec.UNSET


type GetCharactersCharacterIdStandingsResponseItemFromTypeEnum = Literal[
    "agent", "npc_corp", "faction"
]


class GetCharactersCharacterIdStandingsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdStandings."""

    from_id: int
    from_type: GetCharactersCharacterIdStandingsResponseItemFromTypeEnum
    standing: float


type GetCharactersCharacterIdStandingsResponse = list[
    GetCharactersCharacterIdStandingsResponseItem
]


class GetCharactersCharacterIdTitlesResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdTitles."""

    name: str | msgspec.UnsetType = msgspec.UNSET
    title_id: int | msgspec.UnsetType = msgspec.UNSET


type GetCharactersCharacterIdTitlesResponse = list[
    GetCharactersCharacterIdTitlesResponseItem
]

type GetCharactersDetailResponseGenderEnum = Literal["male", "female"]


class GetCharactersDetailResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersDetail."""

    achievement_score: int
    alliance_id: int | msgspec.UnsetType = msgspec.UNSET
    birthday: str
    bloodline_id: int
    character_title_id: str | msgspec.UnsetType = msgspec.UNSET
    corporation_id: int
    corporation_title: str | msgspec.UnsetType = msgspec.UNSET
    description: str | msgspec.UnsetType = msgspec.UNSET
    faction_id: int | msgspec.UnsetType = msgspec.UNSET
    gender: GetCharactersDetailResponseGenderEnum
    name: str
    race_id: int
    security_status: float | msgspec.UnsetType = msgspec.UNSET


class PostCharactersAffiliationResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for PostCharactersAffiliation."""

    alliance_id: int | msgspec.UnsetType = msgspec.UNSET
    character_id: int
    corporation_id: int
    faction_id: int | msgspec.UnsetType = msgspec.UNSET


type PostCharactersAffiliationResponse = list[PostCharactersAffiliationResponseItem]

type PostCharactersCharacterIdCspaResponse = float

__all__ = [
    "GetCharactersCharacterIdAgentsResearchResponse",
    "GetCharactersCharacterIdAgentsResearchResponseItem",
    "GetCharactersCharacterIdBlueprintsResponse",
    "GetCharactersCharacterIdBlueprintsResponseItem",
    "GetCharactersCharacterIdBlueprintsResponseItemLocationFlagEnum",
    "GetCharactersCharacterIdCorporationhistoryResponse",
    "GetCharactersCharacterIdCorporationhistoryResponseItem",
    "GetCharactersCharacterIdFatigueResponse",
    "GetCharactersCharacterIdMedalsResponse",
    "GetCharactersCharacterIdMedalsResponseItem",
    "GetCharactersCharacterIdMedalsResponseItemGraphicsItem",
    "GetCharactersCharacterIdMedalsResponseItemStatusEnum",
    "GetCharactersCharacterIdNotificationsContactsResponse",
    "GetCharactersCharacterIdNotificationsContactsResponseItem",
    "GetCharactersCharacterIdNotificationsResponse",
    "GetCharactersCharacterIdNotificationsResponseItem",
    "GetCharactersCharacterIdNotificationsResponseItemSenderTypeEnum",
    "GetCharactersCharacterIdNotificationsResponseItemTypeEnum",
    "GetCharactersCharacterIdPortraitResponse",
    "GetCharactersCharacterIdRolesResponse",
    "GetCharactersCharacterIdRolesResponseRolesAtBaseItemEnum",
    "GetCharactersCharacterIdRolesResponseRolesAtHqItemEnum",
    "GetCharactersCharacterIdRolesResponseRolesAtOtherItemEnum",
    "GetCharactersCharacterIdRolesResponseRolesItemEnum",
    "GetCharactersCharacterIdStandingsResponse",
    "GetCharactersCharacterIdStandingsResponseItem",
    "GetCharactersCharacterIdStandingsResponseItemFromTypeEnum",
    "GetCharactersCharacterIdTitlesResponse",
    "GetCharactersCharacterIdTitlesResponseItem",
    "GetCharactersDetailResponse",
    "GetCharactersDetailResponseGenderEnum",
    "PostCharactersAffiliationResponse",
    "PostCharactersAffiliationResponseItem",
    "PostCharactersCharacterIdCspaResponse",
]
