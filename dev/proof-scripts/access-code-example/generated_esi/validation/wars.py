"""Generated response validators for the Wars tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import wars as _models_wars


def validate_get_wars(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_wars.GetWarsResponse] | ValidationFailure:
    """Validate successful responses for GetWars.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: ValidatedSuccess[_models_wars.GetWarsResponse] | ValidationFailure = (
        _validate_generated_response(
            success=success,
            operation_id="GetWars",
            compatibility_date="2026-11-19",
            response_schemas={
                200: {"items": {"format": "int64", "type": "integer"}, "type": "array"}
            },
            decoders={
                200: lambda value: msgspec.convert(
                    value, type=_models_wars.GetWarsResponse, strict=True
                )
            },
            one_of_decoders={},
            one_of_tags={},
        )
    )
    return result


def validate_get_wars_war_id_killmails(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_wars.GetWarsWarIdKillmailsResponse] | ValidationFailure:
    """Validate successful responses for GetWarsWarIdKillmails.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_wars.GetWarsWarIdKillmailsResponse] | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetWarsWarIdKillmails",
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
                value, type=_models_wars.GetWarsWarIdKillmailsResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_wars_war_id(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_wars.GetWarsWarIdResponse] | ValidationFailure:
    """Validate successful responses for GetWarsWarId.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: ValidatedSuccess[_models_wars.GetWarsWarIdResponse] | ValidationFailure = (
        _validate_generated_response(
            success=success,
            operation_id="GetWarsWarId",
            compatibility_date="2026-11-19",
            response_schemas={
                200: {
                    "properties": {
                        "aggressor": {
                            "description": "The aggressor corporation or alliance that declared this war, only contains either corporation_id or alliance_id",
                            "properties": {
                                "alliance_id": {
                                    "description": "Alliance ID if and only if the aggressor is an alliance",
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "corporation_id": {
                                    "description": "Corporation ID if and only if the aggressor is a corporation",
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "isk_destroyed": {
                                    "description": "ISK value of ships the aggressor has destroyed",
                                    "format": "double",
                                    "type": "number",
                                },
                                "ships_killed": {
                                    "description": "The number of ships the aggressor has killed",
                                    "format": "int64",
                                    "type": "integer",
                                },
                            },
                            "required": ["ships_killed", "isk_destroyed"],
                            "type": "object",
                        },
                        "allies": {
                            "description": "allied corporations or alliances, each object contains either corporation_id or alliance_id",
                            "items": {
                                "description": "ally object",
                                "properties": {
                                    "alliance_id": {
                                        "description": "Alliance ID if and only if this ally is an alliance",
                                        "format": "int64",
                                        "type": "integer",
                                    },
                                    "corporation_id": {
                                        "description": "Corporation ID if and only if this ally is a corporation",
                                        "format": "int64",
                                        "type": "integer",
                                    },
                                },
                                "type": "object",
                            },
                            "type": "array",
                        },
                        "declared": {
                            "description": "Time that the war was declared",
                            "format": "date-time",
                            "type": "string",
                        },
                        "defender": {
                            "description": "The defending corporation or alliance that declared this war, only contains either corporation_id or alliance_id",
                            "properties": {
                                "alliance_id": {
                                    "description": "Alliance ID if and only if the defender is an alliance",
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "corporation_id": {
                                    "description": "Corporation ID if and only if the defender is a corporation",
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "isk_destroyed": {
                                    "description": "ISK value of ships the defender has killed",
                                    "format": "double",
                                    "type": "number",
                                },
                                "ships_killed": {
                                    "description": "The number of ships the defender has killed",
                                    "format": "int64",
                                    "type": "integer",
                                },
                            },
                            "required": ["ships_killed", "isk_destroyed"],
                            "type": "object",
                        },
                        "finished": {
                            "description": "Time the war ended and shooting was no longer allowed",
                            "format": "date-time",
                            "type": "string",
                        },
                        "id": {
                            "description": "ID of the specified war",
                            "format": "int64",
                            "type": "integer",
                        },
                        "mutual": {
                            "description": "Was the war declared mutual by both parties",
                            "type": "boolean",
                        },
                        "open_for_allies": {
                            "description": "Is the war currently open for allies or not",
                            "type": "boolean",
                        },
                        "retracted": {
                            "description": "Time the war was retracted but both sides could still shoot each other",
                            "format": "date-time",
                            "type": "string",
                        },
                        "started": {
                            "description": "Time when the war started and both sides could shoot each other",
                            "format": "date-time",
                            "type": "string",
                        },
                    },
                    "required": [
                        "id",
                        "declared",
                        "mutual",
                        "open_for_allies",
                        "aggressor",
                        "defender",
                    ],
                    "type": "object",
                }
            },
            decoders={
                200: lambda value: msgspec.convert(
                    value, type=_models_wars.GetWarsWarIdResponse, strict=True
                )
            },
            one_of_decoders={},
            one_of_tags={},
        )
    )
    return result


__all__ = [
    "validate_get_wars",
    "validate_get_wars_war_id",
    "validate_get_wars_war_id_killmails",
]
