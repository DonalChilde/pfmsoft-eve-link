"""Generated request factories for Search."""

from typing import Literal

import msgspec

from pfmsoft.eve_link.models import EsiAuthorization, EsiRequest

from .. import AcceptLanguage

type GetCharactersCharacterIdSearchCategoriesItem = Literal[
    "agent",
    "alliance",
    "character",
    "constellation",
    "corporation",
    "faction",
    "inventory_type",
    "region",
    "solar_system",
    "station",
    "structure",
]


def get_characters_character_id_search(
    *,
    categories: list[GetCharactersCharacterIdSearchCategoriesItem],
    character_id: int,
    search: str,
    strict: bool | None = None,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    auth_character_id: int,
    credential_name: str,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetCharactersCharacterIdSearch.

    Search on a string

    Search for entities that match a given sub-string.

    Args:
        categories: Query parameter `categories`.
        character_id: The ID of the character
        search: Query parameter `search`.
        strict: Query parameter `strict`.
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
        operation_id="GetCharactersCharacterIdSearch",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {"character_id": character_id}.items()
            if value is not None
        },
        query_parameters={
            key: value
            for key, value in {
                "categories": categories,
                "search": search,
                "strict": strict,
            }.items()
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
