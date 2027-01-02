"""Generated response models for Industry."""

from typing import Literal

import msgspec

type GetCharactersCharacterIdIndustryJobsResponseItemStatusEnum = Literal[
    "active", "cancelled", "delivered", "paused", "ready", "reverted"
]


class GetCharactersCharacterIdIndustryJobsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdIndustryJobs."""

    activity_id: int
    blueprint_id: int
    blueprint_location_id: int
    blueprint_type_id: int
    completed_character_id: int | msgspec.UnsetType = msgspec.UNSET
    completed_date: str | msgspec.UnsetType = msgspec.UNSET
    cost: float | msgspec.UnsetType = msgspec.UNSET
    duration: int
    end_date: str
    facility_id: int
    installer_id: int
    job_id: int
    licensed_runs: int | msgspec.UnsetType = msgspec.UNSET
    output_location_id: int
    pause_date: str | msgspec.UnsetType = msgspec.UNSET
    probability: float | msgspec.UnsetType = msgspec.UNSET
    product_type_id: int | msgspec.UnsetType = msgspec.UNSET
    runs: int
    start_date: str
    station_id: int
    status: GetCharactersCharacterIdIndustryJobsResponseItemStatusEnum
    successful_runs: int | msgspec.UnsetType = msgspec.UNSET


type GetCharactersCharacterIdIndustryJobsResponse = list[
    GetCharactersCharacterIdIndustryJobsResponseItem
]


class GetCharactersCharacterIdMiningResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdMining."""

    date: str
    quantity: int
    solar_system_id: int
    type_id: int


type GetCharactersCharacterIdMiningResponse = list[
    GetCharactersCharacterIdMiningResponseItem
]


class GetCorporationCorporationIdMiningExtractionsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationCorporationIdMiningExtractions."""

    chunk_arrival_time: str
    extraction_start_time: str
    moon_id: int
    natural_decay_time: str
    structure_id: int


type GetCorporationCorporationIdMiningExtractionsResponse = list[
    GetCorporationCorporationIdMiningExtractionsResponseItem
]


class GetCorporationCorporationIdMiningObserversObserverIdResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationCorporationIdMiningObserversObserverId."""

    character_id: int
    last_updated: str
    quantity: int
    recorded_corporation_id: int
    type_id: int


type GetCorporationCorporationIdMiningObserversObserverIdResponse = list[
    GetCorporationCorporationIdMiningObserversObserverIdResponseItem
]

type GetCorporationCorporationIdMiningObserversResponseItemObserverTypeEnum = Literal[
    "structure"
]


class GetCorporationCorporationIdMiningObserversResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationCorporationIdMiningObservers."""

    last_updated: str
    observer_id: int
    observer_type: (
        GetCorporationCorporationIdMiningObserversResponseItemObserverTypeEnum
    )


type GetCorporationCorporationIdMiningObserversResponse = list[
    GetCorporationCorporationIdMiningObserversResponseItem
]

type GetCorporationsCorporationIdIndustryJobsResponseItemStatusEnum = Literal[
    "active", "cancelled", "delivered", "paused", "ready", "reverted"
]


class GetCorporationsCorporationIdIndustryJobsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdIndustryJobs."""

    activity_id: int
    blueprint_id: int
    blueprint_location_id: int
    blueprint_type_id: int
    completed_character_id: int | msgspec.UnsetType = msgspec.UNSET
    completed_date: str | msgspec.UnsetType = msgspec.UNSET
    cost: float | msgspec.UnsetType = msgspec.UNSET
    duration: int
    end_date: str
    facility_id: int
    installer_id: int
    job_id: int
    licensed_runs: int | msgspec.UnsetType = msgspec.UNSET
    location_id: int
    output_location_id: int
    pause_date: str | msgspec.UnsetType = msgspec.UNSET
    probability: float | msgspec.UnsetType = msgspec.UNSET
    product_type_id: int | msgspec.UnsetType = msgspec.UNSET
    runs: int
    start_date: str
    status: GetCorporationsCorporationIdIndustryJobsResponseItemStatusEnum
    successful_runs: int | msgspec.UnsetType = msgspec.UNSET


type GetCorporationsCorporationIdIndustryJobsResponse = list[
    GetCorporationsCorporationIdIndustryJobsResponseItem
]


class GetIndustryFacilitiesResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetIndustryFacilities."""

    facility_id: int
    owner_id: int
    region_id: int
    solar_system_id: int
    tax: float | msgspec.UnsetType = msgspec.UNSET
    type_id: int


type GetIndustryFacilitiesResponse = list[GetIndustryFacilitiesResponseItem]

type GetIndustrySystemsResponseItemCostIndicesItemActivityEnum = Literal[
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
]


class GetIndustrySystemsResponseItemCostIndicesItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetIndustrySystems.

    cost_indice object
    """

    activity: GetIndustrySystemsResponseItemCostIndicesItemActivityEnum
    cost_index: float


class GetIndustrySystemsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetIndustrySystems."""

    cost_indices: list[GetIndustrySystemsResponseItemCostIndicesItem]
    solar_system_id: int


type GetIndustrySystemsResponse = list[GetIndustrySystemsResponseItem]

__all__ = [
    "GetCharactersCharacterIdIndustryJobsResponse",
    "GetCharactersCharacterIdIndustryJobsResponseItem",
    "GetCharactersCharacterIdIndustryJobsResponseItemStatusEnum",
    "GetCharactersCharacterIdMiningResponse",
    "GetCharactersCharacterIdMiningResponseItem",
    "GetCorporationCorporationIdMiningExtractionsResponse",
    "GetCorporationCorporationIdMiningExtractionsResponseItem",
    "GetCorporationCorporationIdMiningObserversObserverIdResponse",
    "GetCorporationCorporationIdMiningObserversObserverIdResponseItem",
    "GetCorporationCorporationIdMiningObserversResponse",
    "GetCorporationCorporationIdMiningObserversResponseItem",
    "GetCorporationCorporationIdMiningObserversResponseItemObserverTypeEnum",
    "GetCorporationsCorporationIdIndustryJobsResponse",
    "GetCorporationsCorporationIdIndustryJobsResponseItem",
    "GetCorporationsCorporationIdIndustryJobsResponseItemStatusEnum",
    "GetIndustryFacilitiesResponse",
    "GetIndustryFacilitiesResponseItem",
    "GetIndustrySystemsResponse",
    "GetIndustrySystemsResponseItem",
    "GetIndustrySystemsResponseItemCostIndicesItem",
    "GetIndustrySystemsResponseItemCostIndicesItemActivityEnum",
]
