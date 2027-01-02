"""Generated response validators for the Industry tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import industry as _models_industry


def validate_get_characters_character_id_industry_jobs(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_industry.GetCharactersCharacterIdIndustryJobsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdIndustryJobs.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_industry.GetCharactersCharacterIdIndustryJobsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdIndustryJobs",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "activity_id": {
                            "description": "Job activity ID",
                            "format": "int64",
                            "type": "integer",
                        },
                        "blueprint_id": {"format": "int64", "type": "integer"},
                        "blueprint_location_id": {
                            "description": "Location ID of the location from which the blueprint was installed. Normally a station ID, but can also be an asset (e.g. container) or corporation facility",
                            "format": "int64",
                            "type": "integer",
                        },
                        "blueprint_type_id": {"format": "int64", "type": "integer"},
                        "completed_character_id": {
                            "description": "ID of the character which completed this job",
                            "format": "int64",
                            "type": "integer",
                        },
                        "completed_date": {
                            "description": "Date and time when this job was completed",
                            "format": "date-time",
                            "type": "string",
                        },
                        "cost": {
                            "description": "The sume of job installation fee and industry facility tax",
                            "format": "double",
                            "type": "number",
                        },
                        "duration": {
                            "description": "Job duration in seconds",
                            "format": "int64",
                            "type": "integer",
                        },
                        "end_date": {
                            "description": "Date and time when this job finished",
                            "format": "date-time",
                            "type": "string",
                        },
                        "facility_id": {
                            "description": "ID of the facility where this job is running",
                            "format": "int64",
                            "type": "integer",
                        },
                        "installer_id": {
                            "description": "ID of the character which installed this job",
                            "format": "int64",
                            "type": "integer",
                        },
                        "job_id": {
                            "description": "Unique job ID",
                            "format": "int64",
                            "type": "integer",
                        },
                        "licensed_runs": {
                            "description": "Number of runs blueprint is licensed for",
                            "format": "int64",
                            "type": "integer",
                        },
                        "output_location_id": {
                            "description": "Location ID of the location to which the output of the job will be delivered. Normally a station ID, but can also be a corporation facility",
                            "format": "int64",
                            "type": "integer",
                        },
                        "pause_date": {
                            "description": "Date and time when this job was paused (i.e. time when the facility where this job was installed went offline)",
                            "format": "date-time",
                            "type": "string",
                        },
                        "probability": {
                            "description": "Chance of success for invention",
                            "format": "double",
                            "type": "number",
                        },
                        "product_type_id": {
                            "description": "Type ID of product (manufactured, copied or invented)",
                            "format": "int64",
                            "type": "integer",
                        },
                        "runs": {
                            "description": "Number of runs for a manufacturing job, or number of copies to make for a blueprint copy",
                            "format": "int64",
                            "type": "integer",
                        },
                        "start_date": {
                            "description": "Date and time when this job started",
                            "format": "date-time",
                            "type": "string",
                        },
                        "station_id": {
                            "description": "ID of the station where industry facility is located",
                            "format": "int64",
                            "type": "integer",
                        },
                        "status": {
                            "enum": [
                                "active",
                                "cancelled",
                                "delivered",
                                "paused",
                                "ready",
                                "reverted",
                            ],
                            "type": "string",
                        },
                        "successful_runs": {
                            "description": "Number of successful runs for this job. Equal to runs unless this is an invention job",
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": [
                        "job_id",
                        "installer_id",
                        "facility_id",
                        "station_id",
                        "activity_id",
                        "blueprint_id",
                        "blueprint_type_id",
                        "blueprint_location_id",
                        "output_location_id",
                        "runs",
                        "status",
                        "duration",
                        "start_date",
                        "end_date",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_industry.GetCharactersCharacterIdIndustryJobsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_mining(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_industry.GetCharactersCharacterIdMiningResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdMining.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_industry.GetCharactersCharacterIdMiningResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdMining",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "date": {"format": "date", "type": "string"},
                        "quantity": {"format": "int64", "type": "integer"},
                        "solar_system_id": {"format": "int64", "type": "integer"},
                        "type_id": {"format": "int64", "type": "integer"},
                    },
                    "required": ["date", "solar_system_id", "type_id", "quantity"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_industry.GetCharactersCharacterIdMiningResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporation_corporation_id_mining_extractions(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_industry.GetCorporationCorporationIdMiningExtractionsResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationCorporationIdMiningExtractions.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_industry.GetCorporationCorporationIdMiningExtractionsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationCorporationIdMiningExtractions",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "chunk_arrival_time": {
                            "description": "The time at which the chunk being extracted will arrive and can be fractured by the moon mining drill.\n",
                            "format": "date-time",
                            "type": "string",
                        },
                        "extraction_start_time": {
                            "description": "The time at which the current extraction was initiated.\n",
                            "format": "date-time",
                            "type": "string",
                        },
                        "moon_id": {"format": "int64", "type": "integer"},
                        "natural_decay_time": {
                            "description": "The time at which the chunk being extracted will naturally fracture if it is not first fractured by the moon mining drill.\n",
                            "format": "date-time",
                            "type": "string",
                        },
                        "structure_id": {"format": "int64", "type": "integer"},
                    },
                    "required": [
                        "structure_id",
                        "moon_id",
                        "extraction_start_time",
                        "chunk_arrival_time",
                        "natural_decay_time",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_industry.GetCorporationCorporationIdMiningExtractionsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporation_corporation_id_mining_observers_observer_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_industry.GetCorporationCorporationIdMiningObserversObserverIdResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationCorporationIdMiningObserversObserverId.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_industry.GetCorporationCorporationIdMiningObserversObserverIdResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationCorporationIdMiningObserversObserverId",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "character_id": {
                            "description": "The character that did the mining\n",
                            "format": "int64",
                            "type": "integer",
                        },
                        "last_updated": {"format": "date", "type": "string"},
                        "quantity": {"format": "int64", "type": "integer"},
                        "recorded_corporation_id": {
                            "description": "The corporation id of the character at the time data was recorded.\n",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type_id": {"format": "int64", "type": "integer"},
                    },
                    "required": [
                        "last_updated",
                        "character_id",
                        "recorded_corporation_id",
                        "type_id",
                        "quantity",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_industry.GetCorporationCorporationIdMiningObserversObserverIdResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporation_corporation_id_mining_observers(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_industry.GetCorporationCorporationIdMiningObserversResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationCorporationIdMiningObservers.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_industry.GetCorporationCorporationIdMiningObserversResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationCorporationIdMiningObservers",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "last_updated": {"format": "date", "type": "string"},
                        "observer_id": {
                            "description": "The entity that was observing the asteroid field when it was mined.\n",
                            "format": "int64",
                            "type": "integer",
                        },
                        "observer_type": {
                            "description": "The category of the observing entity",
                            "enum": ["structure"],
                            "type": "string",
                        },
                    },
                    "required": ["last_updated", "observer_id", "observer_type"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_industry.GetCorporationCorporationIdMiningObserversResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_industry_jobs(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_industry.GetCorporationsCorporationIdIndustryJobsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdIndustryJobs.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_industry.GetCorporationsCorporationIdIndustryJobsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdIndustryJobs",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "activity_id": {
                            "description": "Job activity ID",
                            "format": "int64",
                            "type": "integer",
                        },
                        "blueprint_id": {"format": "int64", "type": "integer"},
                        "blueprint_location_id": {
                            "description": "Location ID of the location from which the blueprint was installed. Normally a station ID, but can also be an asset (e.g. container) or corporation facility",
                            "format": "int64",
                            "type": "integer",
                        },
                        "blueprint_type_id": {"format": "int64", "type": "integer"},
                        "completed_character_id": {
                            "description": "ID of the character which completed this job",
                            "format": "int64",
                            "type": "integer",
                        },
                        "completed_date": {
                            "description": "Date and time when this job was completed",
                            "format": "date-time",
                            "type": "string",
                        },
                        "cost": {
                            "description": "The sume of job installation fee and industry facility tax",
                            "format": "double",
                            "type": "number",
                        },
                        "duration": {
                            "description": "Job duration in seconds",
                            "format": "int64",
                            "type": "integer",
                        },
                        "end_date": {
                            "description": "Date and time when this job finished",
                            "format": "date-time",
                            "type": "string",
                        },
                        "facility_id": {
                            "description": "ID of the facility where this job is running",
                            "format": "int64",
                            "type": "integer",
                        },
                        "installer_id": {
                            "description": "ID of the character which installed this job",
                            "format": "int64",
                            "type": "integer",
                        },
                        "job_id": {
                            "description": "Unique job ID",
                            "format": "int64",
                            "type": "integer",
                        },
                        "licensed_runs": {
                            "description": "Number of runs blueprint is licensed for",
                            "format": "int64",
                            "type": "integer",
                        },
                        "location_id": {
                            "description": "ID of the location for the industry facility",
                            "format": "int64",
                            "type": "integer",
                        },
                        "output_location_id": {
                            "description": "Location ID of the location to which the output of the job will be delivered. Normally a station ID, but can also be a corporation facility",
                            "format": "int64",
                            "type": "integer",
                        },
                        "pause_date": {
                            "description": "Date and time when this job was paused (i.e. time when the facility where this job was installed went offline)",
                            "format": "date-time",
                            "type": "string",
                        },
                        "probability": {
                            "description": "Chance of success for invention",
                            "format": "double",
                            "type": "number",
                        },
                        "product_type_id": {
                            "description": "Type ID of product (manufactured, copied or invented)",
                            "format": "int64",
                            "type": "integer",
                        },
                        "runs": {
                            "description": "Number of runs for a manufacturing job, or number of copies to make for a blueprint copy",
                            "format": "int64",
                            "type": "integer",
                        },
                        "start_date": {
                            "description": "Date and time when this job started",
                            "format": "date-time",
                            "type": "string",
                        },
                        "status": {
                            "enum": [
                                "active",
                                "cancelled",
                                "delivered",
                                "paused",
                                "ready",
                                "reverted",
                            ],
                            "type": "string",
                        },
                        "successful_runs": {
                            "description": "Number of successful runs for this job. Equal to runs unless this is an invention job",
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": [
                        "job_id",
                        "installer_id",
                        "facility_id",
                        "location_id",
                        "activity_id",
                        "blueprint_id",
                        "blueprint_type_id",
                        "blueprint_location_id",
                        "output_location_id",
                        "runs",
                        "status",
                        "duration",
                        "start_date",
                        "end_date",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_industry.GetCorporationsCorporationIdIndustryJobsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_industry_facilities(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_industry.GetIndustryFacilitiesResponse] | ValidationFailure
):
    """Validate successful responses for GetIndustryFacilities.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_industry.GetIndustryFacilitiesResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetIndustryFacilities",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "facility_id": {
                            "description": "ID of the facility",
                            "format": "int64",
                            "type": "integer",
                        },
                        "owner_id": {
                            "description": "Owner of the facility",
                            "format": "int64",
                            "type": "integer",
                        },
                        "region_id": {
                            "description": "Region ID where the facility is",
                            "format": "int64",
                            "type": "integer",
                        },
                        "solar_system_id": {
                            "description": "Solar system ID where the facility is",
                            "format": "int64",
                            "type": "integer",
                        },
                        "tax": {
                            "description": "Tax imposed by the facility",
                            "format": "double",
                            "type": "number",
                        },
                        "type_id": {
                            "description": "Type ID of the facility",
                            "format": "int64",
                            "type": "integer",
                        },
                    },
                    "required": [
                        "facility_id",
                        "owner_id",
                        "type_id",
                        "solar_system_id",
                        "region_id",
                    ],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_industry.GetIndustryFacilitiesResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_industry_systems(
    success: EsiSuccess,
) -> ValidatedSuccess[_models_industry.GetIndustrySystemsResponse] | ValidationFailure:
    """Validate successful responses for GetIndustrySystems.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_industry.GetIndustrySystemsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetIndustrySystems",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "cost_indices": {
                            "items": {
                                "description": "cost_indice object",
                                "properties": {
                                    "activity": {
                                        "enum": [
                                            "copying",
                                            "duplicating",
                                            "invention",
                                            "manufacturing",
                                            "none",
                                            "reaction",
                                            "researching_material_efficiency",
                                            "researching_technology",
                                            "researching_time_efficiency",
                                            "reverse_engineering",
                                        ],
                                        "type": "string",
                                    },
                                    "cost_index": {
                                        "format": "double",
                                        "type": "number",
                                    },
                                },
                                "required": ["activity", "cost_index"],
                                "type": "object",
                            },
                            "type": "array",
                        },
                        "solar_system_id": {"format": "int64", "type": "integer"},
                    },
                    "required": ["solar_system_id", "cost_indices"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value, type=_models_industry.GetIndustrySystemsResponse, strict=True
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_get_characters_character_id_industry_jobs",
    "validate_get_characters_character_id_mining",
    "validate_get_corporation_corporation_id_mining_extractions",
    "validate_get_corporation_corporation_id_mining_observers",
    "validate_get_corporation_corporation_id_mining_observers_observer_id",
    "validate_get_corporations_corporation_id_industry_jobs",
    "validate_get_industry_facilities",
    "validate_get_industry_systems",
]
