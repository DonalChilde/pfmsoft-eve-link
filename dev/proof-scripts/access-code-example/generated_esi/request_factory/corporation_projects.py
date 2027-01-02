"""Generated request factories for Corporation Projects."""

from typing import Literal

import msgspec

from pfmsoft.eve_link.models import EsiAuthorization, EsiRequest

from .. import AcceptLanguage

type GetCorporationsProjectsListingState = Literal["All", "Active"]


def get_corporations_projects_contribution(
    *,
    corporation_id: int,
    project_id: str,
    character_id: int,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    auth_character_id: int,
    credential_name: str,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetCorporationsProjectsContribution.

    Get your project contribution

    Show your contribution to a corporation project.

    Args:
        corporation_id: The ID of the corporation
        project_id: The ID of the project
        character_id: The ID of the character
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
        operation_id="GetCorporationsProjectsContribution",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {
                "corporation_id": corporation_id,
                "project_id": project_id,
                "character_id": character_id,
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
        authorization=EsiAuthorization(
            character_id=auth_character_id, credential_name=credential_name
        ),
    )


def get_corporations_projects_contributors(
    *,
    after: str | None = None,
    before: str | None = None,
    limit: int | None = None,
    corporation_id: int,
    project_id: str,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    auth_character_id: int,
    credential_name: str,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetCorporationsProjectsContributors.

    List project contributors

    Listing of all contributors to a corporation project.

    Args:
        after: Return records from after this cursor (mutual exclusive with 'before'). '0' to start from the beginning.
        before: Return records from before this cursor (mutual exclusive with 'after'). '0' to start from the end.
        limit: The amount of records to retrieve per request.
        corporation_id: The ID of the corporation
        project_id: The ID of the project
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
        operation_id="GetCorporationsProjectsContributors",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {
                "corporation_id": corporation_id,
                "project_id": project_id,
            }.items()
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


def get_corporations_projects_detail(
    *,
    corporation_id: int,
    project_id: str,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    auth_character_id: int,
    credential_name: str,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetCorporationsProjectsDetail.

    Get project details

    Get the details of a corporation project.

    Args:
        corporation_id: The ID of the corporation
        project_id: The ID of the project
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
        operation_id="GetCorporationsProjectsDetail",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {
                "corporation_id": corporation_id,
                "project_id": project_id,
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
        authorization=EsiAuthorization(
            character_id=auth_character_id, credential_name=credential_name
        ),
    )


def get_corporations_projects_listing(
    *,
    after: str | None = None,
    before: str | None = None,
    limit: int | None = None,
    corporation_id: int,
    state: GetCorporationsProjectsListingState | None = None,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    auth_character_id: int,
    credential_name: str,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetCorporationsProjectsListing.

    List corporation projects

    Listing of all (active) corporation projects.

    Args:
        after: Return records from after this cursor (mutual exclusive with 'before'). '0' to start from the beginning.
        before: Return records from before this cursor (mutual exclusive with 'after'). '0' to start from the end.
        limit: The amount of records to retrieve per request.
        corporation_id: The ID of the corporation
        state: Filter by state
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
        operation_id="GetCorporationsProjectsListing",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {"corporation_id": corporation_id}.items()
            if value is not None
        },
        query_parameters={
            key: value
            for key, value in {
                "after": after,
                "before": before,
                "limit": limit,
                "state": state,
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
