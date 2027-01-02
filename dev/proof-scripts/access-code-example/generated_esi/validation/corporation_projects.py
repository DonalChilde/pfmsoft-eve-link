"""Generated response validators for the Corporation Projects tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import corporation_projects as _models_corporation_projects


def validate_get_corporations_projects_contribution(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_corporation_projects.GetCorporationsProjectsContributionResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsProjectsContribution.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_corporation_projects.GetCorporationsProjectsContributionResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsProjectsContribution",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "contributed": {
                        "description": "Your contribution",
                        "examples": [10],
                        "format": "int64",
                        "type": "integer",
                    },
                    "last_modified": {
                        "description": "Moment this information was last modified",
                        "examples": ["2025-08-26T00:00:00Z"],
                        "format": "date-time",
                        "type": "string",
                    },
                },
                "required": ["contributed"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation_projects.GetCorporationsProjectsContributionResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_projects_contributors(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_corporation_projects.GetCorporationsProjectsContributorsResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsProjectsContributors.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_corporation_projects.GetCorporationsProjectsContributorsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsProjectsContributors",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "contributors": {
                        "description": "List of contributors",
                        "items": {
                            "properties": {
                                "contributed": {
                                    "description": "Contributor's contributed progress",
                                    "examples": [10],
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
                                    "description": "Contributor's name",
                                    "examples": ["Contributor Name"],
                                    "type": "string",
                                },
                            },
                            "required": ["id", "name", "contributed"],
                            "type": "object",
                        },
                        "type": "array",
                    },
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
                },
                "required": ["contributors"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation_projects.GetCorporationsProjectsContributorsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_projects_detail(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_corporation_projects.GetCorporationsProjectsDetailResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsProjectsDetail.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_corporation_projects.GetCorporationsProjectsDetailResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsProjectsDetail",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "configuration": {
                        "description": "Project's configuration",
                        "oneOf": [
                            {
                                "properties": {
                                    "capture_fw_complex": {
                                        "properties": {
                                            "archetypes": {
                                                "description": "Archetype of complex",
                                                "items": {
                                                    "properties": {
                                                        "archetype_id": {
                                                            "examples": [33],
                                                            "format": "int64",
                                                            "type": "integer",
                                                            "x-common-model": "true",
                                                        }
                                                    },
                                                    "type": "object",
                                                },
                                                "type": "array",
                                            },
                                            "factions": {
                                                "description": "Faction to capture for",
                                                "items": {
                                                    "properties": {
                                                        "faction_id": {
                                                            "examples": [500002],
                                                            "format": "int64",
                                                            "type": "integer",
                                                            "x-common-model": "true",
                                                        }
                                                    },
                                                    "type": "object",
                                                },
                                                "type": "array",
                                            },
                                            "locations": {
                                                "description": "Location of complex",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "solar_system_id": {
                                                                    "examples": [
                                                                        30000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "solar_system_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "constellation_id": {
                                                                    "examples": [
                                                                        20000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "constellation_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "region_id": {
                                                                    "examples": [
                                                                        10000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "region_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                        },
                                        "type": "object",
                                    }
                                },
                                "title": "capture_fw_complex",
                                "type": "object",
                            },
                            {
                                "properties": {
                                    "damage_ship": {
                                        "properties": {
                                            "identities": {
                                                "description": "Identity of capsuleer",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "character_id": {
                                                                    "examples": [
                                                                        90000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "character_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "corporation_id": {
                                                                    "examples": [
                                                                        98777771
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "corporation_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "alliance_id": {
                                                                    "examples": [
                                                                        99000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "alliance_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "faction_id": {
                                                                    "examples": [
                                                                        500002
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "faction_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                            "locations": {
                                                "description": "Location of capsuleer's ship",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "solar_system_id": {
                                                                    "examples": [
                                                                        30000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "solar_system_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "constellation_id": {
                                                                    "examples": [
                                                                        20000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "constellation_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "region_id": {
                                                                    "examples": [
                                                                        10000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "region_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                            "ships": {
                                                "description": "Ship-type of capsuleer's ship",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "type_id": {
                                                                    "examples": [587],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "type_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "group_id": {
                                                                    "description": "Ship tree group identifier.",
                                                                    "examples": [1559],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "group_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                        },
                                        "type": "object",
                                    }
                                },
                                "title": "damage_ship",
                                "type": "object",
                            },
                            {
                                "properties": {
                                    "defend_fw_complex": {
                                        "properties": {
                                            "archetypes": {
                                                "description": "Archetype of complex",
                                                "items": {
                                                    "properties": {
                                                        "archetype_id": {
                                                            "examples": [33],
                                                            "format": "int64",
                                                            "type": "integer",
                                                            "x-common-model": "true",
                                                        }
                                                    },
                                                    "type": "object",
                                                },
                                                "type": "array",
                                            },
                                            "factions": {
                                                "description": "Faction to defend for",
                                                "items": {
                                                    "properties": {
                                                        "faction_id": {
                                                            "examples": [500002],
                                                            "format": "int64",
                                                            "type": "integer",
                                                            "x-common-model": "true",
                                                        }
                                                    },
                                                    "type": "object",
                                                },
                                                "type": "array",
                                            },
                                            "locations": {
                                                "description": "Location of complex",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "solar_system_id": {
                                                                    "examples": [
                                                                        30000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "solar_system_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "constellation_id": {
                                                                    "examples": [
                                                                        20000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "constellation_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "region_id": {
                                                                    "examples": [
                                                                        10000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "region_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                        },
                                        "type": "object",
                                    }
                                },
                                "title": "defend_fw_complex",
                                "type": "object",
                            },
                            {
                                "properties": {
                                    "deliver_item": {
                                        "properties": {
                                            "docking_locations": {
                                                "description": "Docking location to deliver to",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "structure_id": {
                                                                    "examples": [
                                                                        1000000000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "structure_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "station_id": {
                                                                    "examples": [
                                                                        60000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "station_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                            "items": {
                                                "description": "Item to deliver",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "type_id": {
                                                                    "examples": [587],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "type_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "group_id": {
                                                                    "examples": [1559],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "group_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                            "office_id": {
                                                "examples": [1000000000001],
                                                "format": "int64",
                                                "type": "integer",
                                                "x-common-model": "true",
                                            },
                                        },
                                        "type": "object",
                                    }
                                },
                                "title": "deliver_item",
                                "type": "object",
                            },
                            {
                                "properties": {
                                    "destroy_npc": {
                                        "properties": {
                                            "locations": {
                                                "description": "Location of non-capsuleer",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "solar_system_id": {
                                                                    "examples": [
                                                                        30000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "solar_system_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "constellation_id": {
                                                                    "examples": [
                                                                        20000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "constellation_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "region_id": {
                                                                    "examples": [
                                                                        10000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "region_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            }
                                        },
                                        "type": "object",
                                    }
                                },
                                "title": "destroy_npc",
                                "type": "object",
                            },
                            {
                                "properties": {
                                    "destroy_ship": {
                                        "properties": {
                                            "identities": {
                                                "description": "Identity of capsuleer",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "character_id": {
                                                                    "examples": [
                                                                        90000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "character_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "corporation_id": {
                                                                    "examples": [
                                                                        98777771
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "corporation_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "alliance_id": {
                                                                    "examples": [
                                                                        99000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "alliance_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "faction_id": {
                                                                    "examples": [
                                                                        500002
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "faction_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                            "locations": {
                                                "description": "Location of capsuleer's ship",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "solar_system_id": {
                                                                    "examples": [
                                                                        30000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "solar_system_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "constellation_id": {
                                                                    "examples": [
                                                                        20000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "constellation_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "region_id": {
                                                                    "examples": [
                                                                        10000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "region_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                            "ships": {
                                                "description": "Ship-type of capsuleer's ship",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "type_id": {
                                                                    "examples": [587],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "type_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "group_id": {
                                                                    "description": "Ship tree group identifier.",
                                                                    "examples": [1559],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "group_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                        },
                                        "type": "object",
                                    }
                                },
                                "title": "destroy_ship",
                                "type": "object",
                            },
                            {
                                "properties": {
                                    "earn_loyalty_point": {
                                        "properties": {
                                            "corporations": {
                                                "description": "Corporation issuing loyalty points",
                                                "items": {
                                                    "properties": {
                                                        "corporation_id": {
                                                            "examples": [98777771],
                                                            "format": "int64",
                                                            "type": "integer",
                                                            "x-common-model": "true",
                                                        }
                                                    },
                                                    "type": "object",
                                                },
                                                "type": "array",
                                            }
                                        },
                                        "type": "object",
                                    }
                                },
                                "title": "earn_loyalty_point",
                                "type": "object",
                            },
                            {
                                "properties": {
                                    "lost_ship": {
                                        "properties": {
                                            "identities": {
                                                "description": "Identity of killer",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "character_id": {
                                                                    "examples": [
                                                                        90000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "character_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "corporation_id": {
                                                                    "examples": [
                                                                        98777771
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "corporation_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "alliance_id": {
                                                                    "examples": [
                                                                        99000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "alliance_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "faction_id": {
                                                                    "examples": [
                                                                        500002
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "faction_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                            "locations": {
                                                "description": "Location of lost ship",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "solar_system_id": {
                                                                    "examples": [
                                                                        30000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "solar_system_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "constellation_id": {
                                                                    "examples": [
                                                                        20000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "constellation_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "region_id": {
                                                                    "examples": [
                                                                        10000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "region_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                            "ships": {
                                                "description": "Ship-type of lost ship",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "type_id": {
                                                                    "examples": [587],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "type_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "group_id": {
                                                                    "description": "Ship tree group identifier.",
                                                                    "examples": [1559],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "group_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                        },
                                        "type": "object",
                                    }
                                },
                                "title": "lost_ship",
                                "type": "object",
                            },
                            {
                                "properties": {"manual": {"type": "object"}},
                                "title": "manual",
                                "type": "object",
                            },
                            {
                                "properties": {
                                    "manufacture_item": {
                                        "properties": {
                                            "docking_locations": {
                                                "description": "Station / structure to manufacture in",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "structure_id": {
                                                                    "examples": [
                                                                        1000000000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "structure_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "station_id": {
                                                                    "examples": [
                                                                        60000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "station_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                            "items": {
                                                "description": "Item to manufacture",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "type_id": {
                                                                    "examples": [587],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "type_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "group_id": {
                                                                    "examples": [1559],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "group_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                            "owner": {
                                                "description": "Manufacture for",
                                                "enum": [
                                                    "Any",
                                                    "Corporation",
                                                    "Character",
                                                ],
                                                "type": "string",
                                                "x-enum-descriptions": [
                                                    "Either a corporation or a character",
                                                    "A corporation",
                                                    "A character",
                                                ],
                                            },
                                        },
                                        "required": ["owner"],
                                        "type": "object",
                                    }
                                },
                                "title": "manufacture_item",
                                "type": "object",
                            },
                            {
                                "properties": {
                                    "mine_material": {
                                        "properties": {
                                            "locations": {
                                                "description": "Location to mine",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "solar_system_id": {
                                                                    "examples": [
                                                                        30000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "solar_system_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "constellation_id": {
                                                                    "examples": [
                                                                        20000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "constellation_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "region_id": {
                                                                    "examples": [
                                                                        10000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "region_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                            "materials": {
                                                "description": "Materials to mine",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "type_id": {
                                                                    "examples": [587],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "type_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "group_id": {
                                                                    "examples": [1559],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "group_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                        },
                                        "type": "object",
                                    }
                                },
                                "title": "mine_material",
                                "type": "object",
                            },
                            {
                                "properties": {
                                    "remote_boost_shield": {
                                        "properties": {
                                            "identities": {
                                                "description": "Identity of capsuleer to boost",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "character_id": {
                                                                    "examples": [
                                                                        90000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "character_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "corporation_id": {
                                                                    "examples": [
                                                                        98777771
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "corporation_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "alliance_id": {
                                                                    "examples": [
                                                                        99000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "alliance_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "faction_id": {
                                                                    "examples": [
                                                                        500002
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "faction_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                            "locations": {
                                                "description": "Location of capsuleer's ship to boost",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "solar_system_id": {
                                                                    "examples": [
                                                                        30000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "solar_system_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "constellation_id": {
                                                                    "examples": [
                                                                        20000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "constellation_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "region_id": {
                                                                    "examples": [
                                                                        10000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "region_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                            "ships": {
                                                "description": "Ship-type of capsuleer's ship to boost",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "type_id": {
                                                                    "examples": [587],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "type_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "group_id": {
                                                                    "description": "Ship tree group identifier.",
                                                                    "examples": [1559],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "group_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                        },
                                        "type": "object",
                                    }
                                },
                                "title": "remote_boost_shield",
                                "type": "object",
                            },
                            {
                                "properties": {
                                    "remote_repair_armor": {
                                        "properties": {
                                            "identities": {
                                                "description": "Identity of capsuleer to repair",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "character_id": {
                                                                    "examples": [
                                                                        90000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "character_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "corporation_id": {
                                                                    "examples": [
                                                                        98777771
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "corporation_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "alliance_id": {
                                                                    "examples": [
                                                                        99000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "alliance_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "faction_id": {
                                                                    "examples": [
                                                                        500002
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "faction_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                            "locations": {
                                                "description": "Location of capsuleer's ship to repair",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "solar_system_id": {
                                                                    "examples": [
                                                                        30000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "solar_system_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "constellation_id": {
                                                                    "examples": [
                                                                        20000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "constellation_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "region_id": {
                                                                    "examples": [
                                                                        10000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "region_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                            "ships": {
                                                "description": "Ship-type of capsuleer's ship to repair",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "type_id": {
                                                                    "examples": [587],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "type_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "group_id": {
                                                                    "description": "Ship tree group identifier.",
                                                                    "examples": [1559],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "group_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                        },
                                        "type": "object",
                                    }
                                },
                                "title": "remote_repair_armor",
                                "type": "object",
                            },
                            {
                                "properties": {
                                    "salvage_wreck": {
                                        "properties": {
                                            "locations": {
                                                "description": "Location of wreck",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "solar_system_id": {
                                                                    "examples": [
                                                                        30000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "solar_system_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "constellation_id": {
                                                                    "examples": [
                                                                        20000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "constellation_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "region_id": {
                                                                    "examples": [
                                                                        10000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "region_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            }
                                        },
                                        "type": "object",
                                    }
                                },
                                "title": "salvage_wreck",
                                "type": "object",
                            },
                            {
                                "properties": {
                                    "scan_signature": {
                                        "properties": {
                                            "locations": {
                                                "description": "Locations of signatures",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "solar_system_id": {
                                                                    "examples": [
                                                                        30000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "solar_system_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "constellation_id": {
                                                                    "examples": [
                                                                        20000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "constellation_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "region_id": {
                                                                    "examples": [
                                                                        10000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "region_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                            "signatures": {
                                                "description": "Signatures to scan",
                                                "items": {
                                                    "properties": {
                                                        "signature_type_id": {
                                                            "examples": [209],
                                                            "format": "int64",
                                                            "type": "integer",
                                                            "x-common-model": "true",
                                                        }
                                                    },
                                                    "type": "object",
                                                },
                                                "type": "array",
                                            },
                                        },
                                        "type": "object",
                                    }
                                },
                                "title": "scan_signature",
                                "type": "object",
                            },
                            {
                                "properties": {
                                    "ship_insurance": {
                                        "properties": {
                                            "conflict_type": {
                                                "description": "Conflict type",
                                                "enum": ["Any", "Pvp", "Pve"],
                                                "type": "string",
                                                "x-enum-descriptions": [
                                                    "Either PvP or PvE",
                                                    "Player vs Player",
                                                    "Player vs Environment",
                                                ],
                                            },
                                            "identities": {
                                                "description": "Identity of killer",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "character_id": {
                                                                    "examples": [
                                                                        90000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "character_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "corporation_id": {
                                                                    "examples": [
                                                                        98777771
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "corporation_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "alliance_id": {
                                                                    "examples": [
                                                                        99000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "alliance_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "faction_id": {
                                                                    "examples": [
                                                                        500002
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "faction_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                            "locations": {
                                                "description": "Location of lost ship",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "solar_system_id": {
                                                                    "examples": [
                                                                        30000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "solar_system_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "constellation_id": {
                                                                    "examples": [
                                                                        20000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "constellation_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "region_id": {
                                                                    "examples": [
                                                                        10000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "region_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                            "reimburse_implants": {
                                                "description": "Reimburse implants",
                                                "type": "boolean",
                                            },
                                            "ships": {
                                                "description": "Ship-type of lost ship",
                                                "items": {
                                                    "oneOf": [
                                                        {
                                                            "properties": {
                                                                "type_id": {
                                                                    "examples": [587],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "type_id",
                                                            "type": "object",
                                                        },
                                                        {
                                                            "properties": {
                                                                "group_id": {
                                                                    "description": "Ship tree group identifier.",
                                                                    "examples": [1559],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                }
                                                            },
                                                            "title": "group_id",
                                                            "type": "object",
                                                        },
                                                    ]
                                                },
                                                "type": "array",
                                            },
                                        },
                                        "required": [
                                            "conflict_type",
                                            "reimburse_implants",
                                        ],
                                        "type": "object",
                                    }
                                },
                                "title": "ship_insurance",
                                "type": "object",
                            },
                            {
                                "properties": {
                                    "unknown": {
                                        "properties": {
                                            "data": {
                                                "description": "JSON-encoded configuration",
                                                "examples": [{}],
                                            },
                                            "type": {
                                                "description": "Configuration type",
                                                "examples": ["projectType"],
                                                "type": "string",
                                            },
                                        },
                                        "required": ["data", "type"],
                                        "type": "object",
                                    }
                                },
                                "title": "unknown",
                                "type": "object",
                            },
                        ],
                    },
                    "contribution": {
                        "properties": {
                            "participation_limit": {
                                "description": "Limit on the contribution of the individual participant",
                                "examples": [1000],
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
                        "type": "object",
                    },
                    "creator": {
                        "properties": {
                            "id": {
                                "examples": [90000001],
                                "format": "int64",
                                "type": "integer",
                                "x-common-model": "true",
                            },
                            "name": {
                                "description": "Creator's name",
                                "examples": ["Creator Name"],
                                "type": "string",
                            },
                        },
                        "required": ["id", "name"],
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
                                "description": "Moment this project was created",
                                "examples": ["2025-06-01T00:00:00Z"],
                                "format": "date-time",
                                "type": "string",
                            },
                            "description": {
                                "description": "Description",
                                "examples": ["Project Description"],
                                "type": "string",
                            },
                            "expires": {
                                "description": "Moment this project expires",
                                "examples": ["2025-06-01T00:01:00Z"],
                                "format": "date-time",
                                "type": "string",
                            },
                            "finished": {
                                "description": "Moment this project transitioned to a non-active state.",
                                "examples": ["2025-06-01T00:00:00Z"],
                                "format": "date-time",
                                "type": "string",
                            },
                        },
                        "required": ["description", "career", "created"],
                        "type": "object",
                    },
                    "id": {
                        "examples": ["3868eaed-8278-4cb7-9709-7d7de9c20dc7"],
                        "format": "uuid",
                        "type": "string",
                        "x-common-model": "true",
                    },
                    "last_modified": {
                        "description": "Moment this project was last modified. Project contributions also count as a modification",
                        "examples": ["2025-06-01T00:00:00Z"],
                        "format": "date-time",
                        "type": "string",
                    },
                    "name": {
                        "description": "Project's name",
                        "examples": ["Project Name"],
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
                                "description": "Original amount of ISK that was reserved for this project",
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
                        "description": "Project's current state",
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
                            "Closed by the corporation",
                            "Completed",
                            "Expired",
                            "Deleted and the details are no longer available",
                        ],
                    },
                },
                "required": [
                    "details",
                    "creator",
                    "configuration",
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
                type=_models_corporation_projects.GetCorporationsProjectsDetailResponse,
                strict=True,
            )
        },
        one_of_decoders={
            200: {
                ("properties", "configuration"): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.GetCorporationsProjectsDetailResponseConfigurationOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.GetCorporationsProjectsDetailResponseConfigurationOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.GetCorporationsProjectsDetailResponseConfigurationOption3,
                        strict=True,
                    ),
                    3: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.GetCorporationsProjectsDetailResponseConfigurationOption4,
                        strict=True,
                    ),
                    4: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.GetCorporationsProjectsDetailResponseConfigurationOption5,
                        strict=True,
                    ),
                    5: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.GetCorporationsProjectsDetailResponseConfigurationOption6,
                        strict=True,
                    ),
                    6: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.GetCorporationsProjectsDetailResponseConfigurationOption7,
                        strict=True,
                    ),
                    7: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.GetCorporationsProjectsDetailResponseConfigurationOption8,
                        strict=True,
                    ),
                    8: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.GetCorporationsProjectsDetailResponseConfigurationOption9,
                        strict=True,
                    ),
                    9: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.GetCorporationsProjectsDetailResponseConfigurationOption10,
                        strict=True,
                    ),
                    10: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.GetCorporationsProjectsDetailResponseConfigurationOption11,
                        strict=True,
                    ),
                    11: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.GetCorporationsProjectsDetailResponseConfigurationOption12,
                        strict=True,
                    ),
                    12: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.GetCorporationsProjectsDetailResponseConfigurationOption13,
                        strict=True,
                    ),
                    13: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.GetCorporationsProjectsDetailResponseConfigurationOption14,
                        strict=True,
                    ),
                    14: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.GetCorporationsProjectsDetailResponseConfigurationOption15,
                        strict=True,
                    ),
                    15: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.GetCorporationsProjectsDetailResponseConfigurationOption16,
                        strict=True,
                    ),
                    16: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.GetCorporationsProjectsDetailResponseConfigurationOption17,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "0",
                    "properties",
                    "capture_fw_complex",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationcapturefwcomplexLocationsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationcapturefwcomplexLocationsItemOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationcapturefwcomplexLocationsItemOption3,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "1",
                    "properties",
                    "damage_ship",
                    "properties",
                    "identities",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdamageshipIdentitiesItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdamageshipIdentitiesItemOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdamageshipIdentitiesItemOption3,
                        strict=True,
                    ),
                    3: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdamageshipIdentitiesItemOption4,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "1",
                    "properties",
                    "damage_ship",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdamageshipLocationsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdamageshipLocationsItemOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdamageshipLocationsItemOption3,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "1",
                    "properties",
                    "damage_ship",
                    "properties",
                    "ships",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdamageshipShipsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdamageshipShipsItemOption2,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "10",
                    "properties",
                    "mine_material",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationminematerialLocationsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationminematerialLocationsItemOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationminematerialLocationsItemOption3,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "10",
                    "properties",
                    "mine_material",
                    "properties",
                    "materials",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationminematerialMaterialsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationminematerialMaterialsItemOption2,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "11",
                    "properties",
                    "remote_boost_shield",
                    "properties",
                    "identities",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationremoteboostshieldIdentitiesItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationremoteboostshieldIdentitiesItemOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationremoteboostshieldIdentitiesItemOption3,
                        strict=True,
                    ),
                    3: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationremoteboostshieldIdentitiesItemOption4,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "11",
                    "properties",
                    "remote_boost_shield",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationremoteboostshieldLocationsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationremoteboostshieldLocationsItemOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationremoteboostshieldLocationsItemOption3,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "11",
                    "properties",
                    "remote_boost_shield",
                    "properties",
                    "ships",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationremoteboostshieldShipsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationremoteboostshieldShipsItemOption2,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "12",
                    "properties",
                    "remote_repair_armor",
                    "properties",
                    "identities",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationremoterepairarmorIdentitiesItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationremoterepairarmorIdentitiesItemOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationremoterepairarmorIdentitiesItemOption3,
                        strict=True,
                    ),
                    3: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationremoterepairarmorIdentitiesItemOption4,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "12",
                    "properties",
                    "remote_repair_armor",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationremoterepairarmorLocationsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationremoterepairarmorLocationsItemOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationremoterepairarmorLocationsItemOption3,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "12",
                    "properties",
                    "remote_repair_armor",
                    "properties",
                    "ships",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationremoterepairarmorShipsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationremoterepairarmorShipsItemOption2,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "13",
                    "properties",
                    "salvage_wreck",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationsalvagewreckLocationsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationsalvagewreckLocationsItemOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationsalvagewreckLocationsItemOption3,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "14",
                    "properties",
                    "scan_signature",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationscansignatureLocationsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationscansignatureLocationsItemOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationscansignatureLocationsItemOption3,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "15",
                    "properties",
                    "ship_insurance",
                    "properties",
                    "identities",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationshipinsuranceIdentitiesItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationshipinsuranceIdentitiesItemOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationshipinsuranceIdentitiesItemOption3,
                        strict=True,
                    ),
                    3: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationshipinsuranceIdentitiesItemOption4,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "15",
                    "properties",
                    "ship_insurance",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationshipinsuranceLocationsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationshipinsuranceLocationsItemOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationshipinsuranceLocationsItemOption3,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "15",
                    "properties",
                    "ship_insurance",
                    "properties",
                    "ships",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationshipinsuranceShipsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationshipinsuranceShipsItemOption2,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "2",
                    "properties",
                    "defend_fw_complex",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdefendfwcomplexLocationsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdefendfwcomplexLocationsItemOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdefendfwcomplexLocationsItemOption3,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "3",
                    "properties",
                    "deliver_item",
                    "properties",
                    "docking_locations",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdeliveritemDockingLocationsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdeliveritemDockingLocationsItemOption2,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "3",
                    "properties",
                    "deliver_item",
                    "properties",
                    "items",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdeliveritemItemsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdeliveritemItemsItemOption2,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "4",
                    "properties",
                    "destroy_npc",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdestroynpcLocationsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdestroynpcLocationsItemOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdestroynpcLocationsItemOption3,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "5",
                    "properties",
                    "destroy_ship",
                    "properties",
                    "identities",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdestroyshipIdentitiesItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdestroyshipIdentitiesItemOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdestroyshipIdentitiesItemOption3,
                        strict=True,
                    ),
                    3: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdestroyshipIdentitiesItemOption4,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "5",
                    "properties",
                    "destroy_ship",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdestroyshipLocationsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdestroyshipLocationsItemOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdestroyshipLocationsItemOption3,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "5",
                    "properties",
                    "destroy_ship",
                    "properties",
                    "ships",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdestroyshipShipsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationdestroyshipShipsItemOption2,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "7",
                    "properties",
                    "lost_ship",
                    "properties",
                    "identities",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationlostshipIdentitiesItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationlostshipIdentitiesItemOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationlostshipIdentitiesItemOption3,
                        strict=True,
                    ),
                    3: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationlostshipIdentitiesItemOption4,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "7",
                    "properties",
                    "lost_ship",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationlostshipLocationsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationlostshipLocationsItemOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationlostshipLocationsItemOption3,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "7",
                    "properties",
                    "lost_ship",
                    "properties",
                    "ships",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationlostshipShipsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationlostshipShipsItemOption2,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "9",
                    "properties",
                    "manufacture_item",
                    "properties",
                    "docking_locations",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationmanufactureitemDockingLocationsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationmanufactureitemDockingLocationsItemOption2,
                        strict=True,
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "9",
                    "properties",
                    "manufacture_item",
                    "properties",
                    "items",
                    "items",
                ): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationmanufactureitemItemsItemOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_corporation_projects.CorporationsProjectsDetailConfigurationmanufactureitemItemsItemOption2,
                        strict=True,
                    ),
                },
            }
        },
        one_of_tags={
            200: {
                ("properties", "configuration"): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration:2",
                    ),
                    3: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration:3",
                    ),
                    4: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration:4",
                    ),
                    5: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration:5",
                    ),
                    6: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration:6",
                    ),
                    7: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration:7",
                    ),
                    8: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration:8",
                    ),
                    9: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration:9",
                    ),
                    10: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration:10",
                    ),
                    11: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration:11",
                    ),
                    12: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration:12",
                    ),
                    13: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration:13",
                    ),
                    14: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration:14",
                    ),
                    15: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration:15",
                    ),
                    16: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration:16",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "0",
                    "properties",
                    "capture_fw_complex",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/0/properties/capture_fw_complex/properties/locations/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/0/properties/capture_fw_complex/properties/locations/items:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/0/properties/capture_fw_complex/properties/locations/items:2",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "1",
                    "properties",
                    "damage_ship",
                    "properties",
                    "identities",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/1/properties/damage_ship/properties/identities/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/1/properties/damage_ship/properties/identities/items:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/1/properties/damage_ship/properties/identities/items:2",
                    ),
                    3: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/1/properties/damage_ship/properties/identities/items:3",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "1",
                    "properties",
                    "damage_ship",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/1/properties/damage_ship/properties/locations/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/1/properties/damage_ship/properties/locations/items:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/1/properties/damage_ship/properties/locations/items:2",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "1",
                    "properties",
                    "damage_ship",
                    "properties",
                    "ships",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/1/properties/damage_ship/properties/ships/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/1/properties/damage_ship/properties/ships/items:1",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "10",
                    "properties",
                    "mine_material",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/10/properties/mine_material/properties/locations/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/10/properties/mine_material/properties/locations/items:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/10/properties/mine_material/properties/locations/items:2",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "10",
                    "properties",
                    "mine_material",
                    "properties",
                    "materials",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/10/properties/mine_material/properties/materials/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/10/properties/mine_material/properties/materials/items:1",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "11",
                    "properties",
                    "remote_boost_shield",
                    "properties",
                    "identities",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/11/properties/remote_boost_shield/properties/identities/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/11/properties/remote_boost_shield/properties/identities/items:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/11/properties/remote_boost_shield/properties/identities/items:2",
                    ),
                    3: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/11/properties/remote_boost_shield/properties/identities/items:3",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "11",
                    "properties",
                    "remote_boost_shield",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/11/properties/remote_boost_shield/properties/locations/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/11/properties/remote_boost_shield/properties/locations/items:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/11/properties/remote_boost_shield/properties/locations/items:2",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "11",
                    "properties",
                    "remote_boost_shield",
                    "properties",
                    "ships",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/11/properties/remote_boost_shield/properties/ships/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/11/properties/remote_boost_shield/properties/ships/items:1",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "12",
                    "properties",
                    "remote_repair_armor",
                    "properties",
                    "identities",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/12/properties/remote_repair_armor/properties/identities/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/12/properties/remote_repair_armor/properties/identities/items:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/12/properties/remote_repair_armor/properties/identities/items:2",
                    ),
                    3: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/12/properties/remote_repair_armor/properties/identities/items:3",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "12",
                    "properties",
                    "remote_repair_armor",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/12/properties/remote_repair_armor/properties/locations/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/12/properties/remote_repair_armor/properties/locations/items:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/12/properties/remote_repair_armor/properties/locations/items:2",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "12",
                    "properties",
                    "remote_repair_armor",
                    "properties",
                    "ships",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/12/properties/remote_repair_armor/properties/ships/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/12/properties/remote_repair_armor/properties/ships/items:1",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "13",
                    "properties",
                    "salvage_wreck",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/13/properties/salvage_wreck/properties/locations/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/13/properties/salvage_wreck/properties/locations/items:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/13/properties/salvage_wreck/properties/locations/items:2",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "14",
                    "properties",
                    "scan_signature",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/14/properties/scan_signature/properties/locations/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/14/properties/scan_signature/properties/locations/items:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/14/properties/scan_signature/properties/locations/items:2",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "15",
                    "properties",
                    "ship_insurance",
                    "properties",
                    "identities",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/15/properties/ship_insurance/properties/identities/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/15/properties/ship_insurance/properties/identities/items:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/15/properties/ship_insurance/properties/identities/items:2",
                    ),
                    3: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/15/properties/ship_insurance/properties/identities/items:3",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "15",
                    "properties",
                    "ship_insurance",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/15/properties/ship_insurance/properties/locations/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/15/properties/ship_insurance/properties/locations/items:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/15/properties/ship_insurance/properties/locations/items:2",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "15",
                    "properties",
                    "ship_insurance",
                    "properties",
                    "ships",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/15/properties/ship_insurance/properties/ships/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/15/properties/ship_insurance/properties/ships/items:1",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "2",
                    "properties",
                    "defend_fw_complex",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/2/properties/defend_fw_complex/properties/locations/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/2/properties/defend_fw_complex/properties/locations/items:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/2/properties/defend_fw_complex/properties/locations/items:2",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "3",
                    "properties",
                    "deliver_item",
                    "properties",
                    "docking_locations",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/3/properties/deliver_item/properties/docking_locations/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/3/properties/deliver_item/properties/docking_locations/items:1",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "3",
                    "properties",
                    "deliver_item",
                    "properties",
                    "items",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/3/properties/deliver_item/properties/items/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/3/properties/deliver_item/properties/items/items:1",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "4",
                    "properties",
                    "destroy_npc",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/4/properties/destroy_npc/properties/locations/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/4/properties/destroy_npc/properties/locations/items:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/4/properties/destroy_npc/properties/locations/items:2",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "5",
                    "properties",
                    "destroy_ship",
                    "properties",
                    "identities",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/5/properties/destroy_ship/properties/identities/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/5/properties/destroy_ship/properties/identities/items:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/5/properties/destroy_ship/properties/identities/items:2",
                    ),
                    3: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/5/properties/destroy_ship/properties/identities/items:3",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "5",
                    "properties",
                    "destroy_ship",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/5/properties/destroy_ship/properties/locations/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/5/properties/destroy_ship/properties/locations/items:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/5/properties/destroy_ship/properties/locations/items:2",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "5",
                    "properties",
                    "destroy_ship",
                    "properties",
                    "ships",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/5/properties/destroy_ship/properties/ships/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/5/properties/destroy_ship/properties/ships/items:1",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "7",
                    "properties",
                    "lost_ship",
                    "properties",
                    "identities",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/7/properties/lost_ship/properties/identities/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/7/properties/lost_ship/properties/identities/items:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/7/properties/lost_ship/properties/identities/items:2",
                    ),
                    3: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/7/properties/lost_ship/properties/identities/items:3",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "7",
                    "properties",
                    "lost_ship",
                    "properties",
                    "locations",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/7/properties/lost_ship/properties/locations/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/7/properties/lost_ship/properties/locations/items:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/7/properties/lost_ship/properties/locations/items:2",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "7",
                    "properties",
                    "lost_ship",
                    "properties",
                    "ships",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/7/properties/lost_ship/properties/ships/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/7/properties/lost_ship/properties/ships/items:1",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "9",
                    "properties",
                    "manufacture_item",
                    "properties",
                    "docking_locations",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/9/properties/manufacture_item/properties/docking_locations/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/9/properties/manufacture_item/properties/docking_locations/items:1",
                    ),
                },
                (
                    "properties",
                    "configuration",
                    "oneOf",
                    "9",
                    "properties",
                    "manufacture_item",
                    "properties",
                    "items",
                    "items",
                ): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/9/properties/manufacture_item/properties/items/items:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsProjectsDetail:200:properties/configuration/oneOf/9/properties/manufacture_item/properties/items/items:1",
                    ),
                },
            }
        },
    )
    return result


def validate_get_corporations_projects_listing(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_corporation_projects.GetCorporationsProjectsListingResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsProjectsListing.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_corporation_projects.GetCorporationsProjectsListingResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsProjectsListing",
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
                    "projects": {
                        "description": "List of projects",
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
                                    "description": "Moment this project was last modified. Project contributions also count as a modification",
                                    "examples": ["2025-06-01T00:00:00Z"],
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "name": {
                                    "description": "Project's name",
                                    "examples": ["Project Name"],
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
                                            "description": "Original amount of ISK that was reserved for this project",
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
                                    "description": "Project's current state",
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
                                        "Closed by the corporation",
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
                "required": ["projects"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_corporation_projects.GetCorporationsProjectsListingResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_corporations_projects_contribution",
    "validate_get_corporations_projects_contributors",
    "validate_get_corporations_projects_detail",
    "validate_get_corporations_projects_listing",
]
