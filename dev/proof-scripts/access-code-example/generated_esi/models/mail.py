"""Generated response models for Mail."""

from typing import Literal

import msgspec

type DeleteCharactersCharacterIdMailLabelsLabelIdResponse = None

type DeleteCharactersCharacterIdMailMailIdResponse = None

type GetCharactersCharacterIdMailLabelsResponseLabelsItemColorEnum = Literal[
    "#0000fe",
    "#006634",
    "#0099ff",
    "#00ff33",
    "#01ffff",
    "#349800",
    "#660066",
    "#666666",
    "#999999",
    "#99ffff",
    "#9a0000",
    "#ccff9a",
    "#e6e6e6",
    "#fe0000",
    "#ff6600",
    "#ffff01",
    "#ffffcd",
    "#ffffff",
]


class GetCharactersCharacterIdMailLabelsResponseLabelsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdMailLabels.

    label object
    """

    color: (
        GetCharactersCharacterIdMailLabelsResponseLabelsItemColorEnum
        | msgspec.UnsetType
    ) = msgspec.UNSET
    label_id: int | msgspec.UnsetType = msgspec.UNSET
    name: str | msgspec.UnsetType = msgspec.UNSET
    unread_count: int | msgspec.UnsetType = msgspec.UNSET


class GetCharactersCharacterIdMailLabelsResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdMailLabels."""

    labels: (
        list[GetCharactersCharacterIdMailLabelsResponseLabelsItem] | msgspec.UnsetType
    ) = msgspec.UNSET
    total_unread_count: int | msgspec.UnsetType = msgspec.UNSET


class GetCharactersCharacterIdMailListsResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdMailLists."""

    mailing_list_id: int
    name: str


type GetCharactersCharacterIdMailListsResponse = list[
    GetCharactersCharacterIdMailListsResponseItem
]

type GetCharactersCharacterIdMailMailIdResponseRecipientsItemRecipientTypeEnum = (
    Literal["alliance", "character", "corporation", "mailing_list"]
)


class GetCharactersCharacterIdMailMailIdResponseRecipientsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdMailMailId.

    recipient object
    """

    recipient_id: int
    recipient_type: (
        GetCharactersCharacterIdMailMailIdResponseRecipientsItemRecipientTypeEnum
    )


class GetCharactersCharacterIdMailMailIdResponse(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdMailMailId."""

    body: str | msgspec.UnsetType = msgspec.UNSET
    from_2: int | msgspec.UnsetType = msgspec.field(name="from", default=msgspec.UNSET)
    labels: list[int] | msgspec.UnsetType = msgspec.UNSET
    read: bool | msgspec.UnsetType = msgspec.UNSET
    recipients: (
        list[GetCharactersCharacterIdMailMailIdResponseRecipientsItem]
        | msgspec.UnsetType
    ) = msgspec.UNSET
    subject: str | msgspec.UnsetType = msgspec.UNSET
    timestamp: str | msgspec.UnsetType = msgspec.UNSET


type GetCharactersCharacterIdMailResponseItemRecipientsItemRecipientTypeEnum = Literal[
    "alliance", "character", "corporation", "mailing_list"
]


class GetCharactersCharacterIdMailResponseItemRecipientsItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdMail.

    recipient object
    """

    recipient_id: int
    recipient_type: (
        GetCharactersCharacterIdMailResponseItemRecipientsItemRecipientTypeEnum
    )


class GetCharactersCharacterIdMailResponseItem(
    msgspec.Struct, frozen=True, forbid_unknown_fields=True, kw_only=True
):
    """Response object for GetCharactersCharacterIdMail."""

    from_2: int | msgspec.UnsetType = msgspec.field(name="from", default=msgspec.UNSET)
    is_read: bool | msgspec.UnsetType = msgspec.UNSET
    labels: list[int] | msgspec.UnsetType = msgspec.UNSET
    mail_id: int | msgspec.UnsetType = msgspec.UNSET
    recipients: (
        list[GetCharactersCharacterIdMailResponseItemRecipientsItem] | msgspec.UnsetType
    ) = msgspec.UNSET
    subject: str | msgspec.UnsetType = msgspec.UNSET
    timestamp: str | msgspec.UnsetType = msgspec.UNSET


type GetCharactersCharacterIdMailResponse = list[
    GetCharactersCharacterIdMailResponseItem
]

type PostCharactersCharacterIdMailLabelsResponse = int

type PostCharactersCharacterIdMailResponse = int

type PutCharactersCharacterIdMailMailIdResponse = None

__all__ = [
    "DeleteCharactersCharacterIdMailLabelsLabelIdResponse",
    "DeleteCharactersCharacterIdMailMailIdResponse",
    "GetCharactersCharacterIdMailLabelsResponse",
    "GetCharactersCharacterIdMailLabelsResponseLabelsItem",
    "GetCharactersCharacterIdMailLabelsResponseLabelsItemColorEnum",
    "GetCharactersCharacterIdMailListsResponse",
    "GetCharactersCharacterIdMailListsResponseItem",
    "GetCharactersCharacterIdMailMailIdResponse",
    "GetCharactersCharacterIdMailMailIdResponseRecipientsItem",
    "GetCharactersCharacterIdMailMailIdResponseRecipientsItemRecipientTypeEnum",
    "GetCharactersCharacterIdMailResponse",
    "GetCharactersCharacterIdMailResponseItem",
    "GetCharactersCharacterIdMailResponseItemRecipientsItem",
    "GetCharactersCharacterIdMailResponseItemRecipientsItemRecipientTypeEnum",
    "PostCharactersCharacterIdMailLabelsResponse",
    "PostCharactersCharacterIdMailResponse",
    "PutCharactersCharacterIdMailMailIdResponse",
]
