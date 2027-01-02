"""Generated request factories for Freelance Jobs."""

import msgspec

from pfmsoft.eve_link.models import EsiAuthorization, EsiRequest

from .. import AcceptLanguage


def get_characters_freelance_jobs_listing(
    *,
    character_id: int,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    auth_character_id: int,
    credential_name: str,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetCharactersFreelanceJobsListing.

    List character freelance jobs

    Listing of all freelance jobs you are actively participating in.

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
    - 200: JSON object - OK
    """
    return EsiRequest(
        operation_id="GetCharactersFreelanceJobsListing",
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


def get_characters_freelance_jobs_participation(
    *,
    character_id: int,
    job_id: str,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    auth_character_id: int,
    credential_name: str,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetCharactersFreelanceJobsParticipation.

    Get character freelance job participation

    Show your participation in a freelance job.

    Args:
        character_id: The ID of the character
        job_id: The ID of the freelance job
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
        operation_id="GetCharactersFreelanceJobsParticipation",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {"character_id": character_id, "job_id": job_id}.items()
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


def get_corporations_freelance_jobs_listing(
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
    """Build a request for GetCorporationsFreelanceJobsListing.

    List corporation freelance jobs

    Listing of all freelance jobs for your corporation.

    Args:
        after: Return records from after this cursor (mutual exclusive with 'before'). '0' to start from the beginning.
        before: Return records from before this cursor (mutual exclusive with 'after'). '0' to start from the end.
        limit: The amount of records to retrieve per request.
        corporation_id: The ID of the corporation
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
        operation_id="GetCorporationsFreelanceJobsListing",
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


def get_corporations_freelance_jobs_participants(
    *,
    after: str | None = None,
    before: str | None = None,
    limit: int | None = None,
    corporation_id: int,
    job_id: str,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    auth_character_id: int,
    credential_name: str,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetCorporationsFreelanceJobsParticipants.

    List participants of a freelance job

    Listing of all participants of a freelance job.

    Args:
        after: Return records from after this cursor (mutual exclusive with 'before'). '0' to start from the beginning.
        before: Return records from before this cursor (mutual exclusive with 'after'). '0' to start from the end.
        limit: The amount of records to retrieve per request.
        corporation_id: The ID of the corporation
        job_id: The ID of the job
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
        operation_id="GetCorporationsFreelanceJobsParticipants",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {
                "corporation_id": corporation_id,
                "job_id": job_id,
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


def get_freelance_jobs_detail(
    *,
    job_id: str,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetFreelanceJobsDetail.

    Get freelance job details

    Get the details of a freelance job.

    Jobs without an ACL (public jobs) does not require authentication.

    Jobs with an ACL requires authentication, and requires that the character is:
    - An active participant of the job, or
    - A freelance job manager for the corporation that owns the job.

    Args:
        job_id: The ID of the freelance job
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON object - OK
    """
    return EsiRequest(
        operation_id="GetFreelanceJobsDetail",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value for key, value in {"job_id": job_id}.items() if value is not None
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


def get_freelance_jobs_listing(
    *,
    after: str | None = None,
    before: str | None = None,
    limit: int | None = None,
    corporation_id: int | None = None,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetFreelanceJobsListing.

    List freelance jobs

    Listing of all public freelance jobs.

    Args:
        after: Return records from after this cursor (mutual exclusive with 'before'). '0' to start from the beginning.
        before: Return records from before this cursor (mutual exclusive with 'after'). '0' to start from the end.
        limit: The amount of records to retrieve per request.
        corporation_id: Filter on corporation ID
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON object - OK
    """
    return EsiRequest(
        operation_id="GetFreelanceJobsListing",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={key: value for key, value in {}.items() if value is not None},
        query_parameters={
            key: value
            for key, value in {
                "after": after,
                "before": before,
                "limit": limit,
                "corporation_id": corporation_id,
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
    )
