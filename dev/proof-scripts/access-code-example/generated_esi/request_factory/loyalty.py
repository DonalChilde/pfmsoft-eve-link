"""Generated request factories for Loyalty."""

import msgspec

from pfmsoft.eve_link.models import EsiAuthorization, EsiRequest

from .. import AcceptLanguage


def get_characters_character_id_loyalty_points(
    *,
    character_id: int,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    auth_character_id: int,
    credential_name: str,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetCharactersCharacterIdLoyaltyPoints.

    Get loyalty points

    Return a list of loyalty points for all corporations the character has worked for

    Args:
        character_id: The ID of the character
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        auth_character_id: Character ID used for authorization.
        credential_name: Name of the credential used for authorization.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON array - OK
    """
    return EsiRequest(
        operation_id="GetCharactersCharacterIdLoyaltyPoints",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {"character_id": character_id}.items()
            if value is not None
        },
        query_parameters={key: value for key, value in {}.items() if value is not None},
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


def get_loyalty_stores_corporation_id_offers(
    *,
    corporation_id: int,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetLoyaltyStoresCorporationIdOffers.

    List loyalty store offers

    Return a list of offers from a specific corporation's loyalty store

    This route expires daily at 11:05

    Args:
        corporation_id: The ID of the corporation
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON array - OK
    """
    return EsiRequest(
        operation_id="GetLoyaltyStoresCorporationIdOffers",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {"corporation_id": corporation_id}.items()
            if value is not None
        },
        query_parameters={key: value for key, value in {}.items() if value is not None},
        header_parameters={
            key: value
            for key, value in {
                "Accept-Language": accept_language,
                "X-Tenant": x_tenant,
            }.items()
            if value is not None
        },
    )
