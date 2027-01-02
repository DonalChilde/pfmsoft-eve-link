"""Generated response validators for the Calendar tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import calendar as _models_calendar


def validate_get_characters_character_id_calendar_event_id_attendees(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_calendar.GetCharactersCharacterIdCalendarEventIdAttendeesResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdCalendarEventIdAttendees.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_calendar.GetCharactersCharacterIdCalendarEventIdAttendeesResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdCalendarEventIdAttendees",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "description": "List of attendees for a given event",
                "items": {
                    "description": "character_id and response of an attendee",
                    "properties": {
                        "character_id": {"format": "int64", "type": "integer"},
                        "event_response": {
                            "enum": [
                                "declined",
                                "not_responded",
                                "accepted",
                                "tentative",
                            ],
                            "type": "string",
                        },
                    },
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_calendar.GetCharactersCharacterIdCalendarEventIdAttendeesResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_calendar_event_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_calendar.GetCharactersCharacterIdCalendarEventIdResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdCalendarEventId.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_calendar.GetCharactersCharacterIdCalendarEventIdResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdCalendarEventId",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "description": "Full details of a specific event",
                "properties": {
                    "date": {"format": "date-time", "type": "string"},
                    "duration": {
                        "description": "Length in minutes",
                        "format": "int64",
                        "type": "integer",
                    },
                    "event_id": {"format": "int64", "type": "integer"},
                    "importance": {"format": "int64", "type": "integer"},
                    "owner_id": {"format": "int64", "type": "integer"},
                    "owner_name": {"type": "string"},
                    "owner_type": {
                        "enum": [
                            "eve_server",
                            "corporation",
                            "faction",
                            "character",
                            "alliance",
                        ],
                        "type": "string",
                    },
                    "response": {"type": "string"},
                    "text": {"type": "string"},
                    "title": {"type": "string"},
                },
                "required": [
                    "event_id",
                    "owner_id",
                    "owner_name",
                    "date",
                    "title",
                    "duration",
                    "importance",
                    "response",
                    "text",
                    "owner_type",
                ],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_calendar.GetCharactersCharacterIdCalendarEventIdResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_calendar(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_calendar.GetCharactersCharacterIdCalendarResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdCalendar.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_calendar.GetCharactersCharacterIdCalendarResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdCalendar",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "description": "Up to 50 events from now or the event you requested",
                "items": {
                    "description": "event",
                    "properties": {
                        "event_date": {"format": "date-time", "type": "string"},
                        "event_id": {"format": "int64", "type": "integer"},
                        "event_response": {
                            "enum": [
                                "declined",
                                "not_responded",
                                "accepted",
                                "tentative",
                            ],
                            "type": "string",
                        },
                        "importance": {"format": "int64", "type": "integer"},
                        "title": {"type": "string"},
                    },
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_calendar.GetCharactersCharacterIdCalendarResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_put_characters_character_id_calendar_event_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_calendar.PutCharactersCharacterIdCalendarEventIdResponse]
    | ValidationFailure
):
    """Validate successful responses for PutCharactersCharacterIdCalendarEventId.

    Success response shapes:
    - 204: no body - Event updated
    """
    result: (
        ValidatedSuccess[
            _models_calendar.PutCharactersCharacterIdCalendarEventIdResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PutCharactersCharacterIdCalendarEventId",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_characters_character_id_calendar",
    "validate_get_characters_character_id_calendar_event_id",
    "validate_get_characters_character_id_calendar_event_id_attendees",
    "validate_put_characters_character_id_calendar_event_id",
]
