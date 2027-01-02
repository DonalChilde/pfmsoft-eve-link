"""Generated response validators for the Universe tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import universe as _models_universe


def validate_get_universe_structures(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_universe.GetUniverseStructuresResponse] | ValidationFailure
):
    """Validate successful responses for GetUniverseStructures.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_universe.GetUniverseStructuresResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetUniverseStructures",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {"format": "int64", "type": "integer"},
                "type": "array",
                "uniqueItems": True,
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_universe.GetUniverseStructuresResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_universe_structures_structure_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_universe.GetUniverseStructuresStructureIdResponse]
    | ValidationFailure
):
    """Validate successful responses for GetUniverseStructuresStructureId.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_universe.GetUniverseStructuresStructureIdResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetUniverseStructuresStructureId",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "name": {
                        "description": "The full name of the structure",
                        "type": "string",
                    },
                    "owner_id": {
                        "description": "The ID of the corporation who owns this particular structure",
                        "format": "int64",
                        "type": "integer",
                    },
                    "position": {
                        "description": "Coordinates of the structure in Cartesian space relative to the Sun, in metres.\n",
                        "properties": {
                            "x": {"format": "double", "type": "number"},
                            "y": {"format": "double", "type": "number"},
                            "z": {"format": "double", "type": "number"},
                        },
                        "required": ["x", "y", "z"],
                        "type": "object",
                    },
                    "solar_system_id": {"format": "int64", "type": "integer"},
                    "type_id": {"format": "int64", "type": "integer"},
                },
                "required": ["name", "solar_system_id", "owner_id"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_universe.GetUniverseStructuresStructureIdResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_universe_system_jumps(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_universe.GetUniverseSystemJumpsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetUniverseSystemJumps.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_universe.GetUniverseSystemJumpsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetUniverseSystemJumps",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "ship_jumps": {"format": "int64", "type": "integer"},
                        "system_id": {"format": "int64", "type": "integer"},
                    },
                    "required": ["system_id", "ship_jumps"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_universe.GetUniverseSystemJumpsResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_universe_system_kills(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_universe.GetUniverseSystemKillsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetUniverseSystemKills.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_universe.GetUniverseSystemKillsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetUniverseSystemKills",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "npc_kills": {
                            "description": "Number of NPC ships killed in this system",
                            "format": "int64",
                            "type": "integer",
                        },
                        "pod_kills": {
                            "description": "Number of pods killed in this system",
                            "format": "int64",
                            "type": "integer",
                        },
                        "ship_kills": {
                            "description": "Number of player ships killed in this system",
                            "format": "int64",
                            "type": "integer",
                        },
                        "system_id": {"format": "int64", "type": "integer"},
                    },
                    "required": ["system_id", "ship_kills", "npc_kills", "pod_kills"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_universe.GetUniverseSystemKillsResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_post_universe_ids(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_universe.PostUniverseIdsResponse] | ValidationFailure:
    """Validate successful responses for PostUniverseIds.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_universe.PostUniverseIdsResponse] | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PostUniverseIds",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "agents": {
                        "items": {
                            "description": "agent object",
                            "properties": {
                                "id": {"format": "int64", "type": "integer"},
                                "name": {"type": "string"},
                            },
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "alliances": {
                        "items": {
                            "description": "alliance object",
                            "properties": {
                                "id": {"format": "int64", "type": "integer"},
                                "name": {"type": "string"},
                            },
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "characters": {
                        "items": {
                            "description": "character object",
                            "properties": {
                                "id": {"format": "int64", "type": "integer"},
                                "name": {"type": "string"},
                            },
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "constellations": {
                        "items": {
                            "description": "constellation object",
                            "properties": {
                                "id": {"format": "int64", "type": "integer"},
                                "name": {"type": "string"},
                            },
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "corporations": {
                        "items": {
                            "description": "corporation object",
                            "properties": {
                                "id": {"format": "int64", "type": "integer"},
                                "name": {"type": "string"},
                            },
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "factions": {
                        "items": {
                            "description": "faction object",
                            "properties": {
                                "id": {"format": "int64", "type": "integer"},
                                "name": {"type": "string"},
                            },
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "inventory_types": {
                        "items": {
                            "description": "inventory_type object",
                            "properties": {
                                "id": {"format": "int64", "type": "integer"},
                                "name": {"type": "string"},
                            },
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "regions": {
                        "items": {
                            "description": "region object",
                            "properties": {
                                "id": {"format": "int64", "type": "integer"},
                                "name": {"type": "string"},
                            },
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "stations": {
                        "items": {
                            "description": "station object",
                            "properties": {
                                "id": {"format": "int64", "type": "integer"},
                                "name": {"type": "string"},
                            },
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "systems": {
                        "items": {
                            "description": "system object",
                            "properties": {
                                "id": {"format": "int64", "type": "integer"},
                                "name": {"type": "string"},
                            },
                            "type": "object",
                        },
                        "type": "array",
                    },
                },
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_universe.PostUniverseIdsResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_post_universe_names(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_universe.PostUniverseNamesResponse] | ValidationFailure:
    """Validate successful responses for PostUniverseNames.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_universe.PostUniverseNamesResponse] | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PostUniverseNames",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "category": {
                            "enum": [
                                "alliance",
                                "character",
                                "constellation",
                                "corporation",
                                "inventory_type",
                                "region",
                                "solar_system",
                                "station",
                                "faction",
                            ],
                            "type": "string",
                        },
                        "id": {"format": "int64", "type": "integer"},
                        "name": {"type": "string"},
                    },
                    "required": ["id", "name", "category"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_universe.PostUniverseNamesResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_universe_structures",
    "validate_get_universe_structures_structure_id",
    "validate_get_universe_system_jumps",
    "validate_get_universe_system_kills",
    "validate_post_universe_ids",
    "validate_post_universe_names",
]
