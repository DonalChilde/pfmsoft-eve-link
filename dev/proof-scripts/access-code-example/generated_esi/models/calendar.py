"""Generated response models for Calendar."""

from typing import Literal

import msgspec

type GetCharactersCharacterIdCalendarEventIdAttendeesResponseItemEventResponseEnum = (
    Literal["declined", "not_responded", "accepted", "tentative"]
)


class GetCharactersCharacterIdCalendarEventIdAttendeesResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdCalendarEventIdAttendees.

    character_id and response of an attendee
    """

    character_id: int | msgspec.UnsetType = msgspec.UNSET
    event_response: (
        GetCharactersCharacterIdCalendarEventIdAttendeesResponseItemEventResponseEnum
        | msgspec.UnsetType
    ) = msgspec.UNSET


type GetCharactersCharacterIdCalendarEventIdAttendeesResponse = list[
    GetCharactersCharacterIdCalendarEventIdAttendeesResponseItem
]

type GetCharactersCharacterIdCalendarEventIdResponseOwnerTypeEnum = Literal[
    "eve_server", "corporation", "faction", "character", "alliance"
]


class GetCharactersCharacterIdCalendarEventIdResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdCalendarEventId.

    Full details of a specific event
    """

    date: str
    duration: int
    event_id: int
    importance: int
    owner_id: int
    owner_name: str
    owner_type: GetCharactersCharacterIdCalendarEventIdResponseOwnerTypeEnum
    response: str
    text: str
    title: str


type GetCharactersCharacterIdCalendarResponseItemEventResponseEnum = Literal[
    "declined", "not_responded", "accepted", "tentative"
]


class GetCharactersCharacterIdCalendarResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdCalendar.

    event
    """

    event_date: str | msgspec.UnsetType = msgspec.UNSET
    event_id: int | msgspec.UnsetType = msgspec.UNSET
    event_response: (
        GetCharactersCharacterIdCalendarResponseItemEventResponseEnum
        | msgspec.UnsetType
    ) = msgspec.UNSET
    importance: int | msgspec.UnsetType = msgspec.UNSET
    title: str | msgspec.UnsetType = msgspec.UNSET


type GetCharactersCharacterIdCalendarResponse = list[
    GetCharactersCharacterIdCalendarResponseItem
]

type PutCharactersCharacterIdCalendarEventIdResponse = None

__all__ = [
    "GetCharactersCharacterIdCalendarEventIdAttendeesResponse",
    "GetCharactersCharacterIdCalendarEventIdAttendeesResponseItem",
    "GetCharactersCharacterIdCalendarEventIdAttendeesResponseItemEventResponseEnum",
    "GetCharactersCharacterIdCalendarEventIdResponse",
    "GetCharactersCharacterIdCalendarEventIdResponseOwnerTypeEnum",
    "GetCharactersCharacterIdCalendarResponse",
    "GetCharactersCharacterIdCalendarResponseItem",
    "GetCharactersCharacterIdCalendarResponseItemEventResponseEnum",
    "PutCharactersCharacterIdCalendarEventIdResponse",
]
