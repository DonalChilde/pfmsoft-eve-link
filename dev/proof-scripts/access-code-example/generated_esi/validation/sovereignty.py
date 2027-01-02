"""Generated response validators for the Sovereignty tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import sovereignty as _models_sovereignty


def validate_get_sovereignty_campaigns(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_sovereignty.GetSovereigntyCampaignsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetSovereigntyCampaigns.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_sovereignty.GetSovereigntyCampaignsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetSovereigntyCampaigns",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "attackers_score": {
                            "description": "Score for all attacking parties, only present in Defense Events.\n",
                            "format": "double",
                            "type": "number",
                        },
                        "campaign_id": {
                            "description": "Unique ID for this campaign.",
                            "format": "int64",
                            "type": "integer",
                        },
                        "constellation_id": {
                            "description": "The constellation in which the campaign will take place.\n",
                            "format": "int64",
                            "type": "integer",
                        },
                        "defender_id": {
                            "description": "Defending alliance, only present in Defense Events\n",
                            "format": "int64",
                            "type": "integer",
                        },
                        "defender_score": {
                            "description": "Score for the defending alliance, only present in Defense Events.\n",
                            "format": "double",
                            "type": "number",
                        },
                        "event_type": {
                            "description": 'Type of event this campaign is for. tcu_defense, ihub_defense and station_defense are referred to as "Defense Events", station_freeport as "Freeport Events".\n',
                            "enum": [
                                "tcu_defense",
                                "ihub_defense",
                                "station_defense",
                                "station_freeport",
                            ],
                            "type": "string",
                        },
                        "participants": {
                            "description": "Alliance participating and their respective scores, only present in Freeport Events.\n",
                            "items": {
                                "description": "participant object",
                                "properties": {
                                    "alliance_id": {
                                        "format": "int64",
                                        "type": "integer",
                                    },
                                    "score": {"format": "double", "type": "number"},
                                },
                                "required": ["alliance_id", "score"],
                                "type": "object",
                            },
                            "type": "array",
                        },
                        "solar_system_id": {
                            "description": "The solar system the structure is located in.\n",
                            "format": "int64",
                            "type": "integer",
                        },
                        "start_time": {
                            "description": "Time the event is scheduled to start.\n",
                            "format": "date-time",
                            "type": "string",
                        },
                        "structure_id": {
                            "description": "The structure item ID that is related to this campaign.\n",
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": [
                        "campaign_id",
                        "structure_id",
                        "solar_system_id",
                        "constellation_id",
                        "event_type",
                        "start_time",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_sovereignty.GetSovereigntyCampaignsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_sovereignty_systems(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_sovereignty.GetSovereigntySystemsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetSovereigntySystems.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_sovereignty.GetSovereigntySystemsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetSovereigntySystems",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "solar_systems": {
                        "description": "List of solar systems and their sovereignty owners",
                        "items": {
                            "properties": {
                                "claim": {
                                    "description": "Claim on this solar system",
                                    "oneOf": [
                                        {
                                            "properties": {
                                                "faction": {
                                                    "properties": {
                                                        "faction_id": {
                                                            "examples": [500002],
                                                            "format": "int64",
                                                            "type": "integer",
                                                            "x-common-model": "true",
                                                        }
                                                    },
                                                    "required": ["faction_id"],
                                                    "type": "object",
                                                }
                                            },
                                            "title": "faction",
                                            "type": "object",
                                        },
                                        {
                                            "properties": {
                                                "alliance": {
                                                    "properties": {
                                                        "alliance_id": {
                                                            "examples": [99000001],
                                                            "format": "int64",
                                                            "type": "integer",
                                                            "x-common-model": "true",
                                                        },
                                                        "claimed_since": {
                                                            "description": "Time the claim was made",
                                                            "examples": [
                                                                "2026-02-23T12:00:00Z"
                                                            ],
                                                            "format": "date-time",
                                                            "type": "string",
                                                        },
                                                        "corporation_id": {
                                                            "examples": [98777771],
                                                            "format": "int64",
                                                            "type": "integer",
                                                            "x-common-model": "true",
                                                        },
                                                        "development": {
                                                            "properties": {
                                                                "activity_defense_multiplier": {
                                                                    "description": "Current Activity Defense Multiplier",
                                                                    "examples": [1.2],
                                                                    "format": "double",
                                                                    "type": "number",
                                                                },
                                                                "industrial_level": {
                                                                    "description": "Industrial level (0-5) of this solar system",
                                                                    "examples": [0],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                },
                                                                "military_level": {
                                                                    "description": "Military level (0-5) of this solar system",
                                                                    "examples": [3],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                },
                                                                "strategic_level": {
                                                                    "description": "Strategic level (0-5) of this solar system",
                                                                    "examples": [5],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                },
                                                            },
                                                            "required": [
                                                                "activity_defense_multiplier",
                                                                "military_level",
                                                                "industrial_level",
                                                                "strategic_level",
                                                            ],
                                                            "type": "object",
                                                        },
                                                        "is_capital_system": {
                                                            "description": "Whether the system is the capital system of the alliance",
                                                            "examples": [False],
                                                            "type": "boolean",
                                                        },
                                                        "sovereignty_hub": {
                                                            "properties": {
                                                                "id": {
                                                                    "examples": [
                                                                        1000000000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                },
                                                                "vulnerability_window": {
                                                                    "properties": {
                                                                        "end": {
                                                                            "description": "End time of the vulnerability window; if in the past, the Sovereignty Hub is in overtime",
                                                                            "examples": [
                                                                                "2026-02-23T16:00:00Z"
                                                                            ],
                                                                            "format": "date-time",
                                                                            "type": "string",
                                                                        },
                                                                        "start": {
                                                                            "description": "Start time of the vulnerability window; if in the past, the Sovereignty Hub is vulnerable right now",
                                                                            "examples": [
                                                                                "2026-02-23T12:00:00Z"
                                                                            ],
                                                                            "format": "date-time",
                                                                            "type": "string",
                                                                        },
                                                                    },
                                                                    "required": [
                                                                        "start",
                                                                        "end",
                                                                    ],
                                                                    "type": "object",
                                                                },
                                                            },
                                                            "required": ["id"],
                                                            "type": "object",
                                                        },
                                                    },
                                                    "required": [
                                                        "alliance_id",
                                                        "corporation_id",
                                                        "claimed_since",
                                                        "sovereignty_hub",
                                                        "is_capital_system",
                                                        "development",
                                                    ],
                                                    "type": "object",
                                                }
                                            },
                                            "title": "alliance",
                                            "type": "object",
                                        },
                                        {
                                            "properties": {
                                                "unclaimed": {
                                                    "description": "Solar system is unclaimed",
                                                    "type": "boolean",
                                                }
                                            },
                                            "title": "unclaimed",
                                            "type": "object",
                                        },
                                    ],
                                },
                                "solar_system_id": {
                                    "examples": [30000001],
                                    "format": "int64",
                                    "type": "integer",
                                    "x-common-model": "true",
                                },
                            },
                            "required": ["solar_system_id", "claim"],
                            "type": "object",
                        },
                        "type": "array",
                    }
                },
                "required": ["solar_systems"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_sovereignty.GetSovereigntySystemsResponse,
                strict=True,
            )
        },
        one_of_decoders={
            200: {
                ("properties", "solar_systems", "items", "properties", "claim"): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_sovereignty.SovereigntySystemsSolarsystemClaimOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_sovereignty.SovereigntySystemsSolarsystemClaimOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_sovereignty.SovereigntySystemsSolarsystemClaimOption3,
                        strict=True,
                    ),
                }
            }
        },
        one_of_tags={
            200: {
                ("properties", "solar_systems", "items", "properties", "claim"): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetSovereigntySystems:200:properties/solar_systems/items/properties/claim:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetSovereigntySystems:200:properties/solar_systems/items/properties/claim:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetSovereigntySystems:200:properties/solar_systems/items/properties/claim:2",
                    ),
                }
            }
        },
    )
    return result


__all__ = [
    "validate_get_sovereignty_campaigns",
    "validate_get_sovereignty_systems",
]
