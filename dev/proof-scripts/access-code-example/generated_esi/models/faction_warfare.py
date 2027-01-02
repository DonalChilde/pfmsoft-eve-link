"""Generated response models for Faction Warfare."""

from typing import Literal

import msgspec


class GetCharactersCharacterIdFwStatsResponseKills(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdFwStats.

    Summary of kills done by the given character against enemy factions
    """

    last_week: int
    total: int
    yesterday: int


class GetCharactersCharacterIdFwStatsResponseVictoryPoints(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdFwStats.

    Summary of victory points gained by the given character for the enlisted faction
    """

    last_week: int
    total: int
    yesterday: int


class GetCharactersCharacterIdFwStatsResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdFwStats."""

    current_rank: int | msgspec.UnsetType = msgspec.UNSET
    enlisted_on: str | msgspec.UnsetType = msgspec.UNSET
    faction_id: int | msgspec.UnsetType = msgspec.UNSET
    highest_rank: int | msgspec.UnsetType = msgspec.UNSET
    kills: GetCharactersCharacterIdFwStatsResponseKills
    victory_points: GetCharactersCharacterIdFwStatsResponseVictoryPoints


class GetCorporationsCorporationIdFwStatsResponseKills(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdFwStats.

    Summary of kills done by the given corporation against enemy factions
    """

    last_week: int
    total: int
    yesterday: int


class GetCorporationsCorporationIdFwStatsResponseVictoryPoints(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdFwStats.

    Summary of victory points gained by the given corporation for the enlisted faction
    """

    last_week: int
    total: int
    yesterday: int


class GetCorporationsCorporationIdFwStatsResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdFwStats."""

    enlisted_on: str | msgspec.UnsetType = msgspec.UNSET
    faction_id: int | msgspec.UnsetType = msgspec.UNSET
    kills: GetCorporationsCorporationIdFwStatsResponseKills
    pilots: int | msgspec.UnsetType = msgspec.UNSET
    victory_points: GetCorporationsCorporationIdFwStatsResponseVictoryPoints


class GetFwLeaderboardsCharactersResponseKillsActiveTotalItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboardsCharacters.

    active_total object
    """

    amount: int | msgspec.UnsetType = msgspec.UNSET
    character_id: int | msgspec.UnsetType = msgspec.UNSET


class GetFwLeaderboardsCharactersResponseKillsLastWeekItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboardsCharacters.

    last_week object
    """

    amount: int | msgspec.UnsetType = msgspec.UNSET
    character_id: int | msgspec.UnsetType = msgspec.UNSET


class GetFwLeaderboardsCharactersResponseKillsYesterdayItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboardsCharacters.

    yesterday object
    """

    amount: int | msgspec.UnsetType = msgspec.UNSET
    character_id: int | msgspec.UnsetType = msgspec.UNSET


class GetFwLeaderboardsCharactersResponseKills(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboardsCharacters.

    Top 100 rankings of pilots by number of kills from yesterday, last week and in total
    """

    active_total: list[GetFwLeaderboardsCharactersResponseKillsActiveTotalItem]
    last_week: list[GetFwLeaderboardsCharactersResponseKillsLastWeekItem]
    yesterday: list[GetFwLeaderboardsCharactersResponseKillsYesterdayItem]


class GetFwLeaderboardsCharactersResponseVictoryPointsActiveTotalItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboardsCharacters.

    active_total object
    """

    amount: int | msgspec.UnsetType = msgspec.UNSET
    character_id: int | msgspec.UnsetType = msgspec.UNSET


class GetFwLeaderboardsCharactersResponseVictoryPointsLastWeekItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboardsCharacters.

    last_week object
    """

    amount: int | msgspec.UnsetType = msgspec.UNSET
    character_id: int | msgspec.UnsetType = msgspec.UNSET


class GetFwLeaderboardsCharactersResponseVictoryPointsYesterdayItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboardsCharacters.

    yesterday object
    """

    amount: int | msgspec.UnsetType = msgspec.UNSET
    character_id: int | msgspec.UnsetType = msgspec.UNSET


class GetFwLeaderboardsCharactersResponseVictoryPoints(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboardsCharacters.

    Top 100 rankings of pilots by victory points from yesterday, last week and in total
    """

    active_total: list[GetFwLeaderboardsCharactersResponseVictoryPointsActiveTotalItem]
    last_week: list[GetFwLeaderboardsCharactersResponseVictoryPointsLastWeekItem]
    yesterday: list[GetFwLeaderboardsCharactersResponseVictoryPointsYesterdayItem]


class GetFwLeaderboardsCharactersResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboardsCharacters."""

    kills: GetFwLeaderboardsCharactersResponseKills
    victory_points: GetFwLeaderboardsCharactersResponseVictoryPoints


class GetFwLeaderboardsCorporationsResponseKillsActiveTotalItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboardsCorporations.

    active_total object
    """

    amount: int | msgspec.UnsetType = msgspec.UNSET
    corporation_id: int | msgspec.UnsetType = msgspec.UNSET


class GetFwLeaderboardsCorporationsResponseKillsLastWeekItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboardsCorporations.

    last_week object
    """

    amount: int | msgspec.UnsetType = msgspec.UNSET
    corporation_id: int | msgspec.UnsetType = msgspec.UNSET


class GetFwLeaderboardsCorporationsResponseKillsYesterdayItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboardsCorporations.

    yesterday object
    """

    amount: int | msgspec.UnsetType = msgspec.UNSET
    corporation_id: int | msgspec.UnsetType = msgspec.UNSET


class GetFwLeaderboardsCorporationsResponseKills(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboardsCorporations.

    Top 10 rankings of corporations by number of kills from yesterday, last week and in total
    """

    active_total: list[GetFwLeaderboardsCorporationsResponseKillsActiveTotalItem]
    last_week: list[GetFwLeaderboardsCorporationsResponseKillsLastWeekItem]
    yesterday: list[GetFwLeaderboardsCorporationsResponseKillsYesterdayItem]


class GetFwLeaderboardsCorporationsResponseVictoryPointsActiveTotalItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboardsCorporations.

    active_total object
    """

    amount: int | msgspec.UnsetType = msgspec.UNSET
    corporation_id: int | msgspec.UnsetType = msgspec.UNSET


class GetFwLeaderboardsCorporationsResponseVictoryPointsLastWeekItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboardsCorporations.

    last_week object
    """

    amount: int | msgspec.UnsetType = msgspec.UNSET
    corporation_id: int | msgspec.UnsetType = msgspec.UNSET


class GetFwLeaderboardsCorporationsResponseVictoryPointsYesterdayItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboardsCorporations.

    yesterday object
    """

    amount: int | msgspec.UnsetType = msgspec.UNSET
    corporation_id: int | msgspec.UnsetType = msgspec.UNSET


class GetFwLeaderboardsCorporationsResponseVictoryPoints(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboardsCorporations.

    Top 10 rankings of corporations by victory points from yesterday, last week and in total
    """

    active_total: list[
        GetFwLeaderboardsCorporationsResponseVictoryPointsActiveTotalItem
    ]
    last_week: list[GetFwLeaderboardsCorporationsResponseVictoryPointsLastWeekItem]
    yesterday: list[GetFwLeaderboardsCorporationsResponseVictoryPointsYesterdayItem]


class GetFwLeaderboardsCorporationsResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboardsCorporations."""

    kills: GetFwLeaderboardsCorporationsResponseKills
    victory_points: GetFwLeaderboardsCorporationsResponseVictoryPoints


class GetFwLeaderboardsResponseKillsActiveTotalItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboards.

    active_total object
    """

    amount: int | msgspec.UnsetType = msgspec.UNSET
    faction_id: int | msgspec.UnsetType = msgspec.UNSET


class GetFwLeaderboardsResponseKillsLastWeekItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboards.

    last_week object
    """

    amount: int | msgspec.UnsetType = msgspec.UNSET
    faction_id: int | msgspec.UnsetType = msgspec.UNSET


class GetFwLeaderboardsResponseKillsYesterdayItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboards.

    yesterday object
    """

    amount: int | msgspec.UnsetType = msgspec.UNSET
    faction_id: int | msgspec.UnsetType = msgspec.UNSET


class GetFwLeaderboardsResponseKills(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboards.

    Top 4 rankings of factions by number of kills from yesterday, last week and in total
    """

    active_total: list[GetFwLeaderboardsResponseKillsActiveTotalItem]
    last_week: list[GetFwLeaderboardsResponseKillsLastWeekItem]
    yesterday: list[GetFwLeaderboardsResponseKillsYesterdayItem]


class GetFwLeaderboardsResponseVictoryPointsActiveTotalItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboards.

    active_total object
    """

    amount: int | msgspec.UnsetType = msgspec.UNSET
    faction_id: int | msgspec.UnsetType = msgspec.UNSET


class GetFwLeaderboardsResponseVictoryPointsLastWeekItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboards.

    last_week object
    """

    amount: int | msgspec.UnsetType = msgspec.UNSET
    faction_id: int | msgspec.UnsetType = msgspec.UNSET


class GetFwLeaderboardsResponseVictoryPointsYesterdayItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboards.

    yesterday object
    """

    amount: int | msgspec.UnsetType = msgspec.UNSET
    faction_id: int | msgspec.UnsetType = msgspec.UNSET


class GetFwLeaderboardsResponseVictoryPoints(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboards.

    Top 4 rankings of factions by victory points from yesterday, last week and in total
    """

    active_total: list[GetFwLeaderboardsResponseVictoryPointsActiveTotalItem]
    last_week: list[GetFwLeaderboardsResponseVictoryPointsLastWeekItem]
    yesterday: list[GetFwLeaderboardsResponseVictoryPointsYesterdayItem]


class GetFwLeaderboardsResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwLeaderboards."""

    kills: GetFwLeaderboardsResponseKills
    victory_points: GetFwLeaderboardsResponseVictoryPoints


class GetFwStatsResponseItemKills(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwStats.

    Summary of kills against an enemy faction for the given faction
    """

    last_week: int
    total: int
    yesterday: int


class GetFwStatsResponseItemVictoryPoints(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwStats.

    Summary of victory points gained for the given faction
    """

    last_week: int
    total: int
    yesterday: int


class GetFwStatsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwStats."""

    faction_id: int
    kills: GetFwStatsResponseItemKills
    pilots: int
    systems_controlled: int
    victory_points: GetFwStatsResponseItemVictoryPoints


type GetFwStatsResponse = list[GetFwStatsResponseItem]

type GetFwSystemsResponseItemContestedEnum = Literal[
    "captured", "contested", "uncontested", "vulnerable"
]


class GetFwSystemsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwSystems."""

    contested: GetFwSystemsResponseItemContestedEnum
    occupier_faction_id: int
    owner_faction_id: int
    solar_system_id: int
    victory_points: int
    victory_points_threshold: int


type GetFwSystemsResponse = list[GetFwSystemsResponseItem]


class GetFwWarsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetFwWars."""

    against_id: int
    faction_id: int


type GetFwWarsResponse = list[GetFwWarsResponseItem]

__all__ = [
    "GetCharactersCharacterIdFwStatsResponse",
    "GetCharactersCharacterIdFwStatsResponseKills",
    "GetCharactersCharacterIdFwStatsResponseVictoryPoints",
    "GetCorporationsCorporationIdFwStatsResponse",
    "GetCorporationsCorporationIdFwStatsResponseKills",
    "GetCorporationsCorporationIdFwStatsResponseVictoryPoints",
    "GetFwLeaderboardsCharactersResponse",
    "GetFwLeaderboardsCharactersResponseKills",
    "GetFwLeaderboardsCharactersResponseKillsActiveTotalItem",
    "GetFwLeaderboardsCharactersResponseKillsLastWeekItem",
    "GetFwLeaderboardsCharactersResponseKillsYesterdayItem",
    "GetFwLeaderboardsCharactersResponseVictoryPoints",
    "GetFwLeaderboardsCharactersResponseVictoryPointsActiveTotalItem",
    "GetFwLeaderboardsCharactersResponseVictoryPointsLastWeekItem",
    "GetFwLeaderboardsCharactersResponseVictoryPointsYesterdayItem",
    "GetFwLeaderboardsCorporationsResponse",
    "GetFwLeaderboardsCorporationsResponseKills",
    "GetFwLeaderboardsCorporationsResponseKillsActiveTotalItem",
    "GetFwLeaderboardsCorporationsResponseKillsLastWeekItem",
    "GetFwLeaderboardsCorporationsResponseKillsYesterdayItem",
    "GetFwLeaderboardsCorporationsResponseVictoryPoints",
    "GetFwLeaderboardsCorporationsResponseVictoryPointsActiveTotalItem",
    "GetFwLeaderboardsCorporationsResponseVictoryPointsLastWeekItem",
    "GetFwLeaderboardsCorporationsResponseVictoryPointsYesterdayItem",
    "GetFwLeaderboardsResponse",
    "GetFwLeaderboardsResponseKills",
    "GetFwLeaderboardsResponseKillsActiveTotalItem",
    "GetFwLeaderboardsResponseKillsLastWeekItem",
    "GetFwLeaderboardsResponseKillsYesterdayItem",
    "GetFwLeaderboardsResponseVictoryPoints",
    "GetFwLeaderboardsResponseVictoryPointsActiveTotalItem",
    "GetFwLeaderboardsResponseVictoryPointsLastWeekItem",
    "GetFwLeaderboardsResponseVictoryPointsYesterdayItem",
    "GetFwStatsResponse",
    "GetFwStatsResponseItem",
    "GetFwStatsResponseItemKills",
    "GetFwStatsResponseItemVictoryPoints",
    "GetFwSystemsResponse",
    "GetFwSystemsResponseItem",
    "GetFwSystemsResponseItemContestedEnum",
    "GetFwWarsResponse",
    "GetFwWarsResponseItem",
]
