"""Generated response validators for the Faction Warfare tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import faction_warfare as _models_faction_warfare


def validate_get_characters_character_id_fw_stats(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_faction_warfare.GetCharactersCharacterIdFwStatsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdFwStats.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_faction_warfare.GetCharactersCharacterIdFwStatsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdFwStats",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "current_rank": {
                        "description": "The given character's current faction rank",
                        "format": "int64",
                        "type": "integer",
                    },
                    "enlisted_on": {
                        "description": "The enlistment date of the given character into faction warfare. Will not be included if character is not enlisted in faction warfare",
                        "format": "date-time",
                        "type": "string",
                    },
                    "faction_id": {
                        "description": "The faction the given character is enlisted to fight for. Will not be included if character is not enlisted in faction warfare",
                        "format": "int64",
                        "type": "integer",
                    },
                    "highest_rank": {
                        "description": "The given character's highest faction rank achieved",
                        "format": "int64",
                        "type": "integer",
                    },
                    "kills": {
                        "description": "Summary of kills done by the given character against enemy factions",
                        "properties": {
                            "last_week": {
                                "description": "Last week's total number of kills by a given character against enemy factions",
                                "format": "int64",
                                "type": "integer",
                            },
                            "total": {
                                "description": "Total number of kills by a given character against enemy factions since the character enlisted",
                                "format": "int64",
                                "type": "integer",
                            },
                            "yesterday": {
                                "description": "Yesterday's total number of kills by a given character against enemy factions",
                                "format": "int64",
                                "type": "integer",
                            },
                        },
                        "required": ["yesterday", "last_week", "total"],
                        "type": "object",
                    },
                    "victory_points": {
                        "description": "Summary of victory points gained by the given character for the enlisted faction",
                        "properties": {
                            "last_week": {
                                "description": "Last week's victory points gained by the given character",
                                "format": "int64",
                                "type": "integer",
                            },
                            "total": {
                                "description": "Total victory points gained since the given character enlisted",
                                "format": "int64",
                                "type": "integer",
                            },
                            "yesterday": {
                                "description": "Yesterday's victory points gained by the given character",
                                "format": "int64",
                                "type": "integer",
                            },
                        },
                        "required": ["yesterday", "last_week", "total"],
                        "type": "object",
                    },
                },
                "required": ["kills", "victory_points"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_faction_warfare.GetCharactersCharacterIdFwStatsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_fw_stats(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_faction_warfare.GetCorporationsCorporationIdFwStatsResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdFwStats.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_faction_warfare.GetCorporationsCorporationIdFwStatsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdFwStats",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "enlisted_on": {
                        "description": "The enlistment date of the given corporation into faction warfare. Will not be included if corporation is not enlisted in faction warfare",
                        "format": "date-time",
                        "type": "string",
                    },
                    "faction_id": {
                        "description": "The faction the given corporation is enlisted to fight for. Will not be included if corporation is not enlisted in faction warfare",
                        "format": "int64",
                        "type": "integer",
                    },
                    "kills": {
                        "description": "Summary of kills done by the given corporation against enemy factions",
                        "properties": {
                            "last_week": {
                                "description": "Last week's total number of kills by members of the given corporation against enemy factions",
                                "format": "int64",
                                "type": "integer",
                            },
                            "total": {
                                "description": "Total number of kills by members of the given corporation against enemy factions since the corporation enlisted",
                                "format": "int64",
                                "type": "integer",
                            },
                            "yesterday": {
                                "description": "Yesterday's total number of kills by members of the given corporation against enemy factions",
                                "format": "int64",
                                "type": "integer",
                            },
                        },
                        "required": ["yesterday", "last_week", "total"],
                        "type": "object",
                    },
                    "pilots": {
                        "description": "How many pilots the enlisted corporation has. Will not be included if corporation is not enlisted in faction warfare",
                        "format": "int64",
                        "type": "integer",
                    },
                    "victory_points": {
                        "description": "Summary of victory points gained by the given corporation for the enlisted faction",
                        "properties": {
                            "last_week": {
                                "description": "Last week's victory points gained by members of the given corporation",
                                "format": "int64",
                                "type": "integer",
                            },
                            "total": {
                                "description": "Total victory points gained since the given corporation enlisted",
                                "format": "int64",
                                "type": "integer",
                            },
                            "yesterday": {
                                "description": "Yesterday's victory points gained by members of the given corporation",
                                "format": "int64",
                                "type": "integer",
                            },
                        },
                        "required": ["yesterday", "last_week", "total"],
                        "type": "object",
                    },
                },
                "required": ["kills", "victory_points"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_faction_warfare.GetCorporationsCorporationIdFwStatsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_fw_leaderboards_characters(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_faction_warfare.GetFwLeaderboardsCharactersResponse]
    | ValidationFailure
):
    """Validate successful responses for GetFwLeaderboardsCharacters.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_faction_warfare.GetFwLeaderboardsCharactersResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetFwLeaderboardsCharacters",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "kills": {
                        "description": "Top 100 rankings of pilots by number of kills from yesterday, last week and in total",
                        "properties": {
                            "active_total": {
                                "description": 'Top 100 ranking of pilots active in faction warfare by total kills. A pilot is considered "active" if they have participated in faction warfare in the past 14 days',
                                "items": {
                                    "description": "active_total object",
                                    "properties": {
                                        "amount": {
                                            "description": "Amount of kills",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "character_id": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "type": "object",
                                },
                                "type": "array",
                            },
                            "last_week": {
                                "description": "Top 100 ranking of pilots by kills in the past week",
                                "items": {
                                    "description": "last_week object",
                                    "properties": {
                                        "amount": {
                                            "description": "Amount of kills",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "character_id": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "type": "object",
                                },
                                "type": "array",
                            },
                            "yesterday": {
                                "description": "Top 100 ranking of pilots by kills in the past day",
                                "items": {
                                    "description": "yesterday object",
                                    "properties": {
                                        "amount": {
                                            "description": "Amount of kills",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "character_id": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "type": "object",
                                },
                                "type": "array",
                            },
                        },
                        "required": ["yesterday", "last_week", "active_total"],
                        "type": "object",
                    },
                    "victory_points": {
                        "description": "Top 100 rankings of pilots by victory points from yesterday, last week and in total",
                        "properties": {
                            "active_total": {
                                "description": 'Top 100 ranking of pilots active in faction warfare by total victory points. A pilot is considered "active" if they have participated in faction warfare in the past 14 days',
                                "items": {
                                    "description": "active_total object",
                                    "properties": {
                                        "amount": {
                                            "description": "Amount of victory points",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "character_id": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "type": "object",
                                },
                                "type": "array",
                            },
                            "last_week": {
                                "description": "Top 100 ranking of pilots by victory points in the past week",
                                "items": {
                                    "description": "last_week object",
                                    "properties": {
                                        "amount": {
                                            "description": "Amount of victory points",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "character_id": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "type": "object",
                                },
                                "type": "array",
                            },
                            "yesterday": {
                                "description": "Top 100 ranking of pilots by victory points in the past day",
                                "items": {
                                    "description": "yesterday object",
                                    "properties": {
                                        "amount": {
                                            "description": "Amount of victory points",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "character_id": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "type": "object",
                                },
                                "type": "array",
                            },
                        },
                        "required": ["yesterday", "last_week", "active_total"],
                        "type": "object",
                    },
                },
                "required": ["kills", "victory_points"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_faction_warfare.GetFwLeaderboardsCharactersResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_fw_leaderboards_corporations(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_faction_warfare.GetFwLeaderboardsCorporationsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetFwLeaderboardsCorporations.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_faction_warfare.GetFwLeaderboardsCorporationsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetFwLeaderboardsCorporations",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "kills": {
                        "description": "Top 10 rankings of corporations by number of kills from yesterday, last week and in total",
                        "properties": {
                            "active_total": {
                                "description": 'Top 10 ranking of corporations active in faction warfare by total kills. A corporation is considered "active" if they have participated in faction warfare in the past 14 days',
                                "items": {
                                    "description": "active_total object",
                                    "properties": {
                                        "amount": {
                                            "description": "Amount of kills",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "corporation_id": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "type": "object",
                                },
                                "type": "array",
                            },
                            "last_week": {
                                "description": "Top 10 ranking of corporations by kills in the past week",
                                "items": {
                                    "description": "last_week object",
                                    "properties": {
                                        "amount": {
                                            "description": "Amount of kills",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "corporation_id": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "type": "object",
                                },
                                "type": "array",
                            },
                            "yesterday": {
                                "description": "Top 10 ranking of corporations by kills in the past day",
                                "items": {
                                    "description": "yesterday object",
                                    "properties": {
                                        "amount": {
                                            "description": "Amount of kills",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "corporation_id": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "type": "object",
                                },
                                "type": "array",
                            },
                        },
                        "required": ["yesterday", "last_week", "active_total"],
                        "type": "object",
                    },
                    "victory_points": {
                        "description": "Top 10 rankings of corporations by victory points from yesterday, last week and in total",
                        "properties": {
                            "active_total": {
                                "description": 'Top 10 ranking of corporations active in faction warfare by total victory points. A corporation is considered "active" if they have participated in faction warfare in the past 14 days',
                                "items": {
                                    "description": "active_total object",
                                    "properties": {
                                        "amount": {
                                            "description": "Amount of victory points",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "corporation_id": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "type": "object",
                                },
                                "type": "array",
                            },
                            "last_week": {
                                "description": "Top 10 ranking of corporations by victory points in the past week",
                                "items": {
                                    "description": "last_week object",
                                    "properties": {
                                        "amount": {
                                            "description": "Amount of victory points",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "corporation_id": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "type": "object",
                                },
                                "type": "array",
                            },
                            "yesterday": {
                                "description": "Top 10 ranking of corporations by victory points in the past day",
                                "items": {
                                    "description": "yesterday object",
                                    "properties": {
                                        "amount": {
                                            "description": "Amount of victory points",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "corporation_id": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "type": "object",
                                },
                                "type": "array",
                            },
                        },
                        "required": ["yesterday", "last_week", "active_total"],
                        "type": "object",
                    },
                },
                "required": ["kills", "victory_points"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_faction_warfare.GetFwLeaderboardsCorporationsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_fw_leaderboards(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_faction_warfare.GetFwLeaderboardsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetFwLeaderboards.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_faction_warfare.GetFwLeaderboardsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetFwLeaderboards",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "kills": {
                        "description": "Top 4 rankings of factions by number of kills from yesterday, last week and in total",
                        "properties": {
                            "active_total": {
                                "description": 'Top 4 ranking of factions active in faction warfare by total kills. A faction is considered "active" if they have participated in faction warfare in the past 14 days',
                                "items": {
                                    "description": "active_total object",
                                    "properties": {
                                        "amount": {
                                            "description": "Amount of kills",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "faction_id": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "type": "object",
                                },
                                "type": "array",
                            },
                            "last_week": {
                                "description": "Top 4 ranking of factions by kills in the past week",
                                "items": {
                                    "description": "last_week object",
                                    "properties": {
                                        "amount": {
                                            "description": "Amount of kills",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "faction_id": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "type": "object",
                                },
                                "type": "array",
                            },
                            "yesterday": {
                                "description": "Top 4 ranking of factions by kills in the past day",
                                "items": {
                                    "description": "yesterday object",
                                    "properties": {
                                        "amount": {
                                            "description": "Amount of kills",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "faction_id": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "type": "object",
                                },
                                "type": "array",
                            },
                        },
                        "required": ["yesterday", "last_week", "active_total"],
                        "type": "object",
                    },
                    "victory_points": {
                        "description": "Top 4 rankings of factions by victory points from yesterday, last week and in total",
                        "properties": {
                            "active_total": {
                                "description": 'Top 4 ranking of factions active in faction warfare by total victory points. A faction is considered "active" if they have participated in faction warfare in the past 14 days',
                                "items": {
                                    "description": "active_total object",
                                    "properties": {
                                        "amount": {
                                            "description": "Amount of victory points",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "faction_id": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "type": "object",
                                },
                                "type": "array",
                            },
                            "last_week": {
                                "description": "Top 4 ranking of factions by victory points in the past week",
                                "items": {
                                    "description": "last_week object",
                                    "properties": {
                                        "amount": {
                                            "description": "Amount of victory points",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "faction_id": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "type": "object",
                                },
                                "type": "array",
                            },
                            "yesterday": {
                                "description": "Top 4 ranking of factions by victory points in the past day",
                                "items": {
                                    "description": "yesterday object",
                                    "properties": {
                                        "amount": {
                                            "description": "Amount of victory points",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "faction_id": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "type": "object",
                                },
                                "type": "array",
                            },
                        },
                        "required": ["yesterday", "last_week", "active_total"],
                        "type": "object",
                    },
                },
                "required": ["kills", "victory_points"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_faction_warfare.GetFwLeaderboardsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_fw_stats(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_faction_warfare.GetFwStatsResponse] | ValidationFailure:
    """Validate successful responses for GetFwStats.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_faction_warfare.GetFwStatsResponse] | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetFwStats",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "faction_id": {"format": "int64", "type": "integer"},
                        "kills": {
                            "description": "Summary of kills against an enemy faction for the given faction",
                            "properties": {
                                "last_week": {
                                    "description": "Last week's total number of kills against enemy factions",
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "total": {
                                    "description": "Total number of kills against enemy factions since faction warfare began",
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "yesterday": {
                                    "description": "Yesterday's total number of kills against enemy factions",
                                    "format": "int64",
                                    "type": "integer",
                                },
                            },
                            "required": ["yesterday", "last_week", "total"],
                            "type": "object",
                        },
                        "pilots": {
                            "description": "How many pilots fight for the given faction",
                            "format": "int64",
                            "type": "integer",
                        },
                        "systems_controlled": {
                            "description": "The number of solar systems controlled by the given faction",
                            "format": "int64",
                            "type": "integer",
                        },
                        "victory_points": {
                            "description": "Summary of victory points gained for the given faction",
                            "properties": {
                                "last_week": {
                                    "description": "Last week's victory points gained",
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "total": {
                                    "description": "Total victory points gained since faction warfare began",
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "yesterday": {
                                    "description": "Yesterday's victory points gained",
                                    "format": "int64",
                                    "type": "integer",
                                },
                            },
                            "required": ["yesterday", "last_week", "total"],
                            "type": "object",
                        },
                    },
                    "required": [
                        "faction_id",
                        "pilots",
                        "systems_controlled",
                        "kills",
                        "victory_points",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_faction_warfare.GetFwStatsResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_fw_systems(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_faction_warfare.GetFwSystemsResponse] | ValidationFailure:
    """Validate successful responses for GetFwSystems.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_faction_warfare.GetFwSystemsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetFwSystems",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "contested": {
                            "enum": [
                                "captured",
                                "contested",
                                "uncontested",
                                "vulnerable",
                            ],
                            "type": "string",
                        },
                        "occupier_faction_id": {"format": "int64", "type": "integer"},
                        "owner_faction_id": {"format": "int64", "type": "integer"},
                        "solar_system_id": {"format": "int64", "type": "integer"},
                        "victory_points": {"format": "int64", "type": "integer"},
                        "victory_points_threshold": {
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": [
                        "solar_system_id",
                        "occupier_faction_id",
                        "owner_faction_id",
                        "victory_points",
                        "victory_points_threshold",
                        "contested",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_faction_warfare.GetFwSystemsResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_fw_wars(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_faction_warfare.GetFwWarsResponse] | ValidationFailure:
    """Validate successful responses for GetFwWars.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_faction_warfare.GetFwWarsResponse] | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetFwWars",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "description": "List of factions at war",
                "items": {
                    "properties": {
                        "against_id": {
                            "description": "The faction ID of the enemy faction.",
                            "format": "int64",
                            "type": "integer",
                        },
                        "faction_id": {"format": "int64", "type": "integer"},
                    },
                    "required": ["faction_id", "against_id"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_faction_warfare.GetFwWarsResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_characters_character_id_fw_stats",
    "validate_get_corporations_corporation_id_fw_stats",
    "validate_get_fw_leaderboards",
    "validate_get_fw_leaderboards_characters",
    "validate_get_fw_leaderboards_corporations",
    "validate_get_fw_stats",
    "validate_get_fw_systems",
    "validate_get_fw_wars",
]
