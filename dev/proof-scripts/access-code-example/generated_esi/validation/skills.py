"""Generated response validators for the Skills tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import skills as _models_skills


def validate_get_characters_character_id_attributes(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_skills.GetCharactersCharacterIdAttributesResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdAttributes.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_skills.GetCharactersCharacterIdAttributesResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdAttributes",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "accrued_remap_cooldown_date": {
                        "description": "Neural remapping cooldown after a character uses remap accrued over time",
                        "format": "date-time",
                        "type": "string",
                    },
                    "bonus_remaps": {
                        "description": "Number of available bonus character neural remaps",
                        "format": "int64",
                        "type": "integer",
                    },
                    "charisma": {"format": "int64", "type": "integer"},
                    "intelligence": {"format": "int64", "type": "integer"},
                    "last_remap_date": {
                        "description": "Datetime of last neural remap, including usage of bonus remaps",
                        "format": "date-time",
                        "type": "string",
                    },
                    "memory": {"format": "int64", "type": "integer"},
                    "perception": {"format": "int64", "type": "integer"},
                    "willpower": {"format": "int64", "type": "integer"},
                },
                "required": [
                    "charisma",
                    "intelligence",
                    "memory",
                    "perception",
                    "willpower",
                ],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_skills.GetCharactersCharacterIdAttributesResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_skillqueue(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_skills.GetCharactersCharacterIdSkillqueueResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdSkillqueue.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_skills.GetCharactersCharacterIdSkillqueueResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdSkillqueue",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "finish_date": {
                            "description": "The date the skill training will finish",
                            "format": "date-time",
                            "type": "string",
                        },
                        "finished_level": {
                            "description": "The level the skill is training for",
                            "format": "int64",
                            "type": "integer",
                        },
                        "level_end_sp": {
                            "description": "The Skill Points at the end of the level",
                            "format": "int64",
                            "type": "integer",
                        },
                        "level_start_sp": {
                            "description": "The Skill Points at the start of the level",
                            "format": "int64",
                            "type": "integer",
                        },
                        "queue_position": {
                            "description": "The position of the skill in the queue",
                            "format": "int64",
                            "type": "integer",
                        },
                        "skill_id": {
                            "examples": [587],
                            "format": "int64",
                            "type": "integer",
                            "x-common-model": "true",
                        },
                        "start_date": {
                            "description": "The date the skill training will start/continue",
                            "format": "date-time",
                            "type": "string",
                        },
                        "training_start_sp": {
                            "description": "The Skill Points at the start of training",
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": ["queue_position", "skill_id", "finished_level"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_skills.GetCharactersCharacterIdSkillqueueResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_skills(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_skills.GetCharactersCharacterIdSkillsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdSkills.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_skills.GetCharactersCharacterIdSkillsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdSkills",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "skills": {
                        "description": "The trained skills",
                        "items": {
                            "properties": {
                                "active_skill_level": {
                                    "description": "The active skill level (can differ from trained due to alpha status and/or active expert systems)",
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "skill_id": {
                                    "description": "The Type ID of the skill",
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "skillpoints_in_skill": {
                                    "description": "The amount of Skill Points in the skill",
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "trained_skill_level": {
                                    "description": "The trained skill level",
                                    "format": "int64",
                                    "type": "integer",
                                },
                            },
                            "required": [
                                "skill_id",
                                "trained_skill_level",
                                "active_skill_level",
                                "skillpoints_in_skill",
                            ],
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "total_sp": {
                        "description": "The total Skill Points spent on skills",
                        "format": "int64",
                        "type": "integer",
                    },
                    "unallocated_sp": {
                        "description": "The amount of unallocated Skill Points",
                        "format": "int64",
                        "type": "integer",
                    },
                },
                "required": ["skills", "total_sp"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_skills.GetCharactersCharacterIdSkillsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_characters_character_id_attributes",
    "validate_get_characters_character_id_skillqueue",
    "validate_get_characters_character_id_skills",
]
