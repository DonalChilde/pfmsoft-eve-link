"""Generated response models for Freelance Jobs.

FreelanceJobsDetailConfiguration.parameters is represented as a string-keyed map of objects; object contents and oneOf variants are not validated.
"""

from typing import Literal

import msgspec


class FreelanceJobsDetailProgress(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersFreelanceJobsListing."""

    current: int
    desired: int


class FreelanceJobsDetailReward(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersFreelanceJobsListing."""

    initial: float
    remaining: float


type FreelanceJobsDetailFreelancejobStateEnum = Literal[
    "Unspecified", "Active", "Closed", "Completed", "Expired", "Deleted"
]


class FreelanceJobsDetailFreelancejob(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersFreelanceJobsListing."""

    id: str
    last_modified: str
    name: str
    progress: FreelanceJobsDetailProgress
    reward: FreelanceJobsDetailReward | msgspec.UnsetType = msgspec.UNSET
    state: FreelanceJobsDetailFreelancejobStateEnum


class GetCharactersFreelanceJobsListingResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersFreelanceJobsListing."""

    freelance_jobs: list[FreelanceJobsDetailFreelancejob]


type GetCharactersFreelanceJobsParticipationResponseStateEnum = Literal[
    "Unspecified", "Committed", "Kicked", "Resigned"
]


class GetCharactersFreelanceJobsParticipationResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersFreelanceJobsParticipation."""

    contributed: int
    last_modified: str
    state: GetCharactersFreelanceJobsParticipationResponseStateEnum


class Cursor(msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True):
    """Response object for GetCorporationsFreelanceJobsListing."""

    after: str | msgspec.UnsetType = msgspec.UNSET
    before: str | msgspec.UnsetType = msgspec.UNSET


class GetCorporationsFreelanceJobsListingResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsFreelanceJobsListing."""

    cursor: Cursor | msgspec.UnsetType = msgspec.UNSET
    freelance_jobs: list[FreelanceJobsDetailFreelancejob]


type CorporationsFreelanceJobsParticipantsParticipantStateEnum = Literal[
    "Unspecified", "Committed", "Kicked", "Resigned"
]


class CorporationsFreelanceJobsParticipantsParticipant(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsFreelanceJobsParticipants."""

    contributed: int
    id: int
    name: str
    state: CorporationsFreelanceJobsParticipantsParticipantStateEnum


class GetCorporationsFreelanceJobsParticipantsResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsFreelanceJobsParticipants."""

    cursor: Cursor | msgspec.UnsetType = msgspec.UNSET
    participants: list[CorporationsFreelanceJobsParticipantsParticipant]


class FreelanceJobsDetailBroadcastlocations(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFreelanceJobsDetail."""

    id: int
    name: str


class FreelanceJobsDetailRestrictions(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFreelanceJobsDetail."""

    maximum_age: int | msgspec.UnsetType = msgspec.UNSET
    minimum_age: int | msgspec.UnsetType = msgspec.UNSET


class FreelanceJobsDetailAccessandvisibility(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFreelanceJobsDetail."""

    acl_protected: bool
    broadcast_locations: (
        list[FreelanceJobsDetailBroadcastlocations] | msgspec.UnsetType
    ) = msgspec.UNSET
    restrictions: FreelanceJobsDetailRestrictions | msgspec.UnsetType = msgspec.UNSET


class FreelanceJobsDetailConfiguration(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFreelanceJobsDetail."""

    method: str
    parameters: dict[str, dict[str, object]]
    version: int


class FreelanceJobsDetailContribution(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFreelanceJobsDetail."""

    contribution_per_participant_limit: int | msgspec.UnsetType = msgspec.UNSET
    max_committed_participants: int
    reward_per_contribution: float | msgspec.UnsetType = msgspec.UNSET
    submission_limit: int | msgspec.UnsetType = msgspec.UNSET
    submission_multiplier: float | msgspec.UnsetType = msgspec.UNSET


type FreelanceJobsDetailDetailsCareerEnum = Literal[
    "Unspecified", "Explorer", "Industrialist", "Enforcer", "Soldier of Fortune"
]


class FreelanceJobsDetailCreatorcharacter(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFreelanceJobsDetail."""

    id: int
    name: str


class FreelanceJobsDetailCreatorcorporation(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFreelanceJobsDetail."""

    id: int
    name: str


class FreelanceJobsDetailCreator(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFreelanceJobsDetail."""

    character: FreelanceJobsDetailCreatorcharacter
    corporation: FreelanceJobsDetailCreatorcorporation


class FreelanceJobsDetailDetails(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFreelanceJobsDetail."""

    career: FreelanceJobsDetailDetailsCareerEnum
    created: str
    creator: FreelanceJobsDetailCreator
    description: str
    expires: str | msgspec.UnsetType = msgspec.UNSET
    finished: str | msgspec.UnsetType = msgspec.UNSET


type GetFreelanceJobsDetailResponseStateEnum = Literal[
    "Unspecified", "Active", "Closed", "Completed", "Expired", "Deleted"
]


class GetFreelanceJobsDetailResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFreelanceJobsDetail."""

    access_and_visibility: FreelanceJobsDetailAccessandvisibility
    configuration: FreelanceJobsDetailConfiguration
    contribution: FreelanceJobsDetailContribution | msgspec.UnsetType = msgspec.UNSET
    details: FreelanceJobsDetailDetails
    id: str
    last_modified: str
    name: str
    progress: FreelanceJobsDetailProgress
    reward: FreelanceJobsDetailReward | msgspec.UnsetType = msgspec.UNSET
    state: GetFreelanceJobsDetailResponseStateEnum


class GetFreelanceJobsListingResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFreelanceJobsListing."""

    cursor: Cursor | msgspec.UnsetType = msgspec.UNSET
    freelance_jobs: list[FreelanceJobsDetailFreelancejob]


__all__ = [
    "CorporationsFreelanceJobsParticipantsParticipant",
    "CorporationsFreelanceJobsParticipantsParticipantStateEnum",
    "Cursor",
    "FreelanceJobsDetailAccessandvisibility",
    "FreelanceJobsDetailBroadcastlocations",
    "FreelanceJobsDetailConfiguration",
    "FreelanceJobsDetailContribution",
    "FreelanceJobsDetailCreator",
    "FreelanceJobsDetailCreatorcharacter",
    "FreelanceJobsDetailCreatorcorporation",
    "FreelanceJobsDetailDetails",
    "FreelanceJobsDetailDetailsCareerEnum",
    "FreelanceJobsDetailFreelancejob",
    "FreelanceJobsDetailFreelancejobStateEnum",
    "FreelanceJobsDetailProgress",
    "FreelanceJobsDetailRestrictions",
    "FreelanceJobsDetailReward",
    "GetCharactersFreelanceJobsListingResponse",
    "GetCharactersFreelanceJobsParticipationResponse",
    "GetCharactersFreelanceJobsParticipationResponseStateEnum",
    "GetCorporationsFreelanceJobsListingResponse",
    "GetCorporationsFreelanceJobsParticipantsResponse",
    "GetFreelanceJobsDetailResponse",
    "GetFreelanceJobsDetailResponseStateEnum",
    "GetFreelanceJobsListingResponse",
]
