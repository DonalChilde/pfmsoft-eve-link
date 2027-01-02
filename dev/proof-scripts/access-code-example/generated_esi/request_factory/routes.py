"""Generated request factories for Routes."""

import msgspec

from pfmsoft.eve_link.models import EsiRequest

from .. import AcceptLanguage


def post_route(
    *,
    origin_system_id: int,
    destination_system_id: int,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    request_body: object,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for PostRoute.

    Get route between two systems

    Calculate the systems between the given origin and destination.

    Args:
        origin_system_id: Origin system
        destination_system_id: Destination system
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        request_body: JSON request body.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON object - OK
    """
    return EsiRequest(
        operation_id="PostRoute",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {
                "origin_system_id": origin_system_id,
                "destination_system_id": destination_system_id,
            }.items()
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
        request_body=request_body,
    )
