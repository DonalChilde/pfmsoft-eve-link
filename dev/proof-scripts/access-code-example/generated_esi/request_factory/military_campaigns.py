"""Generated request factories for Military Campaigns."""

import msgspec

from pfmsoft.eve_link.models import EsiAuthorization, EsiRequest

from .. import AcceptLanguage


def get_characters_military_campaigns_objectives_listing(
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
    """Build a request for GetCharactersMilitaryCampaignsObjectivesListing.

    List character participation in military campaigns

    Listing of the military campaign objectives the character has participated in.

    Args:
        after: Return records from after this cursor (mutual exclusive with 'before'). '0' to start from the beginning.
        before: Return records from before this cursor (mutual exclusive with 'after'). '0' to start from the end.
        limit: The amount of records to retrieve per request.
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
        operation_id="GetCharactersMilitaryCampaignsObjectivesListing",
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


def get_characters_military_campaigns_objectives_participation(
    *,
    character_id: int,
    objective_id: str,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    auth_character_id: int,
    credential_name: str,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetCharactersMilitaryCampaignsObjectivesParticipation.

    Get character military campaign objective participation

    Show your participation in a military campaign objective.

    Args:
        character_id: The ID of the character
        objective_id: The ID of the objective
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
        operation_id="GetCharactersMilitaryCampaignsObjectivesParticipation",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {
                "character_id": character_id,
                "objective_id": objective_id,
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


def get_military_campaigns_detail(
    *,
    campaign_id: str,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetMilitaryCampaignsDetail.

    Get military campaign details

    Get the details of a military campaign.

    Args:
        campaign_id: The ID of the military campaign
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON object - OK
    """
    return EsiRequest(
        operation_id="GetMilitaryCampaignsDetail",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {"campaign_id": campaign_id}.items()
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


def get_military_campaigns_listing(
    *,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetMilitaryCampaignsListing.

    List military campaigns

    Listing of all active military campaigns.

    Args:
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON object - OK
    """
    return EsiRequest(
        operation_id="GetMilitaryCampaignsListing",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={key: value for key, value in {}.items() if value is not None},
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


def get_military_campaigns_objectives_detail(
    *,
    campaign_id: str,
    objective_id: str,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetMilitaryCampaignsObjectivesDetail.

    Get military campaign objective details

    Get the details of an objective of a military campaign.

    Args:
        campaign_id: The ID of the military campaign
        objective_id: The ID of the objective
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON object - OK
    """
    return EsiRequest(
        operation_id="GetMilitaryCampaignsObjectivesDetail",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {
                "campaign_id": campaign_id,
                "objective_id": objective_id,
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
    )


def get_military_campaigns_objectives_listing(
    *,
    after: str | None = None,
    before: str | None = None,
    limit: int | None = None,
    campaign_id: str,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetMilitaryCampaignsObjectivesListing.

    List military campaign objectives

    Listing of all active, completed or expired objectives of a military campaign.

    Args:
        after: Return records from after this cursor (mutual exclusive with 'before'). '0' to start from the beginning.
        before: Return records from before this cursor (mutual exclusive with 'after'). '0' to start from the end.
        limit: The amount of records to retrieve per request.
        campaign_id: The ID of the military campaign
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON object - OK
    """
    return EsiRequest(
        operation_id="GetMilitaryCampaignsObjectivesListing",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {"campaign_id": campaign_id}.items()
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
    )
