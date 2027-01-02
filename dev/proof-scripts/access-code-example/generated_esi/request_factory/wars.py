"""Generated request factories for Wars."""

import msgspec

from pfmsoft.eve_link.models import EsiRequest

from .. import AcceptLanguage


def get_wars(
    *,
    max_war_id: int | None = None,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetWars.

    List wars

    Return a list of wars

    Args:
        max_war_id: Query parameter `max_war_id`.
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON array - OK
    """
    return EsiRequest(
        operation_id="GetWars",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={key: value for key, value in {}.items() if value is not None},
        query_parameters={
            key: value
            for key, value in {"max_war_id": max_war_id}.items()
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


def get_wars_war_id(
    *,
    war_id: int,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetWarsWarId.

    Get war information

    Return details about a war

    Args:
        war_id: Path parameter `war_id`.
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON object - OK
    """
    return EsiRequest(
        operation_id="GetWarsWarId",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value for key, value in {"war_id": war_id}.items() if value is not None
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


def get_wars_war_id_killmails(
    *,
    war_id: int,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetWarsWarIdKillmails.

    List kills for a war

    Return a list of kills related to a war

    Args:
        war_id: Path parameter `war_id`.
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON array - OK
    """
    return EsiRequest(
        operation_id="GetWarsWarIdKillmails",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value for key, value in {"war_id": war_id}.items() if value is not None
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
