"""Generated response validators for the Freelance Jobs tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import freelance_jobs as _models_freelance_jobs


def validate_get_characters_freelance_jobs_listing(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_freelance_jobs.GetCharactersFreelanceJobsListingResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersFreelanceJobsListing.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_freelance_jobs.GetCharactersFreelanceJobsListingResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersFreelanceJobsListing",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "freelance_jobs": {
                        "description": "List of freelance jobs",
                        "items": {
                            "properties": {
                                "id": {
                                    "examples": [
                                        "3868eaed-8278-4cb7-9709-7d7de9c20dc7"
                                    ],
                                    "format": "uuid",
                                    "type": "string",
                                    "x-common-model": "true",
                                },
                                "last_modified": {
                                    "description": "Job's last modified",
                                    "examples": ["2025-11-01T00:00:00Z"],
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "name": {
                                    "description": "Job's name",
                                    "examples": ["Freelance Job Name"],
                                    "type": "string",
                                },
                                "progress": {
                                    "properties": {
                                        "current": {
                                            "description": "Current progress",
                                            "examples": [50],
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "desired": {
                                            "description": "Desired progress",
                                            "examples": [100],
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "required": ["current", "desired"],
                                    "type": "object",
                                },
                                "reward": {
                                    "properties": {
                                        "initial": {
                                            "description": "Original amount of ISK that was reserved for this freelance job",
                                            "examples": [12345.5],
                                            "format": "double",
                                            "type": "number",
                                        },
                                        "remaining": {
                                            "description": "Remaining ISK to be awarded",
                                            "examples": [5432.1],
                                            "format": "double",
                                            "type": "number",
                                        },
                                    },
                                    "required": ["initial", "remaining"],
                                    "type": "object",
                                },
                                "state": {
                                    "description": "Job's state",
                                    "enum": [
                                        "Unspecified",
                                        "Active",
                                        "Closed",
                                        "Completed",
                                        "Expired",
                                        "Deleted",
                                    ],
                                    "examples": ["Active"],
                                    "type": "string",
                                    "x-enum-descriptions": [
                                        "An unspecified state",
                                        "Active and accepting contributions",
                                        "Closed",
                                        "Completed",
                                        "Expired",
                                        "Deleted and the details are no longer available",
                                    ],
                                },
                            },
                            "required": [
                                "id",
                                "name",
                                "state",
                                "last_modified",
                                "progress",
                            ],
                            "type": "object",
                        },
                        "type": "array",
                    }
                },
                "required": ["freelance_jobs"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_freelance_jobs.GetCharactersFreelanceJobsListingResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_freelance_jobs_participation(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_freelance_jobs.GetCharactersFreelanceJobsParticipationResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersFreelanceJobsParticipation.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_freelance_jobs.GetCharactersFreelanceJobsParticipationResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersFreelanceJobsParticipation",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "contributed": {
                        "description": "Your contribution",
                        "examples": [100],
                        "format": "int64",
                        "type": "integer",
                    },
                    "last_modified": {
                        "description": "Moment this information was last modified",
                        "examples": ["2025-11-01T00:00:00Z"],
                        "format": "date-time",
                        "type": "string",
                    },
                    "state": {
                        "description": "Your participation status",
                        "enum": ["Unspecified", "Committed", "Kicked", "Resigned"],
                        "examples": ["Committed"],
                        "type": "string",
                        "x-enum-descriptions": [
                            "An unspecified state",
                            "Active and accepting contributions",
                            "Kicked from the project",
                            "Resigned from the project",
                        ],
                    },
                },
                "required": ["state", "contributed", "last_modified"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_freelance_jobs.GetCharactersFreelanceJobsParticipationResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_freelance_jobs_listing(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_freelance_jobs.GetCorporationsFreelanceJobsListingResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsFreelanceJobsListing.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_freelance_jobs.GetCorporationsFreelanceJobsListingResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsFreelanceJobsListing",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "cursor": {
                        "properties": {
                            "after": {
                                "description": "Cursor to use as 'after' in your next request, to continue walking forwards in time.",
                                "type": "string",
                            },
                            "before": {
                                "description": "Cursor to use as 'before' in your next request, to continue walking backwards in time.",
                                "type": "string",
                            },
                        },
                        "type": "object",
                    },
                    "freelance_jobs": {
                        "description": "List of freelance jobs",
                        "items": {
                            "properties": {
                                "id": {
                                    "examples": [
                                        "3868eaed-8278-4cb7-9709-7d7de9c20dc7"
                                    ],
                                    "format": "uuid",
                                    "type": "string",
                                    "x-common-model": "true",
                                },
                                "last_modified": {
                                    "description": "Job's last modified",
                                    "examples": ["2025-11-01T00:00:00Z"],
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "name": {
                                    "description": "Job's name",
                                    "examples": ["Freelance Job Name"],
                                    "type": "string",
                                },
                                "progress": {
                                    "properties": {
                                        "current": {
                                            "description": "Current progress",
                                            "examples": [50],
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "desired": {
                                            "description": "Desired progress",
                                            "examples": [100],
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "required": ["current", "desired"],
                                    "type": "object",
                                },
                                "reward": {
                                    "properties": {
                                        "initial": {
                                            "description": "Original amount of ISK that was reserved for this freelance job",
                                            "examples": [12345.5],
                                            "format": "double",
                                            "type": "number",
                                        },
                                        "remaining": {
                                            "description": "Remaining ISK to be awarded",
                                            "examples": [5432.1],
                                            "format": "double",
                                            "type": "number",
                                        },
                                    },
                                    "required": ["initial", "remaining"],
                                    "type": "object",
                                },
                                "state": {
                                    "description": "Job's state",
                                    "enum": [
                                        "Unspecified",
                                        "Active",
                                        "Closed",
                                        "Completed",
                                        "Expired",
                                        "Deleted",
                                    ],
                                    "examples": ["Active"],
                                    "type": "string",
                                    "x-enum-descriptions": [
                                        "An unspecified state",
                                        "Active and accepting contributions",
                                        "Closed",
                                        "Completed",
                                        "Expired",
                                        "Deleted and the details are no longer available",
                                    ],
                                },
                            },
                            "required": [
                                "id",
                                "name",
                                "state",
                                "last_modified",
                                "progress",
                            ],
                            "type": "object",
                        },
                        "type": "array",
                    },
                },
                "required": ["freelance_jobs"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_freelance_jobs.GetCorporationsFreelanceJobsListingResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_freelance_jobs_participants(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_freelance_jobs.GetCorporationsFreelanceJobsParticipantsResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsFreelanceJobsParticipants.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_freelance_jobs.GetCorporationsFreelanceJobsParticipantsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsFreelanceJobsParticipants",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "cursor": {
                        "properties": {
                            "after": {
                                "description": "Cursor to use as 'after' in your next request, to continue walking forwards in time.",
                                "type": "string",
                            },
                            "before": {
                                "description": "Cursor to use as 'before' in your next request, to continue walking backwards in time.",
                                "type": "string",
                            },
                        },
                        "type": "object",
                    },
                    "participants": {
                        "description": "List of participants",
                        "items": {
                            "properties": {
                                "contributed": {
                                    "description": "Participant's contributed progress",
                                    "examples": [100],
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "id": {
                                    "examples": [90000001],
                                    "format": "int64",
                                    "type": "integer",
                                    "x-common-model": "true",
                                },
                                "name": {
                                    "description": "Participant's name",
                                    "examples": ["Participant Name"],
                                    "type": "string",
                                },
                                "state": {
                                    "description": "Participant's state",
                                    "enum": [
                                        "Unspecified",
                                        "Committed",
                                        "Kicked",
                                        "Resigned",
                                    ],
                                    "examples": ["Committed"],
                                    "type": "string",
                                    "x-enum-descriptions": [
                                        "An unspecified state",
                                        "Active and accepting contributions",
                                        "Kicked from the project",
                                        "Resigned from the project",
                                    ],
                                },
                            },
                            "required": ["id", "name", "state", "contributed"],
                            "type": "object",
                        },
                        "type": "array",
                    },
                },
                "required": ["participants"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_freelance_jobs.GetCorporationsFreelanceJobsParticipantsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_freelance_jobs_detail(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_freelance_jobs.GetFreelanceJobsDetailResponse]
    | ValidationFailure
):
    """Validate successful responses for GetFreelanceJobsDetail.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_freelance_jobs.GetFreelanceJobsDetailResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetFreelanceJobsDetail",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "access_and_visibility": {
                        "properties": {
                            "acl_protected": {
                                "description": "Whether the job is protected by an ACL",
                                "examples": [False],
                                "type": "boolean",
                            },
                            "broadcast_locations": {
                                "description": "Solar systems where the job is broadcast",
                                "items": {
                                    "properties": {
                                        "id": {
                                            "examples": [30000001],
                                            "format": "int64",
                                            "type": "integer",
                                            "x-common-model": "true",
                                        },
                                        "name": {
                                            "description": "Solar system name",
                                            "examples": ["Jita"],
                                            "type": "string",
                                        },
                                    },
                                    "required": ["id", "name"],
                                    "type": "object",
                                },
                                "type": "array",
                            },
                            "restrictions": {
                                "properties": {
                                    "maximum_age": {
                                        "description": "Maximum age of the participant, in days",
                                        "examples": [100],
                                        "format": "int64",
                                        "type": "integer",
                                    },
                                    "minimum_age": {
                                        "description": "Minimum age of the participant, in days",
                                        "examples": [10],
                                        "format": "int64",
                                        "type": "integer",
                                    },
                                },
                                "type": "object",
                            },
                        },
                        "required": ["acl_protected"],
                        "type": "object",
                    },
                    "configuration": {
                        "properties": {
                            "method": {
                                "description": "Contribution method (see SDE for valid values)",
                                "examples": ["BoostShield"],
                                "type": "string",
                            },
                            "parameters": {
                                "additionalProperties": {
                                    "oneOf": [
                                        {
                                            "properties": {
                                                "matcher": {
                                                    "properties": {
                                                        "values": {
                                                            "description": "Value type(s) and their value(s)",
                                                            "items": {
                                                                "properties": {
                                                                    "value_type": {
                                                                        "description": "Type of the value(s)",
                                                                        "examples": [
                                                                            "solarsystem"
                                                                        ],
                                                                        "type": "string",
                                                                    },
                                                                    "values": {
                                                                        "description": "Value(s) of this type",
                                                                        "examples": [
                                                                            ["30001401"]
                                                                        ],
                                                                        "items": {
                                                                            "type": "string"
                                                                        },
                                                                        "type": "array",
                                                                    },
                                                                },
                                                                "required": [
                                                                    "value_type",
                                                                    "values",
                                                                ],
                                                                "type": "object",
                                                            },
                                                            "type": "array",
                                                        }
                                                    },
                                                    "required": ["values"],
                                                    "type": "object",
                                                }
                                            },
                                            "title": "matcher",
                                            "type": "object",
                                        },
                                        {
                                            "properties": {
                                                "options": {
                                                    "properties": {
                                                        "selected": {
                                                            "description": "Selected value(s)",
                                                            "examples": [
                                                                ["self", "corporation"]
                                                            ],
                                                            "items": {"type": "string"},
                                                            "type": "array",
                                                        }
                                                    },
                                                    "required": ["selected"],
                                                    "type": "object",
                                                }
                                            },
                                            "title": "options",
                                            "type": "object",
                                        },
                                        {
                                            "properties": {
                                                "boolean": {
                                                    "properties": {
                                                        "value": {
                                                            "description": "Boolean value",
                                                            "examples": [True],
                                                            "type": "boolean",
                                                        }
                                                    },
                                                    "required": ["value"],
                                                    "type": "object",
                                                }
                                            },
                                            "title": "boolean",
                                            "type": "object",
                                        },
                                        {
                                            "properties": {
                                                "corporation_item_delivery": {
                                                    "properties": {
                                                        "corporation_office_location": {
                                                            "properties": {
                                                                "values": {
                                                                    "description": "Value type(s) and their value(s)",
                                                                    "items": {
                                                                        "properties": {
                                                                            "value_type": {
                                                                                "description": "Type of the value(s)",
                                                                                "examples": [
                                                                                    "solarsystem"
                                                                                ],
                                                                                "type": "string",
                                                                            },
                                                                            "values": {
                                                                                "description": "Value(s) of this type",
                                                                                "examples": [
                                                                                    [
                                                                                        "30001401"
                                                                                    ]
                                                                                ],
                                                                                "items": {
                                                                                    "type": "string"
                                                                                },
                                                                                "type": "array",
                                                                            },
                                                                        },
                                                                        "required": [
                                                                            "value_type",
                                                                            "values",
                                                                        ],
                                                                        "type": "object",
                                                                    },
                                                                    "type": "array",
                                                                }
                                                            },
                                                            "required": ["values"],
                                                            "type": "object",
                                                        },
                                                        "item_type": {
                                                            "properties": {
                                                                "values": {
                                                                    "description": "Value type(s) and their value(s)",
                                                                    "items": {
                                                                        "properties": {
                                                                            "value_type": {
                                                                                "description": "Type of the value(s)",
                                                                                "examples": [
                                                                                    "solarsystem"
                                                                                ],
                                                                                "type": "string",
                                                                            },
                                                                            "values": {
                                                                                "description": "Value(s) of this type",
                                                                                "examples": [
                                                                                    [
                                                                                        "30001401"
                                                                                    ]
                                                                                ],
                                                                                "items": {
                                                                                    "type": "string"
                                                                                },
                                                                                "type": "array",
                                                                            },
                                                                        },
                                                                        "required": [
                                                                            "value_type",
                                                                            "values",
                                                                        ],
                                                                        "type": "object",
                                                                    },
                                                                    "type": "array",
                                                                }
                                                            },
                                                            "required": ["values"],
                                                            "type": "object",
                                                        },
                                                    },
                                                    "required": [
                                                        "item_type",
                                                        "corporation_office_location",
                                                    ],
                                                    "type": "object",
                                                }
                                            },
                                            "title": "corporation_item_delivery",
                                            "type": "object",
                                        },
                                    ]
                                },
                                "description": "Parameter values (see SDE for parameter definition)",
                                "type": "object",
                            },
                            "version": {
                                "description": "Version of parameter definition used",
                                "examples": [1],
                                "format": "int64",
                                "type": "integer",
                            },
                        },
                        "required": ["version", "parameters", "method"],
                        "type": "object",
                    },
                    "contribution": {
                        "properties": {
                            "contribution_per_participant_limit": {
                                "description": "Limit on the contribution of the individual participant",
                                "examples": [1000],
                                "format": "int64",
                                "type": "integer",
                            },
                            "max_committed_participants": {
                                "description": "Maximum number of participants that can commit to this job",
                                "examples": [10000],
                                "format": "int64",
                                "type": "integer",
                            },
                            "reward_per_contribution": {
                                "description": "ISK reward per contribution",
                                "examples": [123.5],
                                "format": "double",
                                "type": "number",
                            },
                            "submission_limit": {
                                "description": "Limit on amount of contribution per submission",
                                "examples": [100],
                                "format": "int64",
                                "type": "integer",
                            },
                            "submission_multiplier": {
                                "description": "Multiplier towards progress per contribution",
                                "examples": [1.5],
                                "format": "double",
                                "type": "number",
                            },
                        },
                        "required": ["max_committed_participants"],
                        "type": "object",
                    },
                    "details": {
                        "properties": {
                            "career": {
                                "description": "Assigned career path",
                                "enum": [
                                    "Unspecified",
                                    "Explorer",
                                    "Industrialist",
                                    "Enforcer",
                                    "Soldier of Fortune",
                                ],
                                "examples": ["Explorer"],
                                "type": "string",
                                "x-enum-descriptions": [
                                    "An unspecified career",
                                    "Explorer career",
                                    "Industrialist career",
                                    "Enforcer career",
                                    "Soldier of Fortune career",
                                ],
                            },
                            "created": {
                                "description": "Moment this freelance job was created",
                                "examples": ["2025-11-01T00:00:00Z"],
                                "format": "date-time",
                                "type": "string",
                            },
                            "creator": {
                                "properties": {
                                    "character": {
                                        "properties": {
                                            "id": {
                                                "examples": [90000001],
                                                "format": "int64",
                                                "type": "integer",
                                                "x-common-model": "true",
                                            },
                                            "name": {
                                                "description": "Character name",
                                                "examples": ["Creator Name"],
                                                "type": "string",
                                            },
                                        },
                                        "required": ["id", "name"],
                                        "type": "object",
                                    },
                                    "corporation": {
                                        "properties": {
                                            "id": {
                                                "examples": [98777771],
                                                "format": "int64",
                                                "type": "integer",
                                                "x-common-model": "true",
                                            },
                                            "name": {
                                                "description": "Corporation name",
                                                "examples": ["Creator Corporation"],
                                                "type": "string",
                                            },
                                        },
                                        "required": ["id", "name"],
                                        "type": "object",
                                    },
                                },
                                "required": ["character", "corporation"],
                                "type": "object",
                            },
                            "description": {
                                "description": "Description",
                                "examples": ["Freelance Job Description"],
                                "type": "string",
                            },
                            "expires": {
                                "description": "Moment this freelance job expires",
                                "examples": ["2025-11-01T00:01:00Z"],
                                "format": "date-time",
                                "type": "string",
                            },
                            "finished": {
                                "description": "Moment this freelance job transitioned to a non-active state",
                                "examples": ["2025-11-01T00:00:00Z"],
                                "format": "date-time",
                                "type": "string",
                            },
                        },
                        "required": ["description", "career", "created", "creator"],
                        "type": "object",
                    },
                    "id": {
                        "examples": ["3868eaed-8278-4cb7-9709-7d7de9c20dc7"],
                        "format": "uuid",
                        "type": "string",
                        "x-common-model": "true",
                    },
                    "last_modified": {
                        "description": "Job's last modified",
                        "examples": ["2025-11-01T00:00:00Z"],
                        "format": "date-time",
                        "type": "string",
                    },
                    "name": {
                        "description": "Job's name",
                        "examples": ["Freelance Job Name"],
                        "type": "string",
                    },
                    "progress": {
                        "properties": {
                            "current": {
                                "description": "Current progress",
                                "examples": [50],
                                "format": "int64",
                                "type": "integer",
                            },
                            "desired": {
                                "description": "Desired progress",
                                "examples": [100],
                                "format": "int64",
                                "type": "integer",
                            },
                        },
                        "required": ["current", "desired"],
                        "type": "object",
                    },
                    "reward": {
                        "properties": {
                            "initial": {
                                "description": "Original amount of ISK that was reserved for this freelance job",
                                "examples": [12345.5],
                                "format": "double",
                                "type": "number",
                            },
                            "remaining": {
                                "description": "Remaining ISK to be awarded",
                                "examples": [5432.1],
                                "format": "double",
                                "type": "number",
                            },
                        },
                        "required": ["initial", "remaining"],
                        "type": "object",
                    },
                    "state": {
                        "description": "Job's state",
                        "enum": [
                            "Unspecified",
                            "Active",
                            "Closed",
                            "Completed",
                            "Expired",
                            "Deleted",
                        ],
                        "examples": ["Active"],
                        "type": "string",
                        "x-enum-descriptions": [
                            "An unspecified state",
                            "Active and accepting contributions",
                            "Closed",
                            "Completed",
                            "Expired",
                            "Deleted and the details are no longer available",
                        ],
                    },
                },
                "required": [
                    "details",
                    "configuration",
                    "access_and_visibility",
                    "id",
                    "name",
                    "state",
                    "last_modified",
                    "progress",
                ],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_freelance_jobs.GetFreelanceJobsDetailResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_freelance_jobs_listing(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_freelance_jobs.GetFreelanceJobsListingResponse]
    | ValidationFailure
):
    """Validate successful responses for GetFreelanceJobsListing.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_freelance_jobs.GetFreelanceJobsListingResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetFreelanceJobsListing",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "cursor": {
                        "properties": {
                            "after": {
                                "description": "Cursor to use as 'after' in your next request, to continue walking forwards in time.",
                                "type": "string",
                            },
                            "before": {
                                "description": "Cursor to use as 'before' in your next request, to continue walking backwards in time.",
                                "type": "string",
                            },
                        },
                        "type": "object",
                    },
                    "freelance_jobs": {
                        "description": "List of freelance jobs",
                        "items": {
                            "properties": {
                                "id": {
                                    "examples": [
                                        "3868eaed-8278-4cb7-9709-7d7de9c20dc7"
                                    ],
                                    "format": "uuid",
                                    "type": "string",
                                    "x-common-model": "true",
                                },
                                "last_modified": {
                                    "description": "Job's last modified",
                                    "examples": ["2025-11-01T00:00:00Z"],
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "name": {
                                    "description": "Job's name",
                                    "examples": ["Freelance Job Name"],
                                    "type": "string",
                                },
                                "progress": {
                                    "properties": {
                                        "current": {
                                            "description": "Current progress",
                                            "examples": [50],
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "desired": {
                                            "description": "Desired progress",
                                            "examples": [100],
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "required": ["current", "desired"],
                                    "type": "object",
                                },
                                "reward": {
                                    "properties": {
                                        "initial": {
                                            "description": "Original amount of ISK that was reserved for this freelance job",
                                            "examples": [12345.5],
                                            "format": "double",
                                            "type": "number",
                                        },
                                        "remaining": {
                                            "description": "Remaining ISK to be awarded",
                                            "examples": [5432.1],
                                            "format": "double",
                                            "type": "number",
                                        },
                                    },
                                    "required": ["initial", "remaining"],
                                    "type": "object",
                                },
                                "state": {
                                    "description": "Job's state",
                                    "enum": [
                                        "Unspecified",
                                        "Active",
                                        "Closed",
                                        "Completed",
                                        "Expired",
                                        "Deleted",
                                    ],
                                    "examples": ["Active"],
                                    "type": "string",
                                    "x-enum-descriptions": [
                                        "An unspecified state",
                                        "Active and accepting contributions",
                                        "Closed",
                                        "Completed",
                                        "Expired",
                                        "Deleted and the details are no longer available",
                                    ],
                                },
                            },
                            "required": [
                                "id",
                                "name",
                                "state",
                                "last_modified",
                                "progress",
                            ],
                            "type": "object",
                        },
                        "type": "array",
                    },
                },
                "required": ["freelance_jobs"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_freelance_jobs.GetFreelanceJobsListingResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_characters_freelance_jobs_listing",
    "validate_get_characters_freelance_jobs_participation",
    "validate_get_corporations_freelance_jobs_listing",
    "validate_get_corporations_freelance_jobs_participants",
    "validate_get_freelance_jobs_detail",
    "validate_get_freelance_jobs_listing",
]
