"""Generated response models for Contacts."""

from typing import Literal

import msgspec

type DeleteCharactersCharacterIdContactsResponse = None


class GetAlliancesAllianceIdContactsLabelsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetAlliancesAllianceIdContactsLabels."""

    label_id: int
    label_name: str


type GetAlliancesAllianceIdContactsLabelsResponse = list[
    GetAlliancesAllianceIdContactsLabelsResponseItem
]

type GetAlliancesAllianceIdContactsResponseItemContactTypeEnum = Literal[
    "character", "corporation", "alliance", "faction"
]


class GetAlliancesAllianceIdContactsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetAlliancesAllianceIdContacts."""

    contact_id: int
    contact_type: GetAlliancesAllianceIdContactsResponseItemContactTypeEnum
    label_ids: list[int] | msgspec.UnsetType = msgspec.UNSET
    standing: float


type GetAlliancesAllianceIdContactsResponse = list[
    GetAlliancesAllianceIdContactsResponseItem
]


class GetCharactersCharacterIdContactsLabelsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdContactsLabels."""

    label_id: int
    label_name: str


type GetCharactersCharacterIdContactsLabelsResponse = list[
    GetCharactersCharacterIdContactsLabelsResponseItem
]

type GetCharactersCharacterIdContactsResponseItemContactTypeEnum = Literal[
    "character", "corporation", "alliance", "faction"
]


class GetCharactersCharacterIdContactsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdContacts."""

    contact_id: int
    contact_type: GetCharactersCharacterIdContactsResponseItemContactTypeEnum
    is_blocked: bool | msgspec.UnsetType = msgspec.UNSET
    is_watched: bool | msgspec.UnsetType = msgspec.UNSET
    label_ids: list[int] | msgspec.UnsetType = msgspec.UNSET
    standing: float


type GetCharactersCharacterIdContactsResponse = list[
    GetCharactersCharacterIdContactsResponseItem
]


class GetCorporationsCorporationIdContactsLabelsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdContactsLabels."""

    label_id: int
    label_name: str


type GetCorporationsCorporationIdContactsLabelsResponse = list[
    GetCorporationsCorporationIdContactsLabelsResponseItem
]

type GetCorporationsCorporationIdContactsResponseItemContactTypeEnum = Literal[
    "character", "corporation", "alliance", "faction"
]


class GetCorporationsCorporationIdContactsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCorporationsCorporationIdContacts."""

    contact_id: int
    contact_type: GetCorporationsCorporationIdContactsResponseItemContactTypeEnum
    is_watched: bool | msgspec.UnsetType = msgspec.UNSET
    label_ids: list[int] | msgspec.UnsetType = msgspec.UNSET
    standing: float


type GetCorporationsCorporationIdContactsResponse = list[
    GetCorporationsCorporationIdContactsResponseItem
]

type PostCharactersCharacterIdContactsResponse = list[int]

type PutCharactersCharacterIdContactsResponse = None

__all__ = [
    "DeleteCharactersCharacterIdContactsResponse",
    "GetAlliancesAllianceIdContactsLabelsResponse",
    "GetAlliancesAllianceIdContactsLabelsResponseItem",
    "GetAlliancesAllianceIdContactsResponse",
    "GetAlliancesAllianceIdContactsResponseItem",
    "GetAlliancesAllianceIdContactsResponseItemContactTypeEnum",
    "GetCharactersCharacterIdContactsLabelsResponse",
    "GetCharactersCharacterIdContactsLabelsResponseItem",
    "GetCharactersCharacterIdContactsResponse",
    "GetCharactersCharacterIdContactsResponseItem",
    "GetCharactersCharacterIdContactsResponseItemContactTypeEnum",
    "GetCorporationsCorporationIdContactsLabelsResponse",
    "GetCorporationsCorporationIdContactsLabelsResponseItem",
    "GetCorporationsCorporationIdContactsResponse",
    "GetCorporationsCorporationIdContactsResponseItem",
    "GetCorporationsCorporationIdContactsResponseItemContactTypeEnum",
    "PostCharactersCharacterIdContactsResponse",
    "PutCharactersCharacterIdContactsResponse",
]
