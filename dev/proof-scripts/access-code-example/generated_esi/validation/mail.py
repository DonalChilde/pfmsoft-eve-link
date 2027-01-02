"""Generated response validators for the Mail tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import mail as _models_mail


def validate_delete_characters_character_id_mail_labels_label_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_mail.DeleteCharactersCharacterIdMailLabelsLabelIdResponse]
    | ValidationFailure
):
    """Validate successful responses for DeleteCharactersCharacterIdMailLabelsLabelId.

    Success response shapes:
    - 204: no body - Label deleted
    """
    result: (
        ValidatedSuccess[
            _models_mail.DeleteCharactersCharacterIdMailLabelsLabelIdResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="DeleteCharactersCharacterIdMailLabelsLabelId",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_delete_characters_character_id_mail_mail_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_mail.DeleteCharactersCharacterIdMailMailIdResponse]
    | ValidationFailure
):
    """Validate successful responses for DeleteCharactersCharacterIdMailMailId.

    Success response shapes:
    - 204: no body - Mail deleted
    """
    result: (
        ValidatedSuccess[_models_mail.DeleteCharactersCharacterIdMailMailIdResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="DeleteCharactersCharacterIdMailMailId",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_mail_labels(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_mail.GetCharactersCharacterIdMailLabelsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdMailLabels.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_mail.GetCharactersCharacterIdMailLabelsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdMailLabels",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "labels": {
                        "items": {
                            "description": "label object",
                            "properties": {
                                "color": {
                                    "default": "#ffffff",
                                    "enum": [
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
                                    ],
                                    "type": "string",
                                },
                                "label_id": {"format": "int64", "type": "integer"},
                                "name": {"type": "string"},
                                "unread_count": {"format": "int64", "type": "integer"},
                            },
                            "type": "object",
                        },
                        "type": "array",
                    },
                    "total_unread_count": {"format": "int64", "type": "integer"},
                },
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_mail.GetCharactersCharacterIdMailLabelsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_mail_lists(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_mail.GetCharactersCharacterIdMailListsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdMailLists.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_mail.GetCharactersCharacterIdMailListsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdMailLists",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "mailing_list_id": {
                            "description": "Mailing list ID",
                            "format": "int64",
                            "type": "integer",
                        },
                        "name": {"type": "string"},
                    },
                    "required": ["mailing_list_id", "name"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_mail.GetCharactersCharacterIdMailListsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_mail_mail_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_mail.GetCharactersCharacterIdMailMailIdResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdMailMailId.

    Success response shapes:
    - 200: JSON object - OK
    """
    result: (
        ValidatedSuccess[_models_mail.GetCharactersCharacterIdMailMailIdResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdMailMailId",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "properties": {
                    "body": {"description": "Mail's body", "type": "string"},
                    "from": {
                        "description": "From whom the mail was sent",
                        "format": "int64",
                        "type": "integer",
                    },
                    "labels": {
                        "description": "Labels attached to the mail",
                        "items": {
                            "description": "label integer",
                            "format": "int64",
                            "type": "integer",
                        },
                        "type": "array",
                        "uniqueItems": True,
                    },
                    "read": {
                        "description": "Whether the mail is flagged as read",
                        "type": "boolean",
                    },
                    "recipients": {
                        "description": "Recipients of the mail",
                        "items": {
                            "description": "recipient object",
                            "properties": {
                                "recipient_id": {"format": "int64", "type": "integer"},
                                "recipient_type": {
                                    "enum": [
                                        "alliance",
                                        "character",
                                        "corporation",
                                        "mailing_list",
                                    ],
                                    "type": "string",
                                },
                            },
                            "required": ["recipient_type", "recipient_id"],
                            "type": "object",
                        },
                        "type": "array",
                        "uniqueItems": True,
                    },
                    "subject": {"description": "Mail subject", "type": "string"},
                    "timestamp": {
                        "description": "When the mail was sent",
                        "format": "date-time",
                        "type": "string",
                    },
                },
                "type": "object",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_mail.GetCharactersCharacterIdMailMailIdResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_mail(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_mail.GetCharactersCharacterIdMailResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdMail.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_mail.GetCharactersCharacterIdMailResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdMail",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "from": {
                            "description": "From whom the mail was sent",
                            "format": "int64",
                            "type": "integer",
                        },
                        "is_read": {"type": "boolean"},
                        "labels": {
                            "items": {
                                "description": "label integer",
                                "format": "int64",
                                "type": "integer",
                            },
                            "type": "array",
                            "uniqueItems": True,
                        },
                        "mail_id": {"format": "int64", "type": "integer"},
                        "recipients": {
                            "description": "Recipients of the mail",
                            "items": {
                                "description": "recipient object",
                                "properties": {
                                    "recipient_id": {
                                        "format": "int64",
                                        "type": "integer",
                                    },
                                    "recipient_type": {
                                        "enum": [
                                            "alliance",
                                            "character",
                                            "corporation",
                                            "mailing_list",
                                        ],
                                        "type": "string",
                                    },
                                },
                                "required": ["recipient_type", "recipient_id"],
                                "type": "object",
                            },
                            "type": "array",
                            "uniqueItems": True,
                        },
                        "subject": {"description": "Mail subject", "type": "string"},
                        "timestamp": {
                            "description": "When the mail was sent",
                            "format": "date-time",
                            "type": "string",
                        },
                    },
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_mail.GetCharactersCharacterIdMailResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_post_characters_character_id_mail_labels(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_mail.PostCharactersCharacterIdMailLabelsResponse]
    | ValidationFailure
):
    """Validate successful responses for PostCharactersCharacterIdMailLabels.

    Success response shapes:
    - 201: JSON integer - Created
    """
    result: (
        ValidatedSuccess[_models_mail.PostCharactersCharacterIdMailLabelsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PostCharactersCharacterIdMailLabels",
        compatibility_date="2026-11-19",
        response_schemas={
            201: {"description": "Label ID", "format": "int64", "type": "integer"}
        },
        decoders={
            201: lambda value: msgspec.convert(
                value,
                type=_models_mail.PostCharactersCharacterIdMailLabelsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_post_characters_character_id_mail(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_mail.PostCharactersCharacterIdMailResponse]
    | ValidationFailure
):
    """Validate successful responses for PostCharactersCharacterIdMail.

    Success response shapes:
    - 201: JSON integer - Created
    """
    result: (
        ValidatedSuccess[_models_mail.PostCharactersCharacterIdMailResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PostCharactersCharacterIdMail",
        compatibility_date="2026-11-19",
        response_schemas={
            201: {"description": "Mail ID", "format": "int64", "type": "integer"}
        },
        decoders={
            201: lambda value: msgspec.convert(
                value,
                type=_models_mail.PostCharactersCharacterIdMailResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_put_characters_character_id_mail_mail_id(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_mail.PutCharactersCharacterIdMailMailIdResponse]
    | ValidationFailure
):
    """Validate successful responses for PutCharactersCharacterIdMailMailId.

    Success response shapes:
    - 204: no body - Mail updated
    """
    result: (
        ValidatedSuccess[_models_mail.PutCharactersCharacterIdMailMailIdResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PutCharactersCharacterIdMailMailId",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_delete_characters_character_id_mail_labels_label_id",
    "validate_delete_characters_character_id_mail_mail_id",
    "validate_get_characters_character_id_mail",
    "validate_get_characters_character_id_mail_labels",
    "validate_get_characters_character_id_mail_lists",
    "validate_get_characters_character_id_mail_mail_id",
    "validate_post_characters_character_id_mail",
    "validate_post_characters_character_id_mail_labels",
    "validate_put_characters_character_id_mail_mail_id",
]
