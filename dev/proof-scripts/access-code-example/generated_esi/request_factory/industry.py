"""Generated request factories for Industry."""

import msgspec

from pfmsoft.eve_link.models import EsiAuthorization, EsiRequest

from .. import AcceptLanguage


def get_characters_character_id_industry_jobs(
    *,
    character_id: int,
    include_completed: bool | None = None,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    auth_character_id: int,
    credential_name: str,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetCharactersCharacterIdIndustryJobs.

    List character industry jobs

    List industry jobs placed by a character

    Args:
        character_id: The ID of the character
        include_completed: Query parameter `include_completed`.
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
        operation_id="GetCharactersCharacterIdIndustryJobs",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {"character_id": character_id}.items()
            if value is not None
        },
        query_parameters={
            key: value
            for key, value in {"include_completed": include_completed}.items()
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


def get_characters_character_id_mining(
    *,
    character_id: int,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    auth_character_id: int,
    credential_name: str,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetCharactersCharacterIdMining.

    Character mining ledger

    Paginated record of all mining done by a character for the past 30 days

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
        operation_id="GetCharactersCharacterIdMining",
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


def get_corporation_corporation_id_mining_extractions(
    *,
    corporation_id: int,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    auth_character_id: int,
    credential_name: str,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetCorporationCorporationIdMiningExtractions.

    Moon extraction timers

    Extraction timers for all moon chunks being extracted by refineries belonging to a corporation.

    Args:
        corporation_id: The ID of the corporation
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
        operation_id="GetCorporationCorporationIdMiningExtractions",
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
        authorization=EsiAuthorization(
            character_id=auth_character_id, credential_name=credential_name
        ),
    )


def get_corporation_corporation_id_mining_observers(
    *,
    corporation_id: int,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    auth_character_id: int,
    credential_name: str,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetCorporationCorporationIdMiningObservers.

    Corporation mining observers

    Paginated list of all entities capable of observing and recording mining for a corporation

    Args:
        corporation_id: The ID of the corporation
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
        operation_id="GetCorporationCorporationIdMiningObservers",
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
        authorization=EsiAuthorization(
            character_id=auth_character_id, credential_name=credential_name
        ),
    )


def get_corporation_corporation_id_mining_observers_observer_id(
    *,
    corporation_id: int,
    observer_id: int,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    auth_character_id: int,
    credential_name: str,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetCorporationCorporationIdMiningObserversObserverId.

    Observed corporation mining

    Paginated record of all mining seen by an observer

    Args:
        corporation_id: The ID of the corporation
        observer_id: Path parameter `observer_id`.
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
        operation_id="GetCorporationCorporationIdMiningObserversObserverId",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {
                "corporation_id": corporation_id,
                "observer_id": observer_id,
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


def get_corporations_corporation_id_industry_jobs(
    *,
    corporation_id: int,
    include_completed: bool | None = None,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    auth_character_id: int,
    credential_name: str,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetCorporationsCorporationIdIndustryJobs.

    List corporation industry jobs

    List industry jobs run by a corporation

    Args:
        corporation_id: The ID of the corporation
        include_completed: Query parameter `include_completed`.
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
        operation_id="GetCorporationsCorporationIdIndustryJobs",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {"corporation_id": corporation_id}.items()
            if value is not None
        },
        query_parameters={
            key: value
            for key, value in {"include_completed": include_completed}.items()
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


def get_industry_facilities(
    *,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetIndustryFacilities.

    List industry facilities

    Return a list of industry facilities

    Args:
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON array - OK
    """
    return EsiRequest(
        operation_id="GetIndustryFacilities",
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


def get_industry_systems(
    *,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetIndustrySystems.

    List solar system cost indices

    Return cost indices for solar systems

    Args:
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON array - OK
    """
    return EsiRequest(
        operation_id="GetIndustrySystems",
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
