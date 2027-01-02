"""Generated response validators for the Planetary Interaction tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import planetary_interaction as _models_planetary_interaction


def validate_get_characters_character_id_planets_planet_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_planetary_interaction.GetCharactersCharacterIdPlanetsPlanetIdResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdPlanetsPlanetId.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[
            _models_planetary_interaction.GetCharactersCharacterIdPlanetsPlanetIdResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdPlanetsPlanetId",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "links": {
                        "items": {
                            "description": "link object",
                            "properties": {
                                "destination_pin_id": {
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "link_level": {"format": "int64", "type": "integer"},
                                "source_pin_id": {"format": "int64", "type": "integer"},
                            },
                            "required": [
                                "source_pin_id",
                                "destination_pin_id",
                                "link_level",
                            ],
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "pins": {
                        "items": {
                            "description": "pin object",
                            "properties": {
                                "contents": {
                                    "items": {
                                        "description": "content object",
                                        "properties": {
                                            "amount": {
                                                "format": "int64",
                                                "type": "integer",
                                            },
                                            "type_id": {
                                                "format": "int64",
                                                "type": "integer",
                                            },
                                        },
                                        "required": ["type_id", "amount"],
                                        "type": "object",
                                    },
                                    "type": "array",
                                },
                                "expiry_time": {
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "extractor_details": {
                                    "properties": {
                                        "cycle_time": {
                                            "description": "in seconds",
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "head_radius": {
                                            "format": "double",
                                            "type": "number",
                                        },
                                        "heads": {
                                            "items": {
                                                "description": "head object",
                                                "properties": {
                                                    "head_id": {
                                                        "format": "int64",
                                                        "type": "integer",
                                                    },
                                                    "latitude": {
                                                        "format": "double",
                                                        "type": "number",
                                                    },
                                                    "longitude": {
                                                        "format": "double",
                                                        "type": "number",
                                                    },
                                                },
                                                "required": [
                                                    "head_id",
                                                    "latitude",
                                                    "longitude",
                                                ],
                                                "type": "object",
                                            },
                                            "type": "array",
                                        },
                                        "product_type_id": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                        "qty_per_cycle": {
                                            "format": "int64",
                                            "type": "integer",
                                        },
                                    },
                                    "required": ["heads"],
                                    "type": "object",
                                },
                                "factory_details": {
                                    "properties": {
                                        "schematic_id": {
                                            "format": "int64",
                                            "type": "integer",
                                        }
                                    },
                                    "required": ["schematic_id"],
                                    "type": "object",
                                },
                                "install_time": {
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "last_cycle_start": {
                                    "format": "date-time",
                                    "type": "string",
                                },
                                "latitude": {"format": "double", "type": "number"},
                                "longitude": {"format": "double", "type": "number"},
                                "pin_id": {"format": "int64", "type": "integer"},
                                "schematic_id": {"format": "int64", "type": "integer"},
                                "type_id": {"format": "int64", "type": "integer"},
                            },
                            "required": ["pin_id", "type_id", "latitude", "longitude"],
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "routes": {
                        "items": {
                            "description": "route object",
                            "properties": {
                                "content_type_id": {
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "destination_pin_id": {
                                    "format": "int64",
                                    "type": "integer",
                                },
                                "quantity": {"format": "double", "type": "number"},
                                "route_id": {"format": "int64", "type": "integer"},
                                "source_pin_id": {"format": "int64", "type": "integer"},
                                "waypoints": {
                                    "description": "list of pin ID waypoints",
                                    "items": {
                                        "description": "waypoint integer",
                                        "format": "int64",
                                        "type": "integer",
                                    },
                                    "type": "array",
                                },
                            },
                            "required": [
                                "route_id",
                                "source_pin_id",
                                "destination_pin_id",
                                "content_type_id",
                                "quantity",
                            ],
                            "type": "object",
                        },
                        "type": "array",
                    },
                },
                "required": ["links", "pins", "routes"],
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_planetary_interaction.GetCharactersCharacterIdPlanetsPlanetIdResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_planets(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_planetary_interaction.GetCharactersCharacterIdPlanetsResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdPlanets.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_planetary_interaction.GetCharactersCharacterIdPlanetsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdPlanets",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "last_update": {"format": "date-time", "type": "string"},
                        "num_pins": {"format": "int64", "type": "integer"},
                        "owner_id": {"format": "int64", "type": "integer"},
                        "planet_id": {"format": "int64", "type": "integer"},
                        "planet_type": {
                            "enum": [
                                "temperate",
                                "barren",
                                "oceanic",
                                "ice",
                                "gas",
                                "lava",
                                "storm",
                                "plasma",
                            ],
                            "type": "string",
                        },
                        "solar_system_id": {"format": "int64", "type": "integer"},
                        "upgrade_level": {"format": "int64", "type": "integer"},
                    },
                    "required": [
                        "solar_system_id",
                        "planet_id",
                        "planet_type",
                        "owner_id",
                        "last_update",
                        "upgrade_level",
                        "num_pins",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_planetary_interaction.GetCharactersCharacterIdPlanetsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_customs_offices(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_planetary_interaction.GetCorporationsCorporationIdCustomsOfficesResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdCustomsOffices.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_planetary_interaction.GetCorporationsCorporationIdCustomsOfficesResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdCustomsOffices",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "alliance_tax_rate": {
                            "description": "Only present if alliance access is allowed",
                            "format": "double",
                            "type": "number",
                        },
                        "allow_access_with_standings": {
                            "description": "standing_level and any standing related tax rate only present when this is true",
                            "type": "boolean",
                        },
                        "allow_alliance_access": {"type": "boolean"},
                        "bad_standing_tax_rate": {"format": "double", "type": "number"},
                        "corporation_tax_rate": {"format": "double", "type": "number"},
                        "excellent_standing_tax_rate": {
                            "description": "Tax rate for entities with excellent level of standing, only present if this level is allowed, same for all other standing related tax rates",
                            "format": "double",
                            "type": "number",
                        },
                        "good_standing_tax_rate": {
                            "format": "double",
                            "type": "number",
                        },
                        "neutral_standing_tax_rate": {
                            "format": "double",
                            "type": "number",
                        },
                        "office_id": {
                            "description": "unique ID of this customs office",
                            "format": "int64",
                            "type": "integer",
                        },
                        "reinforce_exit_end": {"format": "int64", "type": "integer"},
                        "reinforce_exit_start": {
                            "description": "Together with reinforce_exit_end, marks a 2-hour or 6-hour (depending on the office type) period where this customs office could exit reinforcement mode during the day after initial attack",
                            "format": "int64",
                            "type": "integer",
                        },
                        "standing_level": {
                            "description": "Access is allowed only for entities with this level of standing or better",
                            "enum": ["bad", "excellent", "good", "neutral", "terrible"],
                            "type": "string",
                        },
                        "system_id": {
                            "description": "ID of the solar system this customs office is located in",
                            "format": "int64",
                            "type": "integer",
                        },
                        "terrible_standing_tax_rate": {
                            "format": "double",
                            "type": "number",
                        },
                        "type_id": {
                            "description": "ID of the type of this customs office",
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": [
                        "office_id",
                        "system_id",
                        "reinforce_exit_start",
                        "reinforce_exit_end",
                        "allow_alliance_access",
                        "allow_access_with_standings",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_planetary_interaction.GetCorporationsCorporationIdCustomsOfficesResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_characters_character_id_planets",
    "validate_get_characters_character_id_planets_planet_id",
    "validate_get_corporations_corporation_id_customs_offices",
]
