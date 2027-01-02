"""Generated request factories for Paragon Hub."""

import msgspec

from pfmsoft.eve_link.models import EsiAuthorization, EsiRequest

from .. import AcceptLanguage


def get_characters_paragon_hub_skinr(
    *,
    after: str | None = None,
    before: str | None = None,
    limit: int | None = None,
    character_id: int,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    auth_character_id: int,
    credential_name: str,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetCharactersParagonHubSkinr.

    List a character's Paragon Hub SKINR listings

    List the SKINR listings a character has posted on the Paragon Hub.

    Args:
        after: Return records from after this cursor (mutual exclusive with 'before'). '0' to start from the beginning.
        before: Return records from before this cursor (mutual exclusive with 'after'). '0' to start from the end.
        limit: The amount of records to retrieve per request.
        character_id: The ID of the character whose listings to return
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        auth_character_id: Character ID used for authorization.
        credential_name: Name of the credential used for authorization.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON object - OK
    """
    return EsiRequest(
        operation_id="GetCharactersParagonHubSkinr",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {"character_id": character_id}.items()
            if value is not None
        },
        query_parameters={
            key: value
            for key, value in {"after": after, "before": before, "limit": limit}.items()
            if value is not None
        },
        header_parameters={
            key: value
            for key, value in {
                "Accept-Language": accept_language,
                "X-Tenant": x_tenant,
            }.items()
            if value is not None
        },
        authorization=EsiAuthorization(
            character_id=auth_character_id, credential_name=credential_name
        ),
    )


def get_paragon_hub_skinr(
    *,
    after: str | None = None,
    before: str | None = None,
    limit: int | None = None,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetParagonHubSkinr.

    List public Paragon Hub SKINR listings

    Browse the SKINR listings publicly available on the Paragon Hub.

    Args:
        after: Return records from after this cursor (mutual exclusive with 'before'). '0' to start from the beginning.
        before: Return records from before this cursor (mutual exclusive with 'after'). '0' to start from the end.
        limit: The amount of records to retrieve per request.
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON object - OK
    """
    return EsiRequest(
        operation_id="GetParagonHubSkinr",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={key: value for key, value in {}.items() if value is not None},
        query_parameters={
            key: value
            for key, value in {"after": after, "before": before, "limit": limit}.items()
            if value is not None
        },
        header_parameters={
            key: value
            for key, value in {
                "Accept-Language": accept_language,
                "X-Tenant": x_tenant,
            }.items()
            if value is not None
        },
    )


def get_paragon_hub_skinr_alliances(
    *,
    after: str | None = None,
    before: str | None = None,
    limit: int | None = None,
    alliance_id: int,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    auth_character_id: int,
    credential_name: str,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetParagonHubSkinrAlliances.

    List Paragon Hub SKINR listings targeted at an alliance

    Browse the SKINR listings on the Paragon Hub that are visible to the given alliance.

    Args:
        after: Return records from after this cursor (mutual exclusive with 'before'). '0' to start from the beginning.
        before: Return records from before this cursor (mutual exclusive with 'after'). '0' to start from the end.
        limit: The amount of records to retrieve per request.
        alliance_id: The ID of the alliance the listings are targeted at
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        auth_character_id: Character ID used for authorization.
        credential_name: Name of the credential used for authorization.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON object - OK
    """
    return EsiRequest(
        operation_id="GetParagonHubSkinrAlliances",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {"alliance_id": alliance_id}.items()
            if value is not None
        },
        query_parameters={
            key: value
            for key, value in {"after": after, "before": before, "limit": limit}.items()
            if value is not None
        },
        header_parameters={
            key: value
            for key, value in {
                "Accept-Language": accept_language,
                "X-Tenant": x_tenant,
            }.items()
            if value is not None
        },
        authorization=EsiAuthorization(
            character_id=auth_character_id, credential_name=credential_name
        ),
    )


def get_paragon_hub_skinr_characters(
    *,
    after: str | None = None,
    before: str | None = None,
    limit: int | None = None,
    character_id: int,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    auth_character_id: int,
    credential_name: str,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetParagonHubSkinrCharacters.

    List Paragon Hub SKINR listings targeted at a character

    Browse the SKINR listings on the Paragon Hub that are visible to the given character.

    Args:
        after: Return records from after this cursor (mutual exclusive with 'before'). '0' to start from the beginning.
        before: Return records from before this cursor (mutual exclusive with 'after'). '0' to start from the end.
        limit: The amount of records to retrieve per request.
        character_id: The ID of the character the listings are targeted at
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        auth_character_id: Character ID used for authorization.
        credential_name: Name of the credential used for authorization.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON object - OK
    """
    return EsiRequest(
        operation_id="GetParagonHubSkinrCharacters",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {"character_id": character_id}.items()
            if value is not None
        },
        query_parameters={
            key: value
            for key, value in {"after": after, "before": before, "limit": limit}.items()
            if value is not None
        },
        header_parameters={
            key: value
            for key, value in {
                "Accept-Language": accept_language,
                "X-Tenant": x_tenant,
            }.items()
            if value is not None
        },
        authorization=EsiAuthorization(
            character_id=auth_character_id, credential_name=credential_name
        ),
    )


def get_paragon_hub_skinr_corporations(
    *,
    after: str | None = None,
    before: str | None = None,
    limit: int | None = None,
    corporation_id: int,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    auth_character_id: int,
    credential_name: str,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetParagonHubSkinrCorporations.

    List Paragon Hub SKINR listings targeted at a corporation

    Browse the SKINR listings on the Paragon Hub that are visible to the given corporation.

    Args:
        after: Return records from after this cursor (mutual exclusive with 'before'). '0' to start from the beginning.
        before: Return records from before this cursor (mutual exclusive with 'after'). '0' to start from the end.
        limit: The amount of records to retrieve per request.
        corporation_id: The ID of the corporation the listings are targeted at
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        auth_character_id: Character ID used for authorization.
        credential_name: Name of the credential used for authorization.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON object - OK
    """
    return EsiRequest(
        operation_id="GetParagonHubSkinrCorporations",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {"corporation_id": corporation_id}.items()
            if value is not None
        },
        query_parameters={
            key: value
            for key, value in {"after": after, "before": before, "limit": limit}.items()
            if value is not None
        },
        header_parameters={
            key: value
            for key, value in {
                "Accept-Language": accept_language,
                "X-Tenant": x_tenant,
            }.items()
            if value is not None
        },
        authorization=EsiAuthorization(
            character_id=auth_character_id, credential_name=credential_name
        ),
    )
