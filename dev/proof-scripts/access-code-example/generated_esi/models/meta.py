"""Generated response models for Meta."""

from typing import Literal

import msgspec

type MetaChangelogEntryMethodEnum = Literal["GET", "POST", "PUT", "DELETE"]

type MetaChangelogEntryTypeEnum = Literal["breaking", "changed", "new", "removed"]


class MetaChangelogEntry(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetMetaChangelog."""

    compatibility_date: str
    description: str
    method: MetaChangelogEntryMethodEnum
    path: str
    type: MetaChangelogEntryTypeEnum


class GetMetaChangelogResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetMetaChangelog."""

    changelog: dict[str, list[MetaChangelogEntry]]


class GetMetaCompatibilityDatesResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetMetaCompatibilityDates."""

    compatibility_dates: list[str]


class MetaNameEntry(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetMetaName."""

    date: str
    name: str


class GetMetaNameResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetMetaName."""

    current: str
    history: list[MetaNameEntry]


type MetaStatusRouteMethodEnum = Literal["GET", "POST", "PUT", "DELETE"]

type MetaStatusRouteStatusEnum = Literal[
    "Unknown", "OK", "Degraded", "Down", "Recovering"
]


class MetaStatusRoute(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetMetaStatus."""

    method: MetaStatusRouteMethodEnum
    path: str
    status: MetaStatusRouteStatusEnum


class GetMetaStatusResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetMetaStatus."""

    routes: list[MetaStatusRoute]


__all__ = [
    "GetMetaChangelogResponse",
    "GetMetaCompatibilityDatesResponse",
    "GetMetaNameResponse",
    "GetMetaStatusResponse",
    "MetaChangelogEntry",
    "MetaChangelogEntryMethodEnum",
    "MetaChangelogEntryTypeEnum",
    "MetaNameEntry",
    "MetaStatusRoute",
    "MetaStatusRouteMethodEnum",
    "MetaStatusRouteStatusEnum",
]
