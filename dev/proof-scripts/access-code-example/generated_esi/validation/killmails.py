"""Generated response validators for the Killmails tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import killmails as _models_killmails


def validate_get_characters_character_id_killmails_recent(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_killmails.GetCharactersCharacterIdKillmailsRecentResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdKillmailsRecent.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_killmails.GetCharactersCharacterIdKillmailsRecentResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdKillmailsRecent",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "killmail_hash": {
                            "description": "A hash of this killmail",
                            "type": "string",
                        },
                        "killmail_id": {
                            "description": "ID of this killmail",
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": ["killmail_id", "killmail_hash"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_killmails.GetCharactersCharacterIdKillmailsRecentResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_killmails_recent(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_killmails.GetCorporationsCorporationIdKillmailsRecentResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdKillmailsRecent.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_killmails.GetCorporationsCorporationIdKillmailsRecentResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdKillmailsRecent",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "killmail_hash": {
                            "description": "A hash of this killmail",
                            "type": "string",
                        },
                        "killmail_id": {
                            "description": "ID of this killmail",
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": ["killmail_id", "killmail_hash"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_killmails.GetCorporationsCorporationIdKillmailsRecentResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_killmails_killmail_id_killmail_hash(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_killmails.GetKillmailsKillmailIdKillmailHashResponse]
    | ValidationFailure
):
    """Validate successful responses for GetKillmailsKillmailIdKillmailHash.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_killmails.GetKillmailsKillmailIdKillmailHashResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetKillmailsKillmailIdKillmailHash",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "attackers": {
                        "items": {
                            "description": "attacker object",
                            "properties": {
                                "alliance_id": {"format": "int64", "type": "integer"},
                                "character_id": {"format": "int64", "type": "integer"},
                                "corporation_id": {
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "damage_done": {"format": "int64", "type": "integer"},
                                "faction_id": {"format": "int64", "type": "integer"},
                                "final_blow": {
                                    "description": "Was the attacker the one to achieve the final blow\n",
                                    "type": "boolean",
                                },
                                "security_status": {
                                    "description": "Security status for the attacker\n",
                                    "format": "double",
                                    "type": "number",
                                },
                                "ship_type_id": {
                                    "description": "What ship was the attacker flying\n",
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "weapon_type_id": {
                                    "description": "What weapon was used by the attacker for the kill\n",
                                    "format": "int64",
                                    "type": "integer",
                                },
                            },
                            "required": [
                                "security_status",
                                "final_blow",
                                "damage_done",
                            ],
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "killmail_id": {
                        "description": "ID of the killmail",
                        "format": "int64",
                        "type": "integer",
                    },
                    "killmail_time": {
                        "description": "Time that the victim was killed and the killmail generated\n",
                        "format": "date-time",
                        "type": "string",
                    },
                    "moon_id": {
                        "description": "Moon if the kill took place at one",
                        "format": "int64",
                        "type": "integer",
                    },
                    "solar_system_id": {
                        "description": "Solar system that the kill took place in\n",
                        "format": "int64",
                        "type": "integer",
                    },
                    "victim": {
                        "properties": {
                            "alliance_id": {"format": "int64", "type": "integer"},
                            "character_id": {"format": "int64", "type": "integer"},
                            "corporation_id": {"format": "int64", "type": "integer"},
                            "damage_taken": {
                                "description": "How much total damage was taken by the victim\n",
                                "format": "int64",
                                "type": "integer",
                            },
                            "faction_id": {"format": "int64", "type": "integer"},
                            "items": {
                                "items": {
                                    "description": "item object",
                                    "properties": {
                                        "flag": {
                                            "description": "Flag for the location of the item\n",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "item_type_id": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "items": {
                                            "items": {
                                                "description": "item object",
                                                "properties": {
                                                    "flag": {
                                                        "format": "int64",
                                                        "type": "integer",
                                                    },
                                                    "item_type_id": {
                                                        "format": "int64",
                                                        "type": "integer",
                                                    },
                                                    "quantity_destroyed": {
                                                        "format": "int64",
                                                        "type": "integer",
                                                    },
                                                    "quantity_dropped": {
                                                        "format": "int64",
                                                        "type": "integer",
                                                    },
                                                    "singleton": {
                                                        "format": "int64",
                                                        "type": "integer",
                                                    },
                                                },
                                                "required": [
                                                    "item_type_id",
                                                    "singleton",
                                                    "flag",
                                                ],
                                                "type": "object",
                                            },
                                            "type": "array",
                                        },
                                        "quantity_destroyed": {
                                            "description": "How many of the item were destroyed if any\n",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "quantity_dropped": {
                                            "description": "How many of the item were dropped if any\n",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "singleton": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "required": ["item_type_id", "singleton", "flag"],
                                    "type": "object",
                                },
                                "type": "array",
                            },
                            "position": {
                                "description": "Coordinates of the victim in Cartesian space relative to the Sun\n",
                                "properties": {
                                    "x": {"format": "double", "type": "number"},
                                    "y": {"format": "double", "type": "number"},
                                    "z": {"format": "double", "type": "number"},
                                },
                                "required": ["x", "y", "z"],
                                "type": "object",
                            },
                            "ship_type_id": {
                                "description": "The ship that the victim was piloting and was destroyed\n",
                                "format": "int64",
                                "type": "integer",
                            },
                        },
                        "required": ["damage_taken", "ship_type_id"],
                        "type": "object",
                    },
                    "war_id": {
                        "description": "War if the killmail is generated in relation to an official war\n",
                        "format": "int64",
                        "type": "integer",
                    },
                },
                "required": [
                    "killmail_id",
                    "killmail_time",
                    "victim",
                    "attackers",
                    "solar_system_id",
                ],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_killmails.GetKillmailsKillmailIdKillmailHashResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_characters_character_id_killmails_recent",
    "validate_get_corporations_corporation_id_killmails_recent",
    "validate_get_killmails_killmail_id_killmail_hash",
]
