"""Generated response validators for the Wallet tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import wallet as _models_wallet


def validate_get_characters_character_id_wallet_journal(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_wallet.GetCharactersCharacterIdWalletJournalResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdWalletJournal.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_wallet.GetCharactersCharacterIdWalletJournalResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdWalletJournal",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "description": "Wallet journal entries",
                "items": {
                    "properties": {
                        "amount": {
                            "description": "The amount of ISK given or taken from the wallet as a result of the given transaction. Positive when ISK is deposited into the wallet and negative when ISK is withdrawn",
                            "format": "double",
                            "type": "number",
                        },
                        "balance": {
                            "description": "Wallet balance after transaction occurred",
                            "format": "double",
                            "type": "number",
                        },
                        "context_id": {
                            "description": "An ID that gives extra context to the particular transaction. Because of legacy reasons the context is completely different per ref_type and means different things. It is also possible to not have a context_id",
                            "format": "int64",
                            "type": "integer",
                        },
                        "context_id_type": {
                            "description": "The type of the given context_id if present",
                            "enum": [
                                "structure_id",
                                "station_id",
                                "market_transaction_id",
                                "character_id",
                                "corporation_id",
                                "alliance_id",
                                "eve_system",
                                "industry_job_id",
                                "contract_id",
                                "planet_id",
                                "system_id",
                                "type_id",
                            ],
                            "type": "string",
                        },
                        "date": {
                            "description": "Date and time of transaction",
                            "format": "date-time",
                            "type": "string",
                        },
                        "description": {
                            "description": "The reason for the transaction, mirrors what is seen in the client",
                            "type": "string",
                        },
                        "first_party_id": {
                            "description": "The id of the first party involved in the transaction. This attribute has no consistency and is different or non existant for particular ref_types. The description attribute will help make sense of what this attribute means. For more info about the given ID it can be dropped into the /universe/names/ ESI route to determine its type and name",
                            "format": "int64",
                            "type": "integer",
                        },
                        "id": {
                            "description": "Unique journal reference ID",
                            "format": "int64",
                            "type": "integer",
                        },
                        "reason": {
                            "description": "The user stated reason for the transaction. Only applies to some ref_types",
                            "type": "string",
                        },
                        "ref_type": {
                            "description": '"The transaction type for the given. transaction. Different transaction types will populate different attributes."',
                            "enum": [
                                "acceleration_gate_fee",
                                "achievement_category_milestone_reward",
                                "achievement_milestone_reward",
                                "advertisement_listing_fee",
                                "agent_donation",
                                "agent_location_services",
                                "agent_miscellaneous",
                                "agent_mission_collateral_paid",
                                "agent_mission_collateral_refunded",
                                "agent_mission_reward",
                                "agent_mission_reward_corporation_tax",
                                "agent_mission_security_tax",
                                "agent_mission_time_bonus_reward",
                                "agent_mission_time_bonus_reward_corporation_tax",
                                "agent_security_services",
                                "agent_services_rendered",
                                "agents_preward",
                                "air_career_program_reward",
                                "alliance_maintainance_fee",
                                "alliance_registration_fee",
                                "allignment_based_gate_toll",
                                "asset_safety_recovery_tax",
                                "bounty",
                                "bounty_prize",
                                "bounty_prize_corporation_tax",
                                "bounty_prizes",
                                "bounty_reimbursement",
                                "bounty_surcharge",
                                "brokers_fee",
                                "campaign_objective_isk_reward",
                                "campaign_objective_isk_reward_tax",
                                "clone_activation",
                                "clone_transfer",
                                "contraband_fine",
                                "contract_auction_bid",
                                "contract_auction_bid_corp",
                                "contract_auction_bid_refund",
                                "contract_auction_sold",
                                "contract_brokers_fee",
                                "contract_brokers_fee_corp",
                                "contract_collateral",
                                "contract_collateral_deposited_corp",
                                "contract_collateral_payout",
                                "contract_collateral_refund",
                                "contract_deposit",
                                "contract_deposit_corp",
                                "contract_deposit_refund",
                                "contract_deposit_sales_tax",
                                "contract_price",
                                "contract_price_payment_corp",
                                "contract_reversal",
                                "contract_reward",
                                "contract_reward_deposited",
                                "contract_reward_deposited_corp",
                                "contract_reward_refund",
                                "contract_sales_tax",
                                "copying",
                                "corporate_reward_payout",
                                "corporate_reward_tax",
                                "corporation_account_withdrawal",
                                "corporation_bulk_payment",
                                "corporation_dividend_payment",
                                "corporation_liquidation",
                                "corporation_logo_change_cost",
                                "corporation_payment",
                                "corporation_registration_fee",
                                "cosmetic_market_component_item_purchase",
                                "cosmetic_market_skin_purchase",
                                "cosmetic_market_skin_sale",
                                "cosmetic_market_skin_sale_broker_fee",
                                "cosmetic_market_skin_sale_tax",
                                "cosmetic_market_skin_transaction",
                                "courier_mission_escrow",
                                "cspa",
                                "cspaofflinerefund",
                                "daily_challenge_reward",
                                "daily_goal_payouts",
                                "daily_goal_payouts_tax",
                                "datacore_fee",
                                "dna_modification_fee",
                                "docking_fee",
                                "duel_wager_escrow",
                                "duel_wager_payment",
                                "duel_wager_refund",
                                "ess_escrow_transfer",
                                "external_trade_delivery",
                                "external_trade_freeze",
                                "external_trade_thaw",
                                "factory_slot_rental_fee",
                                "flux_payout",
                                "flux_tax",
                                "flux_ticket_repayment",
                                "flux_ticket_sale",
                                "freelance_jobs_broadcasting_fee",
                                "freelance_jobs_duration_fee",
                                "freelance_jobs_escrow_refund",
                                "freelance_jobs_reward",
                                "freelance_jobs_reward_corporation_tax",
                                "freelance_jobs_reward_escrow",
                                "gm_cash_transfer",
                                "gm_plex_fee_refund",
                                "industry_job_tax",
                                "industry_security_tax",
                                "infrastructure_hub_maintenance",
                                "inheritance",
                                "insurance",
                                "insurgency_corruption_contribution_reward",
                                "insurgency_suppression_contribution_reward",
                                "item_trader_payment",
                                "jump_clone_activation_fee",
                                "jump_clone_installation_fee",
                                "kill_right_fee",
                                "lp_store",
                                "manufacturing",
                                "market_escrow",
                                "market_fine_paid",
                                "market_provider_tax",
                                "market_security_tax",
                                "market_transaction",
                                "medal_creation",
                                "medal_issued",
                                "milestone_reward_payment",
                                "mission_completion",
                                "mission_cost",
                                "mission_expiration",
                                "mission_reward",
                                "npc_bounty_security_tax",
                                "office_rental_fee",
                                "operation_bonus",
                                "opportunity_reward",
                                "planetary_construction",
                                "planetary_export_tax",
                                "planetary_import_tax",
                                "player_donation",
                                "player_trading",
                                "project_discovery_reward",
                                "project_discovery_tax",
                                "project_payouts",
                                "reaction",
                                "redeemed_isk_token",
                                "release_of_impounded_property",
                                "repair_bill",
                                "reprocessing_tax",
                                "researching_material_productivity",
                                "researching_technology",
                                "researching_time_productivity",
                                "resource_wars_reward",
                                "reverse_engineering",
                                "season_challenge_reward",
                                "security_processing_fee",
                                "shares",
                                "skill_purchase",
                                "skyhook_claim_fee",
                                "sovereignity_bill",
                                "store_purchase",
                                "store_purchase_refund",
                                "structure_gate_jump",
                                "transaction_tax",
                                "under_construction",
                                "upkeep_adjustment_fee",
                                "war_ally_contract",
                                "war_fee",
                                "war_fee_surrender",
                            ],
                            "type": "string",
                        },
                        "second_party_id": {
                            "description": "The id of the second party involved in the transaction. This attribute has no consistency and is different or non existant for particular ref_types. The description attribute will help make sense of what this attribute means. For more info about the given ID it can be dropped into the /universe/names/ ESI route to determine its type and name",
                            "format": "int64",
                            "type": "integer",
                        },
                        "tax": {
                            "description": "Tax amount received. Only applies to tax related transactions",
                            "format": "double",
                            "type": "number",
                        },
                        "tax_receiver_id": {
                            "description": "The corporation ID receiving any tax paid. Only applies to tax related transactions",
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": ["date", "id", "ref_type", "description"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_wallet.GetCharactersCharacterIdWalletJournalResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_wallet(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_wallet.GetCharactersCharacterIdWalletResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdWallet.

    Success response shapes:
    - 200: JSON number - OK
    """
    result: (
        ValidatedSuccess[_models_wallet.GetCharactersCharacterIdWalletResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdWallet",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {"description": "Wallet balance", "format": "double", "type": "number"}
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_wallet.GetCharactersCharacterIdWalletResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_wallet_transactions(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_wallet.GetCharactersCharacterIdWalletTransactionsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdWalletTransactions.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_wallet.GetCharactersCharacterIdWalletTransactionsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdWalletTransactions",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "description": "Wallet transactions",
                "items": {
                    "description": "wallet transaction",
                    "properties": {
                        "client_id": {"format": "int64", "type": "integer"},
                        "date": {
                            "description": "Date and time of transaction",
                            "format": "date-time",
                            "type": "string",
                        },
                        "is_buy": {"type": "boolean"},
                        "is_personal": {"type": "boolean"},
                        "journal_ref_id": {"format": "int64", "type": "integer"},
                        "location_id": {"format": "int64", "type": "integer"},
                        "quantity": {"format": "int64", "type": "integer"},
                        "transaction_id": {
                            "description": "Unique transaction ID",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type_id": {"format": "int64", "type": "integer"},
                        "unit_price": {
                            "description": "Amount paid per unit",
                            "format": "double",
                            "type": "number",
                        },
                    },
                    "required": [
                        "transaction_id",
                        "date",
                        "location_id",
                        "type_id",
                        "unit_price",
                        "quantity",
                        "client_id",
                        "is_buy",
                        "is_personal",
                        "journal_ref_id",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_wallet.GetCharactersCharacterIdWalletTransactionsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_wallets_division_journal(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_wallet.GetCorporationsCorporationIdWalletsDivisionJournalResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdWalletsDivisionJournal.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_wallet.GetCorporationsCorporationIdWalletsDivisionJournalResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdWalletsDivisionJournal",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "description": "Journal entries",
                "items": {
                    "properties": {
                        "amount": {
                            "description": "The amount of ISK given or taken from the wallet as a result of the given transaction. Positive when ISK is deposited into the wallet and negative when ISK is withdrawn",
                            "format": "double",
                            "type": "number",
                        },
                        "balance": {
                            "description": "Wallet balance after transaction occurred",
                            "format": "double",
                            "type": "number",
                        },
                        "context_id": {
                            "description": "An ID that gives extra context to the particular transaction. Because of legacy reasons the context is completely different per ref_type and means different things. It is also possible to not have a context_id",
                            "format": "int64",
                            "type": "integer",
                        },
                        "context_id_type": {
                            "description": "The type of the given context_id if present",
                            "enum": [
                                "structure_id",
                                "station_id",
                                "market_transaction_id",
                                "character_id",
                                "corporation_id",
                                "alliance_id",
                                "eve_system",
                                "industry_job_id",
                                "contract_id",
                                "planet_id",
                                "system_id",
                                "type_id",
                            ],
                            "type": "string",
                        },
                        "date": {
                            "description": "Date and time of transaction",
                            "format": "date-time",
                            "type": "string",
                        },
                        "description": {
                            "description": "The reason for the transaction, mirrors what is seen in the client",
                            "type": "string",
                        },
                        "first_party_id": {
                            "description": "The id of the first party involved in the transaction. This attribute has no consistency and is different or non existant for particular ref_types. The description attribute will help make sense of what this attribute means. For more info about the given ID it can be dropped into the /universe/names/ ESI route to determine its type and name",
                            "format": "int64",
                            "type": "integer",
                        },
                        "id": {
                            "description": "Unique journal reference ID",
                            "format": "int64",
                            "type": "integer",
                        },
                        "reason": {
                            "description": "The user stated reason for the transaction. Only applies to some ref_types",
                            "type": "string",
                        },
                        "ref_type": {
                            "description": '"The transaction type for the given. transaction. Different transaction types will populate different attributes. Note: If you have an existing XML API application that is using ref_types, you will need to know which string ESI ref_type maps to which integer. You can look at the following file to see string->int mappings: https://github.com/ccpgames/eve-glue/blob/master/eve_glue/wallet_journal_ref.py"',
                            "enum": [
                                "acceleration_gate_fee",
                                "achievement_category_milestone_reward",
                                "achievement_milestone_reward",
                                "advertisement_listing_fee",
                                "agent_donation",
                                "agent_location_services",
                                "agent_miscellaneous",
                                "agent_mission_collateral_paid",
                                "agent_mission_collateral_refunded",
                                "agent_mission_reward",
                                "agent_mission_reward_corporation_tax",
                                "agent_mission_security_tax",
                                "agent_mission_time_bonus_reward",
                                "agent_mission_time_bonus_reward_corporation_tax",
                                "agent_security_services",
                                "agent_services_rendered",
                                "agents_preward",
                                "air_career_program_reward",
                                "alliance_maintainance_fee",
                                "alliance_registration_fee",
                                "allignment_based_gate_toll",
                                "asset_safety_recovery_tax",
                                "bounty",
                                "bounty_prize",
                                "bounty_prize_corporation_tax",
                                "bounty_prizes",
                                "bounty_reimbursement",
                                "bounty_surcharge",
                                "brokers_fee",
                                "campaign_objective_isk_reward",
                                "campaign_objective_isk_reward_tax",
                                "clone_activation",
                                "clone_transfer",
                                "contraband_fine",
                                "contract_auction_bid",
                                "contract_auction_bid_corp",
                                "contract_auction_bid_refund",
                                "contract_auction_sold",
                                "contract_brokers_fee",
                                "contract_brokers_fee_corp",
                                "contract_collateral",
                                "contract_collateral_deposited_corp",
                                "contract_collateral_payout",
                                "contract_collateral_refund",
                                "contract_deposit",
                                "contract_deposit_corp",
                                "contract_deposit_refund",
                                "contract_deposit_sales_tax",
                                "contract_price",
                                "contract_price_payment_corp",
                                "contract_reversal",
                                "contract_reward",
                                "contract_reward_deposited",
                                "contract_reward_deposited_corp",
                                "contract_reward_refund",
                                "contract_sales_tax",
                                "copying",
                                "corporate_reward_payout",
                                "corporate_reward_tax",
                                "corporation_account_withdrawal",
                                "corporation_bulk_payment",
                                "corporation_dividend_payment",
                                "corporation_liquidation",
                                "corporation_logo_change_cost",
                                "corporation_payment",
                                "corporation_registration_fee",
                                "cosmetic_market_component_item_purchase",
                                "cosmetic_market_skin_purchase",
                                "cosmetic_market_skin_sale",
                                "cosmetic_market_skin_sale_broker_fee",
                                "cosmetic_market_skin_sale_tax",
                                "cosmetic_market_skin_transaction",
                                "courier_mission_escrow",
                                "cspa",
                                "cspaofflinerefund",
                                "daily_challenge_reward",
                                "daily_goal_payouts",
                                "daily_goal_payouts_tax",
                                "datacore_fee",
                                "dna_modification_fee",
                                "docking_fee",
                                "duel_wager_escrow",
                                "duel_wager_payment",
                                "duel_wager_refund",
                                "ess_escrow_transfer",
                                "external_trade_delivery",
                                "external_trade_freeze",
                                "external_trade_thaw",
                                "factory_slot_rental_fee",
                                "flux_payout",
                                "flux_tax",
                                "flux_ticket_repayment",
                                "flux_ticket_sale",
                                "freelance_jobs_broadcasting_fee",
                                "freelance_jobs_duration_fee",
                                "freelance_jobs_escrow_refund",
                                "freelance_jobs_reward",
                                "freelance_jobs_reward_corporation_tax",
                                "freelance_jobs_reward_escrow",
                                "gm_cash_transfer",
                                "gm_plex_fee_refund",
                                "industry_job_tax",
                                "industry_security_tax",
                                "infrastructure_hub_maintenance",
                                "inheritance",
                                "insurance",
                                "insurgency_corruption_contribution_reward",
                                "insurgency_suppression_contribution_reward",
                                "item_trader_payment",
                                "jump_clone_activation_fee",
                                "jump_clone_installation_fee",
                                "kill_right_fee",
                                "lp_store",
                                "manufacturing",
                                "market_escrow",
                                "market_fine_paid",
                                "market_provider_tax",
                                "market_security_tax",
                                "market_transaction",
                                "medal_creation",
                                "medal_issued",
                                "milestone_reward_payment",
                                "mission_completion",
                                "mission_cost",
                                "mission_expiration",
                                "mission_reward",
                                "npc_bounty_security_tax",
                                "office_rental_fee",
                                "operation_bonus",
                                "opportunity_reward",
                                "planetary_construction",
                                "planetary_export_tax",
                                "planetary_import_tax",
                                "player_donation",
                                "player_trading",
                                "project_discovery_reward",
                                "project_discovery_tax",
                                "project_payouts",
                                "reaction",
                                "redeemed_isk_token",
                                "release_of_impounded_property",
                                "repair_bill",
                                "reprocessing_tax",
                                "researching_material_productivity",
                                "researching_technology",
                                "researching_time_productivity",
                                "resource_wars_reward",
                                "reverse_engineering",
                                "season_challenge_reward",
                                "security_processing_fee",
                                "shares",
                                "skill_purchase",
                                "skyhook_claim_fee",
                                "sovereignity_bill",
                                "store_purchase",
                                "store_purchase_refund",
                                "structure_gate_jump",
                                "transaction_tax",
                                "under_construction",
                                "upkeep_adjustment_fee",
                                "war_ally_contract",
                                "war_fee",
                                "war_fee_surrender",
                            ],
                            "type": "string",
                        },
                        "second_party_id": {
                            "description": "The id of the second party involved in the transaction. This attribute has no consistency and is different or non existant for particular ref_types. The description attribute will help make sense of what this attribute means. For more info about the given ID it can be dropped into the /universe/names/ ESI route to determine its type and name",
                            "format": "int64",
                            "type": "integer",
                        },
                        "tax": {
                            "description": "Tax amount received. Only applies to tax related transactions",
                            "format": "double",
                            "type": "number",
                        },
                        "tax_receiver_id": {
                            "description": "The corporation ID receiving any tax paid. Only applies to tax related transactions",
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": ["date", "id", "ref_type", "description"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_wallet.GetCorporationsCorporationIdWalletsDivisionJournalResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_wallets_division_transactions(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_wallet.GetCorporationsCorporationIdWalletsDivisionTransactionsResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdWalletsDivisionTransactions.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_wallet.GetCorporationsCorporationIdWalletsDivisionTransactionsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdWalletsDivisionTransactions",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "description": "Wallet transactions",
                "items": {
                    "description": "wallet transaction",
                    "properties": {
                        "client_id": {"format": "int64", "type": "integer"},
                        "date": {
                            "description": "Date and time of transaction",
                            "format": "date-time",
                            "type": "string",
                        },
                        "is_buy": {"type": "boolean"},
                        "journal_ref_id": {
                            "description": "-1 if there is no corresponding wallet journal entry",
                            "format": "int64",
                            "type": "integer",
                        },
                        "location_id": {"format": "int64", "type": "integer"},
                        "quantity": {"format": "int64", "type": "integer"},
                        "transaction_id": {
                            "description": "Unique transaction ID",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type_id": {"format": "int64", "type": "integer"},
                        "unit_price": {
                            "description": "Amount paid per unit",
                            "format": "double",
                            "type": "number",
                        },
                    },
                    "required": [
                        "transaction_id",
                        "date",
                        "location_id",
                        "type_id",
                        "unit_price",
                        "quantity",
                        "client_id",
                        "is_buy",
                        "journal_ref_id",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_wallet.GetCorporationsCorporationIdWalletsDivisionTransactionsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_wallets(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_wallet.GetCorporationsCorporationIdWalletsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdWallets.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_wallet.GetCorporationsCorporationIdWalletsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdWallets",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "balance": {"format": "double", "type": "number"},
                        "division": {"format": "int64", "type": "integer"},
                    },
                    "required": ["division", "balance"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_wallet.GetCorporationsCorporationIdWalletsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_characters_character_id_wallet",
    "validate_get_characters_character_id_wallet_journal",
    "validate_get_characters_character_id_wallet_transactions",
    "validate_get_corporations_corporation_id_wallets",
    "validate_get_corporations_corporation_id_wallets_division_journal",
    "validate_get_corporations_corporation_id_wallets_division_transactions",
]
