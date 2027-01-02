"""Generated response models for Skills."""

import msgspec


class GetCharactersCharacterIdAttributesResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdAttributes."""

    accrued_remap_cooldown_date: str | msgspec.UnsetType = msgspec.UNSET
    bonus_remaps: int | msgspec.UnsetType = msgspec.UNSET
    charisma: int
    intelligence: int
    last_remap_date: str | msgspec.UnsetType = msgspec.UNSET
    memory: int
    perception: int
    willpower: int


class CharactersSkillqueueSkill(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdSkillqueue."""

    finish_date: str | msgspec.UnsetType = msgspec.UNSET
    finished_level: int
    level_end_sp: int | msgspec.UnsetType = msgspec.UNSET
    level_start_sp: int | msgspec.UnsetType = msgspec.UNSET
    queue_position: int
    skill_id: int
    start_date: str | msgspec.UnsetType = msgspec.UNSET
    training_start_sp: int | msgspec.UnsetType = msgspec.UNSET


type GetCharactersCharacterIdSkillqueueResponse = list[CharactersSkillqueueSkill]


class CharactersSkillsSkill(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdSkills."""

    active_skill_level: int
    skill_id: int
    skillpoints_in_skill: int
    trained_skill_level: int


class GetCharactersCharacterIdSkillsResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdSkills."""

    skills: list[CharactersSkillsSkill]
    total_sp: int
    unallocated_sp: int | msgspec.UnsetType = msgspec.UNSET


__all__ = [
    "CharactersSkillqueueSkill",
    "CharactersSkillsSkill",
    "GetCharactersCharacterIdAttributesResponse",
    "GetCharactersCharacterIdSkillqueueResponse",
    "GetCharactersCharacterIdSkillsResponse",
]
