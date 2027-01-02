"""Generated response validators for the Structures tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import structures as _models_structures


def validate_get_characters_structures_mercenary_dens_detail(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_structures.GetCharactersStructuresMercenaryDensDetailResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersStructuresMercenaryDensDetail.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_structures.GetCharactersStructuresMercenaryDensDetailResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersStructuresMercenaryDensDetail",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "evolution": {
                        "properties": {
                            "anarchy": {
                                "properties": {
                                    "amount": {
                                        "description": "Anarchy's cumulative amount (0-100)",
                                        "examples": [0],
                                        "format": "int64",
                                        "type": "integer",
                                    },
                                    "level": {
                                        "description": "Anarchy's level",
                                        "enum": [
                                            "Unspecified",
                                            "Level0",
                                            "Level1",
                                            "Level2",
                                            "Level3",
                                            "Level4",
                                        ],
                                        "type": "string",
                                        "x-enum-descriptions": [
                                            "An unspecified level",
                                            "Level 0",
                                            "Level 1",
                                            "Level 2",
                                            "Level 3",
                                            "Level 4",
                                        ],
                                    },
                                },
                                "required": ["amount", "level"],
                                "type": "object",
                            },
                            "development": {
                                "properties": {
                                    "amount": {
                                        "description": "Development's cumulative amount (0-100)",
                                        "examples": [50],
                                        "format": "int64",
                                        "type": "integer",
                                    },
                                    "level": {
                                        "description": "Development's level",
                                        "enum": [
                                            "Unspecified",
                                            "Level0",
                                            "Level1",
                                            "Level2",
                                            "Level3",
                                            "Level4",
                                        ],
                                        "type": "string",
                                        "x-enum-descriptions": [
                                            "An unspecified level",
                                            "Level 0",
                                            "Level 1",
                                            "Level 2",
                                            "Level 3",
                                            "Level 4",
                                        ],
                                    },
                                },
                                "required": ["amount", "level"],
                                "type": "object",
                            },
                        },
                        "required": ["development", "anarchy"],
                        "type": "object",
                    },
                    "id": {
                        "examples": [1000000000001],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "infomorphs": {
                        "properties": {
                            "amount": {
                                "description": "Amount of infomorphs",
                                "examples": [100],
                                "format": "int64",
                                "type": "integer",
                            }
                        },
                        "required": ["amount"],
                        "type": "object",
                    },
                    "reinforcement_timer": {
                        "properties": {
                            "end": {
                                "description": "The time when the reinforcement timer will end",
                                "format": "date-time",
                                "type": "string",
                            }
                        },
                        "required": ["end"],
                        "type": "object",
                    },
                    "skyhook": {
                        "properties": {
                            "corporation_id": {
                                "examples": [98777771],
                                "format": "int64",
                                "type": "integer",
                                "x-common-model": "true",
                            },
                            "id": {
                                "examples": [1000000000001],
                                "format": "int64",
                                "type": "integer",
                                "x-common-model": "true",
                            },
                            "planet_id": {
                                "examples": [40000002],
                                "format": "int64",
                                "type": "integer",
                                "x-common-model": "true",
                            },
                        },
                        "required": ["id", "planet_id", "corporation_id"],
                        "type": "object",
                    },
                    "state": {
                        "description": "Mercenary Den's state",
                        "enum": ["Unspecified", "Running", "Paused", "Disabled"],
                        "type": "string",
                        "x-enum-descriptions": [
                            "An unspecified state",
                            "Running",
                            "Paused (e.g. the Mercenary Den is reinforced)",
                            "Disabled (e.g. the character no longer has the skills to operate the Mercenary Den)",
                        ],
                    },
                    "type_id": {
                        "examples": [587],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                },
                "required": [
                    "id",
                    "skyhook",
                    "state",
                    "type_id",
                    "infomorphs",
                    "evolution",
                ],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_structures.GetCharactersStructuresMercenaryDensDetailResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_structures_mercenary_dens_listing(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_structures.GetCharactersStructuresMercenaryDensListingResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersStructuresMercenaryDensListing.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_structures.GetCharactersStructuresMercenaryDensListingResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersStructuresMercenaryDensListing",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "mercenary_dens": {
                        "description": "List of Mercenary Dens",
                        "items": {
                            "properties": {
                                "id": {
                                    "examples": [1000000000001],
                                    "format": "int64",
                                    "type": "integer",
                                    "x-common-model": "true",
                                },
                                "planet_id": {
                                    "examples": [40000002],
                                    "format": "int64",
                                    "type": "integer",
                                    "x-common-model": "true",
                                },
                            },
                            "required": ["id", "planet_id"],
                            "type": "object",
                        },
                        "type": "array",
                    }
                },
                "required": ["mercenary_dens"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_structures.GetCharactersStructuresMercenaryDensListingResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_structures_skyhooks_detail(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_structures.GetCorporationsStructuresSkyhooksDetailResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsStructuresSkyhooksDetail.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_structures.GetCorporationsStructuresSkyhooksDetailResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsStructuresSkyhooksDetail",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "effective_workforce": {
                        "description": "Skyhook's effective workforce; this can differ from the Skyhook's normal workforce due to the influence of an attached Mercenary Den",
                        "examples": [1000],
                        "format": "int64",
                        "type": "integer",
                    },
                    "id": {
                        "examples": [1000000000001],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "is_active": {
                        "description": "Whether the Skyhook is active and producing workforce/power/reagents",
                        "type": "boolean",
                    },
                    "planet_id": {
                        "examples": [40000002],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "reagents": {
                        "description": "Skyhook's reagents",
                        "items": {
                            "properties": {
                                "last_cycle": {
                                    "description": "Moment the 'SecureStock'/'UnsecuredStock' value had its last cycle; use SDE to calculate the current values",
                                    "examples": ["2026-02-23T12:00:00Z"],
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "secured_stock": {
                                    "description": "Secured stock of the reagent at the time of 'last_cycle'",
                                    "examples": [1000],
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "type_id": {
                                    "examples": [587],
                                    "format": "int64",
                                    "type": "integer",
                                    "x-common-model": "true",
                                },
                                "unsecured_stock": {
                                    "description": "Unsecured stock of the reagent at the time of 'last_cycle'",
                                    "examples": [300],
                                    "format": "int64",
                                    "type": "integer",
                                },
                            },
                            "required": [
                                "type_id",
                                "secured_stock",
                                "unsecured_stock",
                                "last_cycle",
                            ],
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "reinforcement_timer": {
                        "properties": {
                            "end": {
                                "description": "The time when the reinforcement timer will end",
                                "examples": ["2026-02-23T16:00:00Z"],
                                "format": "date-time",
                                "type": "string",
                            }
                        },
                        "required": ["end"],
                        "type": "object",
                    },
                    "state": {
                        "description": "Skyhook's state",
                        "enum": [
                            "Unspecified",
                            "ShieldVulnerable",
                            "ArmorReinforced",
                            "ArmorVulnerable",
                            "HullReinforced",
                            "HullVulnerable",
                        ],
                        "type": "string",
                        "x-enum-descriptions": [
                            "An unspecified state",
                            "Skyhook is vulnerable to shield damage",
                            "Skyhook is reinforced against armor damage",
                            "Skyhook is vulnerable to armor damage",
                            "Skyhook is reinforced against hull damage",
                            "Skyhook is vulnerable to hull damage",
                        ],
                    },
                    "theft_vulnerability": {
                        "properties": {
                            "end": {
                                "description": "End time of the theft vulnerability window",
                                "examples": ["2026-02-23T16:00:00Z"],
                                "format": "date-time",
                                "type": "string",
                            },
                            "start": {
                                "description": "Start time of the theft vulnerability window",
                                "examples": ["2026-02-23T12:00:00Z"],
                                "format": "date-time",
                                "type": "string",
                            },
                        },
                        "required": ["start", "end"],
                        "type": "object",
                    },
                },
                "required": ["id", "planet_id", "state", "is_active"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_structures.GetCorporationsStructuresSkyhooksDetailResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_structures_skyhooks_listing(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_structures.GetCorporationsStructuresSkyhooksListingResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsStructuresSkyhooksListing.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_structures.GetCorporationsStructuresSkyhooksListingResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsStructuresSkyhooksListing",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "skyhooks": {
                        "description": "List of Skyhooks",
                        "items": {
                            "properties": {
                                "id": {
                                    "examples": [1000000000001],
                                    "format": "int64",
                                    "type": "integer",
                                    "x-common-model": "true",
                                },
                                "planet_id": {
                                    "examples": [40000002],
                                    "format": "int64",
                                    "type": "integer",
                                    "x-common-model": "true",
                                },
                            },
                            "required": ["id", "planet_id"],
                            "type": "object",
                        },
                        "type": "array",
                    }
                },
                "required": ["skyhooks"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_structures.GetCorporationsStructuresSkyhooksListingResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_structures_sovereignty_hubs_detail(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_structures.GetCorporationsStructuresSovereigntyHubsDetailResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsStructuresSovereigntyHubsDetail.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_structures.GetCorporationsStructuresSovereigntyHubsDetailResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsStructuresSovereigntyHubsDetail",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "fuel_access_list_id": {
                        "examples": [1],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "id": {
                        "examples": [1000000000001],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "reagent_bay": {
                        "properties": {
                            "last_updated": {
                                "description": "Moment the 'amount' value was last updated; use 'burning_per_hour' to calculate the current value",
                                "examples": ["2026-02-23T12:00:00Z"],
                                "format": "date-time",
                                "type": "string",
                            },
                            "reagents": {
                                "description": "Sovereignty Hub's reagents",
                                "items": {
                                    "properties": {
                                        "amount": {
                                            "description": "Amount of reagent in the bay at the time of 'last_updated'",
                                            "examples": [1000],
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "burning_per_hour": {
                                            "description": "Amount of reagent burning per hour",
                                            "examples": [10],
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "type_id": {
                                            "examples": [587],
                                            "format": "int64",
                                            "type": "integer",
                                            "x-common-model": "true",
                                        },
                                    },
                                    "required": [
                                        "type_id",
                                        "amount",
                                        "burning_per_hour",
                                    ],
                                    "type": "object",
                                },
                                "type": "array",
                            },
                        },
                        "required": ["last_updated", "reagents"],
                        "type": "object",
                    },
                    "resources": {
                        "properties": {
                            "power": {
                                "properties": {
                                    "allocated": {
                                        "description": "Allocated power",
                                        "examples": [100],
                                        "format": "int64",
                                        "type": "integer",
                                    },
                                    "available": {
                                        "description": "Available power",
                                        "examples": [1000],
                                        "format": "int64",
                                        "type": "integer",
                                    },
                                },
                                "required": ["available", "allocated"],
                                "type": "object",
                            },
                            "workforce": {
                                "properties": {
                                    "allocated": {
                                        "description": "Allocated workforce",
                                        "examples": [100],
                                        "format": "int64",
                                        "type": "integer",
                                    },
                                    "available": {
                                        "description": "Available workforce",
                                        "examples": [1000],
                                        "format": "int64",
                                        "type": "integer",
                                    },
                                },
                                "required": ["available", "allocated"],
                                "type": "object",
                            },
                        },
                        "required": ["power", "workforce"],
                        "type": "object",
                    },
                    "solar_system_id": {
                        "examples": [30000001],
                        "format": "int64",
                        "type": "integer",
                        "x-common-model": "true",
                    },
                    "upgrades": {
                        "description": "Sovereignty Hub's installed upgrades",
                        "items": {
                            "properties": {
                                "power_state": {
                                    "description": "Upgrade's power state",
                                    "enum": [
                                        "Unspecified",
                                        "Online",
                                        "Offline",
                                        "Low",
                                        "Pending",
                                    ],
                                    "type": "string",
                                    "x-enum-descriptions": [
                                        "An unspecified power state",
                                        "Online",
                                        "Offline",
                                        "Not enough fuel/power/workforce",
                                        "Waiting for startup cost to be available",
                                    ],
                                },
                                "type_id": {
                                    "examples": [587],
                                    "format": "int64",
                                    "type": "integer",
                                    "x-common-model": "true",
                                },
                            },
                            "required": ["type_id", "power_state"],
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "vulnerability_window": {
                        "properties": {
                            "end": {
                                "description": "End time of the vulnerability window; if in the past, the Sovereignty Hub is in overtime",
                                "examples": ["2026-02-23T16:00:00Z"],
                                "format": "date-time",
                                "type": "string",
                            },
                            "start": {
                                "description": "Start time of the vulnerability window; if in the past, the Sovereignty Hub is vulnerable right now",
                                "examples": ["2026-02-23T12:00:00Z"],
                                "format": "date-time",
                                "type": "string",
                            },
                        },
                        "required": ["start", "end"],
                        "type": "object",
                    },
                    "workforce_transport": {
                        "properties": {
                            "configuration": {
                                "description": "Configured workforce transport",
                                "oneOf": [
                                    {
                                        "properties": {
                                            "import": {
                                                "properties": {
                                                    "sources": {
                                                        "description": "Sources",
                                                        "items": {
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
                                                            "required": [
                                                                "solar_system_id"
                                                            ],
                                                            "type": "object",
                                                        },
                                                        "type": "array",
                                                    }
                                                },
                                                "required": ["sources"],
                                                "type": "object",
                                            }
                                        },
                                        "title": "import",
                                        "type": "object",
                                    },
                                    {
                                        "properties": {
                                            "export": {
                                                "properties": {
                                                    "amount": {
                                                        "description": "Amount to be exported",
                                                        "examples": [1000],
                                                        "format": "int64",
                                                        "type": "integer",
                                                    },
                                                    "solar_system_id": {
                                                        "examples": [30000001],
                                                        "format": "int64",
                                                        "type": "integer",
                                                        "x-common-model": "true",
                                                    },
                                                },
                                                "required": ["amount"],
                                                "type": "object",
                                            }
                                        },
                                        "title": "export",
                                        "type": "object",
                                    },
                                    {
                                        "properties": {
                                            "transit": {
                                                "description": "Workforce is requested to be brought to transit",
                                                "type": ["boolean", "null"],
                                            }
                                        },
                                        "title": "transit",
                                        "type": "object",
                                    },
                                ],
                            },
                            "state": {
                                "description": "Current state of the workforce transport",
                                "oneOf": [
                                    {
                                        "properties": {
                                            "import": {
                                                "properties": {
                                                    "sources": {
                                                        "description": "Sources",
                                                        "items": {
                                                            "properties": {
                                                                "amount": {
                                                                    "description": "Amount imported",
                                                                    "examples": [1000],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                },
                                                                "solar_system_id": {
                                                                    "examples": [
                                                                        30000001
                                                                    ],
                                                                    "format": "int64",
                                                                    "type": "integer",
                                                                    "x-common-model": "true",
                                                                },
                                                            },
                                                            "required": [
                                                                "solar_system_id",
                                                                "amount",
                                                            ],
                                                            "type": "object",
                                                        },
                                                        "type": "array",
                                                    }
                                                },
                                                "required": ["sources"],
                                                "type": "object",
                                            }
                                        },
                                        "title": "import",
                                        "type": "object",
                                    },
                                    {
                                        "properties": {
                                            "export": {
                                                "properties": {
                                                    "amount": {
                                                        "description": "Amount exported",
                                                        "examples": [1000],
                                                        "format": "int64",
                                                        "type": "integer",
                                                    },
                                                    "solar_system_id": {
                                                        "examples": [30000001],
                                                        "format": "int64",
                                                        "type": "integer",
                                                        "x-common-model": "true",
                                                    },
                                                },
                                                "type": "object",
                                            }
                                        },
                                        "title": "export",
                                        "type": "object",
                                    },
                                    {
                                        "properties": {
                                            "transit": {
                                                "description": "Workforce is being brought to transit",
                                                "type": ["boolean", "null"],
                                            }
                                        },
                                        "title": "transit",
                                        "type": "object",
                                    },
                                ],
                            },
                        },
                        "required": ["configuration", "state"],
                        "type": "object",
                    },
                },
                "required": [
                    "id",
                    "solar_system_id",
                    "upgrades",
                    "reagent_bay",
                    "resources",
                    "workforce_transport",
                ],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_structures.GetCorporationsStructuresSovereigntyHubsDetailResponse,
                strict=True,
            )
        },
        one_of_decoders={
            200: {
                ("properties", "workforce_transport", "properties", "configuration"): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_structures.CorporationsStructuresSovereigntyHubsDetailTransportConfigurationOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_structures.CorporationsStructuresSovereigntyHubsDetailTransportConfigurationOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_structures.CorporationsStructuresSovereigntyHubsDetailTransportConfigurationOption3,
                        strict=True,
                    ),
                },
                ("properties", "workforce_transport", "properties", "state"): {
                    0: lambda value: msgspec.convert(
                        value,
                        type=_models_structures.CorporationsStructuresSovereigntyHubsDetailTransportStateOption1,
                        strict=True,
                    ),
                    1: lambda value: msgspec.convert(
                        value,
                        type=_models_structures.CorporationsStructuresSovereigntyHubsDetailTransportStateOption2,
                        strict=True,
                    ),
                    2: lambda value: msgspec.convert(
                        value,
                        type=_models_structures.CorporationsStructuresSovereigntyHubsDetailTransportStateOption3,
                        strict=True,
                    ),
                },
            }
        },
        one_of_tags={
            200: {
                ("properties", "workforce_transport", "properties", "configuration"): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsStructuresSovereigntyHubsDetail:200:properties/workforce_transport/properties/configuration:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsStructuresSovereigntyHubsDetail:200:properties/workforce_transport/properties/configuration:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsStructuresSovereigntyHubsDetail:200:properties/workforce_transport/properties/configuration:2",
                    ),
                },
                ("properties", "workforce_transport", "properties", "state"): {
                    0: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsStructuresSovereigntyHubsDetail:200:properties/workforce_transport/properties/state:0",
                    ),
                    1: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsStructuresSovereigntyHubsDetail:200:properties/workforce_transport/properties/state:1",
                    ),
                    2: (
                        "_eve_link_oneof_tag",
                        "GetCorporationsStructuresSovereigntyHubsDetail:200:properties/workforce_transport/properties/state:2",
                    ),
                },
            }
        },
    )
    return result


def validate_get_corporations_structures_sovereignty_hubs_listing(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_structures.GetCorporationsStructuresSovereigntyHubsListingResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsStructuresSovereigntyHubsListing.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_structures.GetCorporationsStructuresSovereigntyHubsListingResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsStructuresSovereigntyHubsListing",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "sovereignty_hubs": {
                        "description": "List of Sovereignty Hubs",
                        "items": {
                            "properties": {
                                "id": {
                                    "examples": [1000000000001],
                                    "format": "int64",
                                    "type": "integer",
                                    "x-common-model": "true",
                                },
                                "solar_system_id": {
                                    "examples": [30000001],
                                    "format": "int64",
                                    "type": "integer",
                                    "x-common-model": "true",
                                },
                            },
                            "required": ["id", "solar_system_id"],
                            "type": "object",
                        },
                        "type": "array",
                    }
                },
                "required": ["sovereignty_hubs"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_structures.GetCorporationsStructuresSovereigntyHubsListingResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_characters_structures_mercenary_dens_detail",
    "validate_get_characters_structures_mercenary_dens_listing",
    "validate_get_corporations_structures_skyhooks_detail",
    "validate_get_corporations_structures_skyhooks_listing",
    "validate_get_corporations_structures_sovereignty_hubs_detail",
    "validate_get_corporations_structures_sovereignty_hubs_listing",
]
