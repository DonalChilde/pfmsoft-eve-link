"""Generated response validators for the Contacts tag."""

import msgspec

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import contacts as _models_contacts


def validate_delete_characters_character_id_contacts(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_contacts.DeleteCharactersCharacterIdContactsResponse]
    | ValidationFailure
):
    """Validate successful responses for DeleteCharactersCharacterIdContacts.

    Success response shapes:
    - 204: no body - Contacts deleted
    """
    result: (
        ValidatedSuccess[_models_contacts.DeleteCharactersCharacterIdContactsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="DeleteCharactersCharacterIdContacts",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_alliances_alliance_id_contacts_labels(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_contacts.GetAlliancesAllianceIdContactsLabelsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetAlliancesAllianceIdContactsLabels.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_contacts.GetAlliancesAllianceIdContactsLabelsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetAlliancesAllianceIdContactsLabels",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "label_id": {"format": "int64", "type": "integer"},
                        "label_name": {"type": "string"},
                    },
                    "required": ["label_id", "label_name"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_contacts.GetAlliancesAllianceIdContactsLabelsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_alliances_alliance_id_contacts(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_contacts.GetAlliancesAllianceIdContactsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetAlliancesAllianceIdContacts.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_contacts.GetAlliancesAllianceIdContactsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetAlliancesAllianceIdContacts",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "contact_id": {"format": "int64", "type": "integer"},
                        "contact_type": {
                            "enum": ["character", "corporation", "alliance", "faction"],
                            "type": "string",
                        },
                        "label_ids": {
                            "items": {
                                "description": "Label IDs applied to the contact",
                                "format": "int64",
                                "type": "integer",
                            },
                            "type": "array",
                        },
                        "standing": {
                            "description": "Standing of the contact",
                            "format": "double",
                            "type": "number",
                        },
                    },
                    "required": ["standing", "contact_type", "contact_id"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_contacts.GetAlliancesAllianceIdContactsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_contacts_labels(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_contacts.GetCharactersCharacterIdContactsLabelsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdContactsLabels.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_contacts.GetCharactersCharacterIdContactsLabelsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdContactsLabels",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "label_id": {"format": "int64", "type": "integer"},
                        "label_name": {"type": "string"},
                    },
                    "required": ["label_id", "label_name"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_contacts.GetCharactersCharacterIdContactsLabelsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_characters_character_id_contacts(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_contacts.GetCharactersCharacterIdContactsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCharactersCharacterIdContacts.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_contacts.GetCharactersCharacterIdContactsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCharactersCharacterIdContacts",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "contact_id": {"format": "int64", "type": "integer"},
                        "contact_type": {
                            "enum": ["character", "corporation", "alliance", "faction"],
                            "type": "string",
                        },
                        "is_blocked": {
                            "description": "Whether this contact is in the blocked list. Note a missing value denotes unknown, not true or false",
                            "type": "boolean",
                        },
                        "is_watched": {
                            "description": "Whether this contact is being watched",
                            "type": "boolean",
                        },
                        "label_ids": {
                            "items": {
                                "description": "Label IDs applied to the contact",
                                "format": "int64",
                                "type": "integer",
                            },
                            "type": "array",
                        },
                        "standing": {
                            "description": "Standing of the contact",
                            "format": "double",
                            "type": "number",
                        },
                    },
                    "required": ["standing", "contact_type", "contact_id"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_contacts.GetCharactersCharacterIdContactsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_contacts_labels(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[
        _models_contacts.GetCorporationsCorporationIdContactsLabelsResponse
    ]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdContactsLabels.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[
            _models_contacts.GetCorporationsCorporationIdContactsLabelsResponse
        ]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdContactsLabels",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "label_id": {"format": "int64", "type": "integer"},
                        "label_name": {"type": "string"},
                    },
                    "required": ["label_id", "label_name"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_contacts.GetCorporationsCorporationIdContactsLabelsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_get_corporations_corporation_id_contacts(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_contacts.GetCorporationsCorporationIdContactsResponse]
    | ValidationFailure
):
    """Validate successful responses for GetCorporationsCorporationIdContacts.

    Success response shapes:
    - 200: JSON array - OK
    """
    result: (
        ValidatedSuccess[_models_contacts.GetCorporationsCorporationIdContactsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="GetCorporationsCorporationIdContacts",
        compatibility_date="2026-11-19",
        response_schemas={
            200: {
                "items": {
                    "properties": {
                        "contact_id": {"format": "int64", "type": "integer"},
                        "contact_type": {
                            "enum": ["character", "corporation", "alliance", "faction"],
                            "type": "string",
                        },
                        "is_watched": {
                            "description": "Whether this contact is being watched",
                            "type": "boolean",
                        },
                        "label_ids": {
                            "items": {
                                "description": "Label IDs applied to the contact",
                                "format": "int64",
                                "type": "integer",
                            },
                            "type": "array",
                        },
                        "standing": {
                            "description": "Standing of the contact",
                            "format": "double",
                            "type": "number",
                        },
                    },
                    "required": ["standing", "contact_type", "contact_id"],
                    "type": "object",
                },
                "type": "array",
            }
        },
        decoders={
            200: lambda value: msgspec.convert(
                value,
                type=_models_contacts.GetCorporationsCorporationIdContactsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_post_characters_character_id_contacts(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_contacts.PostCharactersCharacterIdContactsResponse]
    | ValidationFailure
):
    """Validate successful responses for PostCharactersCharacterIdContacts.

    Success response shapes:
    - 201: JSON array - Created
    """
    result: (
        ValidatedSuccess[_models_contacts.PostCharactersCharacterIdContactsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PostCharactersCharacterIdContacts",
        compatibility_date="2026-11-19",
        response_schemas={
            201: {
                "description": "201 created array",
                "items": {
                    "description": "201 created integer",
                    "format": "int64",
                    "type": "integer",
                },
                "type": "array",
            }
        },
        decoders={
            201: lambda value: msgspec.convert(
                value,
                type=_models_contacts.PostCharactersCharacterIdContactsResponse,
                strict=True,
            )
        },
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_put_characters_character_id_contacts(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_contacts.PutCharactersCharacterIdContactsResponse]
    | ValidationFailure
):
    """Validate successful responses for PutCharactersCharacterIdContacts.

    Success response shapes:
    - 204: no body - Contacts updated
    """
    result: (
        ValidatedSuccess[_models_contacts.PutCharactersCharacterIdContactsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PutCharactersCharacterIdContacts",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_delete_characters_character_id_contacts",
    "validate_get_alliances_alliance_id_contacts",
    "validate_get_alliances_alliance_id_contacts_labels",
    "validate_get_characters_character_id_contacts",
    "validate_get_characters_character_id_contacts_labels",
    "validate_get_corporations_corporation_id_contacts",
    "validate_get_corporations_corporation_id_contacts_labels",
    "validate_post_characters_character_id_contacts",
    "validate_put_characters_character_id_contacts",
]
