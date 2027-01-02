"""Generated response validators for the Military Campaigns tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import military_campaigns as _models_military_campaigns


def validate_get_characters_military_campaigns_objectives_listing(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_military_campaigns.GetCharactersMilitaryCampaignsObjectivesListingResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersMilitaryCampaignsObjectivesListing.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_military_campaigns.GetCharactersMilitaryCampaignsObjectivesListingResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersMilitaryCampaignsObjectivesListing",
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
                    "objectives": {
                        "description": "List of military campaign objectives",
                        "items": {
                            "properties": {
                                "campaign_id": {
                                    "examples": [
                                        "3868eaed-8278-4cb7-9709-7d7de9c20dc7"
                                    ],
                                    "format": "uuid",
                                    "type": "string",
                                    "x-common-model": "true",
                                },
                                "contributed": {
                                    "description": "The character's cumulative contribution",
                                    "examples": [10],
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "id": {
                                    "examples": [
                                        "3868eaed-8278-4cb7-9709-7d7de9c20dc7"
                                    ],
                                    "format": "uuid",
                                    "type": "string",
                                    "x-common-model": "true",
                                },
                                "is_committed": {
                                    "description": "Whether the character is currently committed to the objective",
                                    "examples": [True],
                                    "type": "boolean",
                                },
                                "last_modified": {
                                    "description": "Moment this information was last modified",
                                    "examples": ["2025-11-01T00:00:00Z"],
                                    "format": "date-time",
                                    "type": "string",
                                },
                            },
                            "required": [
                                "id",
                                "campaign_id",
                                "is_committed",
                                "contributed",
                                "last_modified",
                            ],
                            "type": "object",
                        },
                        "type": "array",
                    },
                },
                "required": ["objectives"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_military_campaigns.GetCharactersMilitaryCampaignsObjectivesListingResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_military_campaigns_objectives_participation(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_military_campaigns.GetCharactersMilitaryCampaignsObjectivesParticipationResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersMilitaryCampaignsObjectivesParticipation.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_military_campaigns.GetCharactersMilitaryCampaignsObjectivesParticipationResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersMilitaryCampaignsObjectivesParticipation",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "campaign_id": {
                        "examples": ["3868eaed-8278-4cb7-9709-7d7de9c20dc7"],
                        "format": "uuid",
                        "type": "string",
                        "x-common-model": "true",
                    },
                    "contributed": {
                        "description": "The character's cumulative contribution",
                        "examples": [10],
                        "format": "int64",
                        "type": "integer",
                    },
                    "id": {
                        "examples": ["3868eaed-8278-4cb7-9709-7d7de9c20dc7"],
                        "format": "uuid",
                        "type": "string",
                        "x-common-model": "true",
                    },
                    "is_committed": {
                        "description": "Whether the character is currently committed to the objective",
                        "examples": [True],
                        "type": "boolean",
                    },
                    "last_modified": {
                        "description": "Moment this information was last modified",
                        "examples": ["2025-11-01T00:00:00Z"],
                        "format": "date-time",
                        "type": "string",
                    },
                },
                "required": [
                    "id",
                    "campaign_id",
                    "is_committed",
                    "contributed",
                    "last_modified",
                ],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_military_campaigns.GetCharactersMilitaryCampaignsObjectivesParticipationResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_military_campaigns_detail(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_military_campaigns.GetMilitaryCampaignsDetailResponse]
    | ValidationFailure
):
    """Validate successful responses for GetMilitaryCampaignsDetail.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_military_campaigns.GetMilitaryCampaignsDetailResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetMilitaryCampaignsDetail",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "finished": {
                        "description": "Moment the campaign transitioned to a non-active state",
                        "examples": ["2025-11-01T00:00:00Z"],
                        "format": "date-time",
                        "type": "string",
                    },
                    "id": {
                        "examples": ["3868eaed-8278-4cb7-9709-7d7de9c20dc7"],
                        "format": "uuid",
                        "type": "string",
                        "x-common-model": "true",
                    },
                    "progress": {
                        "description": "Campaign's progress",
                        "examples": [50],
                        "format": "int64",
                        "type": "integer",
                    },
                    "started": {
                        "description": "Moment the campaign started",
                        "examples": ["2025-11-01T00:00:00Z"],
                        "format": "date-time",
                        "type": "string",
                    },
                    "state": {
                        "description": "Campaign's state",
                        "enum": ["Unspecified", "Active", "Completed", "Expired"],
                        "examples": ["Active"],
                        "type": "string",
                        "x-enum-descriptions": [
                            "An unspecified state",
                            "The campaign is active and accepting contributions",
                            "The campaign met its target before the end date",
                            "The campaign failed to meet its target before the end date",
                        ],
                    },
                },
                "required": ["id", "state", "progress"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_military_campaigns.GetMilitaryCampaignsDetailResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_military_campaigns_listing(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_military_campaigns.GetMilitaryCampaignsListingResponse]
    | ValidationFailure
):
    """Validate successful responses for GetMilitaryCampaignsListing.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_military_campaigns.GetMilitaryCampaignsListingResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetMilitaryCampaignsListing",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "campaigns": {
                        "description": "List of military campaigns",
                        "items": {
                            "properties": {
                                "finished": {
                                    "description": "Moment the campaign transitioned to a non-active state",
                                    "examples": ["2025-11-01T00:00:00Z"],
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "id": {
                                    "examples": [
                                        "3868eaed-8278-4cb7-9709-7d7de9c20dc7"
                                    ],
                                    "format": "uuid",
                                    "type": "string",
                                    "x-common-model": "true",
                                },
                                "progress": {
                                    "description": "Campaign's progress",
                                    "examples": [50],
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "started": {
                                    "description": "Moment the campaign started",
                                    "examples": ["2025-11-01T00:00:00Z"],
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "state": {
                                    "description": "Campaign's state",
                                    "enum": [
                                        "Unspecified",
                                        "Active",
                                        "Completed",
                                        "Expired",
                                    ],
                                    "examples": ["Active"],
                                    "type": "string",
                                    "x-enum-descriptions": [
                                        "An unspecified state",
                                        "The campaign is active and accepting contributions",
                                        "The campaign met its target before the end date",
                                        "The campaign failed to meet its target before the end date",
                                    ],
                                },
                            },
                            "required": ["id", "state", "progress"],
                            "type": "object",
                        },
                        "type": "array",
                    }
                },
                "required": ["campaigns"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_military_campaigns.GetMilitaryCampaignsListingResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_military_campaigns_objectives_detail(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_military_campaigns.GetMilitaryCampaignsObjectivesDetailResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetMilitaryCampaignsObjectivesDetail.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_military_campaigns.GetMilitaryCampaignsObjectivesDetailResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetMilitaryCampaignsObjectivesDetail",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "finished": {
                        "description": "Moment the objective transitioned to a non-active state",
                        "examples": ["2025-11-01T00:00:00Z"],
                        "format": "date-time",
                        "type": "string",
                    },
                    "id": {
                        "examples": ["3868eaed-8278-4cb7-9709-7d7de9c20dc7"],
                        "format": "uuid",
                        "type": "string",
                        "x-common-model": "true",
                    },
                    "last_modified": {
                        "description": "Objective's last modified",
                        "examples": ["2025-11-01T00:00:00Z"],
                        "format": "date-time",
                        "type": "string",
                    },
                    "participants": {
                        "properties": {
                            "committed": {
                                "description": "Number of currently committed participants",
                                "examples": [1],
                                "format": "int64",
                                "type": "integer",
                            },
                            "contributors": {
                                "description": "Number of participants with at least one contribution",
                                "examples": [2],
                                "format": "int64",
                                "type": "integer",
                            },
                            "total": {
                                "description": "Number of participants (including those that resigned)",
                                "examples": [4],
                                "format": "int64",
                                "type": "integer",
                            },
                        },
                        "required": ["total", "committed", "contributors"],
                        "type": "object",
                    },
                    "progress": {
                        "description": "Objective's progress",
                        "examples": [50],
                        "format": "int64",
                        "type": "integer",
                    },
                    "started": {
                        "description": "Moment the objective started",
                        "examples": ["2025-11-01T00:00:00Z"],
                        "format": "date-time",
                        "type": "string",
                    },
                    "state": {
                        "description": "Objective's state",
                        "enum": ["Unspecified", "Active", "Completed", "Expired"],
                        "examples": ["Active"],
                        "type": "string",
                        "x-enum-descriptions": [
                            "An unspecified state",
                            "The campaign is active and accepting contributions",
                            "The campaign met its target before the end date",
                            "The campaign failed to meet its target before the end date",
                        ],
                    },
                },
                "required": [
                    "id",
                    "state",
                    "progress",
                    "participants",
                    "last_modified",
                ],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_military_campaigns.GetMilitaryCampaignsObjectivesDetailResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_military_campaigns_objectives_listing(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_military_campaigns.GetMilitaryCampaignsObjectivesListingResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetMilitaryCampaignsObjectivesListing.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_military_campaigns.GetMilitaryCampaignsObjectivesListingResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetMilitaryCampaignsObjectivesListing",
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
                    "objectives": {
                        "description": "List of military campaign objectives",
                        "items": {
                            "properties": {
                                "finished": {
                                    "description": "Moment the objective transitioned to a non-active state",
                                    "examples": ["2025-11-01T00:00:00Z"],
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "id": {
                                    "examples": [
                                        "3868eaed-8278-4cb7-9709-7d7de9c20dc7"
                                    ],
                                    "format": "uuid",
                                    "type": "string",
                                    "x-common-model": "true",
                                },
                                "last_modified": {
                                    "description": "Objective's last modified",
                                    "examples": ["2025-11-01T00:00:00Z"],
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "participants": {
                                    "properties": {
                                        "committed": {
                                            "description": "Number of currently committed participants",
                                            "examples": [1],
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "contributors": {
                                            "description": "Number of participants with at least one contribution",
                                            "examples": [2],
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "total": {
                                            "description": "Number of participants (including those that resigned)",
                                            "examples": [4],
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "required": ["total", "committed", "contributors"],
                                    "type": "object",
                                },
                                "progress": {
                                    "description": "Objective's progress",
                                    "examples": [50],
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "started": {
                                    "description": "Moment the objective started",
                                    "examples": ["2025-11-01T00:00:00Z"],
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "state": {
                                    "description": "Objective's state",
                                    "enum": [
                                        "Unspecified",
                                        "Active",
                                        "Completed",
                                        "Expired",
                                    ],
                                    "examples": ["Active"],
                                    "type": "string",
                                    "x-enum-descriptions": [
                                        "An unspecified state",
                                        "The campaign is active and accepting contributions",
                                        "The campaign met its target before the end date",
                                        "The campaign failed to meet its target before the end date",
                                    ],
                                },
                            },
                            "required": [
                                "id",
                                "state",
                                "progress",
                                "participants",
                                "last_modified",
                            ],
                            "type": "object",
                        },
                        "type": "array",
                    },
                },
                "required": ["objectives"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_military_campaigns.GetMilitaryCampaignsObjectivesListingResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_characters_military_campaigns_objectives_listing",
    "validate_get_characters_military_campaigns_objectives_participation",
    "validate_get_military_campaigns_detail",
    "validate_get_military_campaigns_listing",
    "validate_get_military_campaigns_objectives_detail",
    "validate_get_military_campaigns_objectives_listing",
]
