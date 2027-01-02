"""Generated response models for Military Campaigns."""

from typing import Literal

import msgspec


class Cursor(msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True):
    """Response object for GetCharactersMilitaryCampaignsObjectivesListing."""

    after: str | msgspec.UnsetType = msgspec.UNSET
    before: str | msgspec.UnsetType = msgspec.UNSET


class CharactersMilitaryCampaignsObjectivesParticipationCharacterobjective(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersMilitaryCampaignsObjectivesListing."""

    campaign_id: str
    contributed: int
    id: str
    is_committed: bool
    last_modified: str


class GetCharactersMilitaryCampaignsObjectivesListingResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersMilitaryCampaignsObjectivesListing."""

    cursor: Cursor | msgspec.UnsetType = msgspec.UNSET
    objectives: list[
        CharactersMilitaryCampaignsObjectivesParticipationCharacterobjective
    ]


class GetCharactersMilitaryCampaignsObjectivesParticipationResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersMilitaryCampaignsObjectivesParticipation."""

    campaign_id: str
    contributed: int
    id: str
    is_committed: bool
    last_modified: str


type GetMilitaryCampaignsDetailResponseStateEnum = Literal[
    "Unspecified", "Active", "Completed", "Expired"
]


class GetMilitaryCampaignsDetailResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetMilitaryCampaignsDetail."""

    finished: str | msgspec.UnsetType = msgspec.UNSET
    id: str
    progress: int
    started: str | msgspec.UnsetType = msgspec.UNSET
    state: GetMilitaryCampaignsDetailResponseStateEnum


type MilitaryCampaignsDetailCampaignStateEnum = Literal[
    "Unspecified", "Active", "Completed", "Expired"
]


class MilitaryCampaignsDetailCampaign(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetMilitaryCampaignsListing."""

    finished: str | msgspec.UnsetType = msgspec.UNSET
    id: str
    progress: int
    started: str | msgspec.UnsetType = msgspec.UNSET
    state: MilitaryCampaignsDetailCampaignStateEnum


class GetMilitaryCampaignsListingResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetMilitaryCampaignsListing."""

    campaigns: list[MilitaryCampaignsDetailCampaign]


class MilitaryCampaignsObjectivesDetailParticipants(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetMilitaryCampaignsObjectivesDetail."""

    committed: int
    contributors: int
    total: int


type GetMilitaryCampaignsObjectivesDetailResponseStateEnum = Literal[
    "Unspecified", "Active", "Completed", "Expired"
]


class GetMilitaryCampaignsObjectivesDetailResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetMilitaryCampaignsObjectivesDetail."""

    finished: str | msgspec.UnsetType = msgspec.UNSET
    id: str
    last_modified: str
    participants: MilitaryCampaignsObjectivesDetailParticipants
    progress: int
    started: str | msgspec.UnsetType = msgspec.UNSET
    state: GetMilitaryCampaignsObjectivesDetailResponseStateEnum


type MilitaryCampaignsObjectivesDetailObjectiveStateEnum = Literal[
    "Unspecified", "Active", "Completed", "Expired"
]


class MilitaryCampaignsObjectivesDetailObjective(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetMilitaryCampaignsObjectivesListing."""

    finished: str | msgspec.UnsetType = msgspec.UNSET
    id: str
    last_modified: str
    participants: MilitaryCampaignsObjectivesDetailParticipants
    progress: int
    started: str | msgspec.UnsetType = msgspec.UNSET
    state: MilitaryCampaignsObjectivesDetailObjectiveStateEnum


class GetMilitaryCampaignsObjectivesListingResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetMilitaryCampaignsObjectivesListing."""

    cursor: Cursor | msgspec.UnsetType = msgspec.UNSET
    objectives: list[MilitaryCampaignsObjectivesDetailObjective]


__all__ = [
    "CharactersMilitaryCampaignsObjectivesParticipationCharacterobjective",
    "Cursor",
    "GetCharactersMilitaryCampaignsObjectivesListingResponse",
    "GetCharactersMilitaryCampaignsObjectivesParticipationResponse",
    "GetMilitaryCampaignsDetailResponse",
    "GetMilitaryCampaignsDetailResponseStateEnum",
    "GetMilitaryCampaignsListingResponse",
    "GetMilitaryCampaignsObjectivesDetailResponse",
    "GetMilitaryCampaignsObjectivesDetailResponseStateEnum",
    "GetMilitaryCampaignsObjectivesListingResponse",
    "MilitaryCampaignsDetailCampaign",
    "MilitaryCampaignsDetailCampaignStateEnum",
    "MilitaryCampaignsObjectivesDetailObjective",
    "MilitaryCampaignsObjectivesDetailObjectiveStateEnum",
    "MilitaryCampaignsObjectivesDetailParticipants",
]
