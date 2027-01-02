"""Generated response validators for the Fleets tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import fleets as _models_fleets


def validate_delete_fleets_fleet_id_members_member_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_fleets.DeleteFleetsFleetIdMembersMemberIdResponse]
    | ValidationFailure
):
    """Validate successful responses for DeleteFleetsFleetIdMembersMemberId.

    Success response shapes:
    - 204: no body - Fleet member kicked
    """
    result: (
        ValidatedSuccess[_models_fleets.DeleteFleetsFleetIdMembersMemberIdResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="DeleteFleetsFleetIdMembersMemberId",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_delete_fleets_fleet_id_squads_squad_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_fleets.DeleteFleetsFleetIdSquadsSquadIdResponse]
    | ValidationFailure
):
    """Validate successful responses for DeleteFleetsFleetIdSquadsSquadId.

    Success response shapes:
    - 204: no body - Squad deleted
    """
    result: (
        ValidatedSuccess[_models_fleets.DeleteFleetsFleetIdSquadsSquadIdResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="DeleteFleetsFleetIdSquadsSquadId",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_delete_fleets_fleet_id_wings_wing_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_fleets.DeleteFleetsFleetIdWingsWingIdResponse]
    | ValidationFailure
):
    """Validate successful responses for DeleteFleetsFleetIdWingsWingId.

    Success response shapes:
    - 204: no body - Wing deleted
    """
    result: (
        ValidatedSuccess[_models_fleets.DeleteFleetsFleetIdWingsWingIdResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="DeleteFleetsFleetIdWingsWingId",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_fleet(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_fleets.GetCharactersCharacterIdFleetResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdFleet.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_fleets.GetCharactersCharacterIdFleetResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdFleet",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "fleet_boss_id": {
                        "description": "Character ID of the current fleet boss",
                        "format": "int64",
                        "type": "integer",
                    },
                    "fleet_id": {
                        "description": "The character's current fleet ID",
                        "format": "int64",
                        "type": "integer",
                    },
                    "role": {
                        "description": "Member’s role in fleet",
                        "enum": [
                            "fleet_commander",
                            "squad_commander",
                            "squad_member",
                            "wing_commander",
                        ],
                        "type": "string",
                    },
                    "squad_id": {
                        "description": "ID of the squad the member is in. If not applicable, will be set to -1",
                        "format": "int64",
                        "type": "integer",
                    },
                    "wing_id": {
                        "description": "ID of the wing the member is in. If not applicable, will be set to -1",
                        "format": "int64",
                        "type": "integer",
                    },
                },
                "required": [
                    "fleet_id",
                    "wing_id",
                    "squad_id",
                    "role",
                    "fleet_boss_id",
                ],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_fleets.GetCharactersCharacterIdFleetResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_fleets_fleet_id_members(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_fleets.GetFleetsFleetIdMembersResponse] | ValidationFailure
):
    """Validate successful responses for GetFleetsFleetIdMembers.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_fleets.GetFleetsFleetIdMembersResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetFleetsFleetIdMembers",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "character_id": {"format": "int64", "type": "integer"},
                        "join_time": {"format": "date-time", "type": "string"},
                        "role": {
                            "description": "Member’s role in fleet",
                            "enum": [
                                "fleet_commander",
                                "wing_commander",
                                "squad_commander",
                                "squad_member",
                            ],
                            "type": "string",
                        },
                        "role_name": {
                            "description": "Localized role names",
                            "type": "string",
                        },
                        "ship_type_id": {"format": "int64", "type": "integer"},
                        "solar_system_id": {
                            "description": "Solar system the member is located in",
                            "format": "int64",
                            "type": "integer",
                        },
                        "squad_id": {
                            "description": "ID of the squad the member is in. If not applicable, will be set to -1",
                            "format": "int64",
                            "type": "integer",
                        },
                        "station_id": {
                            "description": "Station in which the member is docked in, if applicable",
                            "format": "int64",
                            "type": "integer",
                        },
                        "takes_fleet_warp": {
                            "description": "Whether the member take fleet warps",
                            "type": "boolean",
                        },
                        "wing_id": {
                            "description": "ID of the wing the member is in. If not applicable, will be set to -1",
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": [
                        "character_id",
                        "ship_type_id",
                        "wing_id",
                        "squad_id",
                        "role",
                        "role_name",
                        "join_time",
                        "takes_fleet_warp",
                        "solar_system_id",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_fleets.GetFleetsFleetIdMembersResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_fleets_fleet_id(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_fleets.GetFleetsFleetIdResponse] | ValidationFailure:
    """Validate successful responses for GetFleetsFleetId.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_fleets.GetFleetsFleetIdResponse] | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetFleetsFleetId",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "is_free_move": {
                        "description": "Is free-move enabled",
                        "type": "boolean",
                    },
                    "is_registered": {
                        "description": "Does the fleet have an active fleet advertisement",
                        "type": "boolean",
                    },
                    "is_voice_enabled": {
                        "description": "Is EVE Voice enabled",
                        "type": "boolean",
                    },
                    "motd": {
                        "description": "Fleet MOTD in CCP flavoured HTML",
                        "type": "string",
                    },
                },
                "required": [
                    "motd",
                    "is_free_move",
                    "is_registered",
                    "is_voice_enabled",
                ],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_fleets.GetFleetsFleetIdResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_fleets_fleet_id_wings(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_fleets.GetFleetsFleetIdWingsResponse] | ValidationFailure:
    """Validate successful responses for GetFleetsFleetIdWings.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_fleets.GetFleetsFleetIdWingsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetFleetsFleetIdWings",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "id": {"format": "int64", "type": "integer"},
                        "name": {"type": "string"},
                        "squads": {
                            "items": {
                                "description": "squad object",
                                "properties": {
                                    "id": {"format": "int64", "type": "integer"},
                                    "name": {"type": "string"},
                                },
                                "required": ["name", "id"],
                                "type": "object",
                            },
                            "type": "array",
                        },
                    },
                    "required": ["name", "id", "squads"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_fleets.GetFleetsFleetIdWingsResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_post_fleets_fleet_id_members(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_fleets.PostFleetsFleetIdMembersResponse]
    | ValidationFailure
):
    """Validate successful responses for PostFleetsFleetIdMembers.

    Success response shapes:
    - 204: no body - Fleet invitation sent
    """
    result: (
        ValidatedSuccess[_models_fleets.PostFleetsFleetIdMembersResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PostFleetsFleetIdMembers",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_post_fleets_fleet_id_wings(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_fleets.PostFleetsFleetIdWingsResponse] | ValidationFailure
):
    """Validate successful responses for PostFleetsFleetIdWings.

    Success response shapes:
    - 201: JSON object - Created
    """
    result: (
        ValidatedSuccess[_models_fleets.PostFleetsFleetIdWingsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PostFleetsFleetIdWings",
        compatibility_date="2026-11-19",
        response_schemas={
            201: {
                "description": "201 created object",
                "properties": {
                    "wing_id": {
                        "description": "The wing_id of the newly created wing",
                        "format": "int64",
                        "type": "integer",
                    }
                },
                "required": ["wing_id"],
                "type": "object",
            }
        },
        decoders={
            201: lambda value: msgspec.convert(
                value, type=_models_fleets.PostFleetsFleetIdWingsResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_post_fleets_fleet_id_wings_wing_id_squads(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_fleets.PostFleetsFleetIdWingsWingIdSquadsResponse]
    | ValidationFailure
):
    """Validate successful responses for PostFleetsFleetIdWingsWingIdSquads.

    Success response shapes:
    - 201: JSON object - Created
    """
    result: (
        ValidatedSuccess[_models_fleets.PostFleetsFleetIdWingsWingIdSquadsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PostFleetsFleetIdWingsWingIdSquads",
        compatibility_date="2026-11-19",
        response_schemas={
            201: {
                "description": "201 created object",
                "properties": {
                    "squad_id": {
                        "description": "The squad_id of the newly created squad",
                        "format": "int64",
                        "type": "integer",
                    }
                },
                "required": ["squad_id"],
                "type": "object",
            }
        },
        decoders={
            201: lambda value: msgspec.convert(
                value,
                type=_models_fleets.PostFleetsFleetIdWingsWingIdSquadsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_put_fleets_fleet_id_members_member_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_fleets.PutFleetsFleetIdMembersMemberIdResponse]
    | ValidationFailure
):
    """Validate successful responses for PutFleetsFleetIdMembersMemberId.

    Success response shapes:
    - 204: no body - Fleet invitation sent
    """
    result: (
        ValidatedSuccess[_models_fleets.PutFleetsFleetIdMembersMemberIdResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PutFleetsFleetIdMembersMemberId",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_put_fleets_fleet_id(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_fleets.PutFleetsFleetIdResponse] | ValidationFailure:
    """Validate successful responses for PutFleetsFleetId.

    Success response shapes:
    - 204: no body - Fleet updated
    """
    result: (
        ValidatedSuccess[_models_fleets.PutFleetsFleetIdResponse] | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PutFleetsFleetId",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_put_fleets_fleet_id_squads_squad_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_fleets.PutFleetsFleetIdSquadsSquadIdResponse]
    | ValidationFailure
):
    """Validate successful responses for PutFleetsFleetIdSquadsSquadId.

    Success response shapes:
    - 204: no body - Squad renamed
    """
    result: (
        ValidatedSuccess[_models_fleets.PutFleetsFleetIdSquadsSquadIdResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PutFleetsFleetIdSquadsSquadId",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_put_fleets_fleet_id_wings_wing_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_fleets.PutFleetsFleetIdWingsWingIdResponse]
    | ValidationFailure
):
    """Validate successful responses for PutFleetsFleetIdWingsWingId.

    Success response shapes:
    - 204: no body - Wing renamed
    """
    result: (
        ValidatedSuccess[_models_fleets.PutFleetsFleetIdWingsWingIdResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PutFleetsFleetIdWingsWingId",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_delete_fleets_fleet_id_members_member_id",
    "validate_delete_fleets_fleet_id_squads_squad_id",
    "validate_delete_fleets_fleet_id_wings_wing_id",
    "validate_get_characters_character_id_fleet",
    "validate_get_fleets_fleet_id",
    "validate_get_fleets_fleet_id_members",
    "validate_get_fleets_fleet_id_wings",
    "validate_post_fleets_fleet_id_members",
    "validate_post_fleets_fleet_id_wings",
    "validate_post_fleets_fleet_id_wings_wing_id_squads",
    "validate_put_fleets_fleet_id",
    "validate_put_fleets_fleet_id_members_member_id",
    "validate_put_fleets_fleet_id_squads_squad_id",
    "validate_put_fleets_fleet_id_wings_wing_id",
]
