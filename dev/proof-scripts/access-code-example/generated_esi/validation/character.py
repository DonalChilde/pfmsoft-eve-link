"""Generated response validators for the Character tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import character as _models_character


def validate_get_characters_character_id_agents_research(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_character.GetCharactersCharacterIdAgentsResearchResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdAgentsResearch.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_character.GetCharactersCharacterIdAgentsResearchResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdAgentsResearch",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "agent_id": {"format": "int64", "type": "integer"},
                        "points_per_day": {"format": "double", "type": "number"},
                        "remainder_points": {"format": "double", "type": "number"},
                        "skill_type_id": {"format": "int64", "type": "integer"},
                        "started_at": {"format": "date-time", "type": "string"},
                    },
                    "required": [
                        "agent_id",
                        "skill_type_id",
                        "started_at",
                        "points_per_day",
                        "remainder_points",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_character.GetCharactersCharacterIdAgentsResearchResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_blueprints(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_character.GetCharactersCharacterIdBlueprintsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdBlueprints.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_character.GetCharactersCharacterIdBlueprintsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdBlueprints",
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
                            ],
                            "type": "string",
                        },
                        "location_id": {
                            "description": "References a station, a ship or an item_id if this blueprint is located within a container. If the return value is an item_id, then the Character AssetList API must be queried to find the container using the given item_id to determine the correct location of the Blueprint.",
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
                type=_models_character.GetCharactersCharacterIdBlueprintsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_corporationhistory(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_character.GetCharactersCharacterIdCorporationhistoryResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdCorporationhistory.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_character.GetCharactersCharacterIdCorporationhistoryResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdCorporationhistory",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "corporation_id": {"format": "int64", "type": "integer"},
                        "is_deleted": {
                            "description": "True if the corporation has been deleted",
                            "type": "boolean",
                        },
                        "record_id": {
                            "description": "An incrementing ID that can be used to canonically establish order of records in cases where dates may be ambiguous",
                            "format": "int64",
                            "type": "integer",
                        },
                        "start_date": {"format": "date-time", "type": "string"},
                    },
                    "required": ["start_date", "corporation_id", "record_id"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_character.GetCharactersCharacterIdCorporationhistoryResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_fatigue(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_character.GetCharactersCharacterIdFatigueResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdFatigue.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_character.GetCharactersCharacterIdFatigueResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdFatigue",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "jump_fatigue_expire_date": {
                        "description": "Character's jump fatigue expiry",
                        "format": "date-time",
                        "type": "string",
                    },
                    "last_jump_date": {
                        "description": "Character's last jump activation",
                        "format": "date-time",
                        "type": "string",
                    },
                    "last_update_date": {
                        "description": "Character's last jump update",
                        "format": "date-time",
                        "type": "string",
                    },
                },
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_character.GetCharactersCharacterIdFatigueResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_medals(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_character.GetCharactersCharacterIdMedalsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdMedals.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_character.GetCharactersCharacterIdMedalsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdMedals",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "corporation_id": {"format": "int64", "type": "integer"},
                        "date": {"format": "date-time", "type": "string"},
                        "description": {"type": "string"},
                        "graphics": {
                            "items": {
                                "description": "graphic object",
                                "properties": {
                                    "color": {"format": "int64", "type": "integer"},
                                    "graphic": {"type": "string"},
                                    "layer": {"format": "int64", "type": "integer"},
                                    "part": {"format": "int64", "type": "integer"},
                                },
                                "required": ["part", "layer", "graphic"],
                                "type": "object",
                            },
                            "type": "array",
                        },
                        "issuer_id": {"format": "int64", "type": "integer"},
                        "medal_id": {"format": "int64", "type": "integer"},
                        "reason": {"type": "string"},
                        "status": {"enum": ["public", "private"], "type": "string"},
                        "title": {"type": "string"},
                    },
                    "required": [
                        "medal_id",
                        "title",
                        "description",
                        "corporation_id",
                        "issuer_id",
                        "date",
                        "reason",
                        "status",
                        "graphics",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_character.GetCharactersCharacterIdMedalsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_notifications_contacts(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_character.GetCharactersCharacterIdNotificationsContactsResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdNotificationsContacts.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_character.GetCharactersCharacterIdNotificationsContactsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdNotificationsContacts",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "message": {"type": "string"},
                        "notification_id": {"format": "int64", "type": "integer"},
                        "send_date": {"format": "date-time", "type": "string"},
                        "sender_character_id": {"format": "int64", "type": "integer"},
                        "standing_level": {
                            "description": "A number representing the standing level the receiver has been added at by the sender. The standing levels are as follows: -10 -> Terrible | -5 -> Bad |  0 -> Neutral |  5 -> Good |  10 -> Excellent",
                            "format": "double",
                            "type": "number",
                        },
                    },
                    "required": [
                        "notification_id",
                        "send_date",
                        "standing_level",
                        "message",
                        "sender_character_id",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_character.GetCharactersCharacterIdNotificationsContactsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_notifications(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_character.GetCharactersCharacterIdNotificationsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdNotifications.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_character.GetCharactersCharacterIdNotificationsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdNotifications",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "is_read": {"type": "boolean"},
                        "notification_id": {"format": "int64", "type": "integer"},
                        "sender_id": {"format": "int64", "type": "integer"},
                        "sender_type": {
                            "enum": [
                                "character",
                                "corporation",
                                "alliance",
                                "faction",
                                "other",
                            ],
                            "type": "string",
                        },
                        "text": {"type": "string"},
                        "timestamp": {"format": "date-time", "type": "string"},
                        "type": {
                            "enum": [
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
                            ],
                            "type": "string",
                        },
                    },
                    "required": [
                        "notification_id",
                        "type",
                        "sender_id",
                        "sender_type",
                        "timestamp",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_character.GetCharactersCharacterIdNotificationsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_portrait(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_character.GetCharactersCharacterIdPortraitResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdPortrait.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_character.GetCharactersCharacterIdPortraitResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdPortrait",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "px128x128": {"type": "string"},
                    "px256x256": {"type": "string"},
                    "px512x512": {"type": "string"},
                    "px64x64": {"type": "string"},
                },
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_character.GetCharactersCharacterIdPortraitResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_roles(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_character.GetCharactersCharacterIdRolesResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdRoles.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_character.GetCharactersCharacterIdRolesResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdRoles",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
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
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_character.GetCharactersCharacterIdRolesResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_standings(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_character.GetCharactersCharacterIdStandingsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdStandings.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_character.GetCharactersCharacterIdStandingsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdStandings",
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
                type=_models_character.GetCharactersCharacterIdStandingsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_titles(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_character.GetCharactersCharacterIdTitlesResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdTitles.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_character.GetCharactersCharacterIdTitlesResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdTitles",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "name": {"type": "string"},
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
                type=_models_character.GetCharactersCharacterIdTitlesResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_detail(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_character.GetCharactersDetailResponse] | ValidationFailure
):
    """Validate successful responses for GetCharactersDetail.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_character.GetCharactersDetailResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersDetail",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "achievement_score": {
                        "description": "Character's achievement score",
                        "examples": [1234],
                        "format": "int64",
                        "type": "integer",
                    },
                    "alliance_id": {
                        "examples": [99000001],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "birthday": {
                        "description": "Character's creation date",
                        "format": "date-time",
                        "type": "string",
                    },
                    "bloodline_id": {
                        "examples": [1],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "character_title_id": {
                        "examples": ["3868eaed-8278-4cb7-9709-7d7de9c20dc7"],
                        "format": "uuid",
                        "type": "string",
                        "x-common-model": "true",
                    },
                    "corporation_id": {
                        "examples": [98777771],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "corporation_title": {
                        "description": "Character's corporation title",
                        "type": "string",
                    },
                    "description": {
                        "description": "Character's description (biography)",
                        "type": "string",
                    },
                    "faction_id": {
                        "examples": [500002],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "gender": {
                        "description": "Character's gender",
                        "enum": ["male", "female"],
                        "type": "string",
                        "x-enum-descriptions": ["Male", "Female"],
                    },
                    "name": {"description": "Character's name", "type": "string"},
                    "race_id": {
                        "examples": [1],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "security_status": {
                        "description": "Character's security status",
                        "examples": [5],
                        "format": "double",
                        "type": "number",
                    },
                },
                "required": [
                    "birthday",
                    "bloodline_id",
                    "corporation_id",
                    "gender",
                    "name",
                    "race_id",
                    "achievement_score",
                ],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_character.GetCharactersDetailResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_post_characters_affiliation(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_character.PostCharactersAffiliationResponse]
    | ValidationFailure
):
    """Validate successful responses for PostCharactersAffiliation.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_character.PostCharactersAffiliationResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PostCharactersAffiliation",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "alliance_id": {
                            "description": "The character's alliance ID, if their corporation is in an alliance",
                            "format": "int64",
                            "type": "integer",
                        },
                        "character_id": {
                            "description": "The character's ID",
                            "format": "int64",
                            "type": "integer",
                        },
                        "corporation_id": {
                            "description": "The character's corporation ID",
                            "format": "int64",
                            "type": "integer",
                        },
                        "faction_id": {
                            "description": "The character's faction ID, if their corporation is in a faction",
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": ["character_id", "corporation_id"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_character.PostCharactersAffiliationResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_post_characters_character_id_cspa(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_character.PostCharactersCharacterIdCspaResponse]
    | ValidationFailure
):
    """Validate successful responses for PostCharactersCharacterIdCspa.

    Success response shapes:
    - 201: JSON number - Created
    """
    result: (
        ValidatedSuccess[_models_character.PostCharactersCharacterIdCspaResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PostCharactersCharacterIdCspa",
        compatibility_date="2026-11-19",
        response_schemas={
            201: {
                "description": "201 created number",
                "format": "double",
                "type": "number",
            }
        },
        decoders={
            201: lambda value: msgspec.convert(
                value,
                type=_models_character.PostCharactersCharacterIdCspaResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_characters_character_id_agents_research",
    "validate_get_characters_character_id_blueprints",
    "validate_get_characters_character_id_corporationhistory",
    "validate_get_characters_character_id_fatigue",
    "validate_get_characters_character_id_medals",
    "validate_get_characters_character_id_notifications",
    "validate_get_characters_character_id_notifications_contacts",
    "validate_get_characters_character_id_portrait",
    "validate_get_characters_character_id_roles",
    "validate_get_characters_character_id_standings",
    "validate_get_characters_character_id_titles",
    "validate_get_characters_detail",
    "validate_post_characters_affiliation",
    "validate_post_characters_character_id_cspa",
]
