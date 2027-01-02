"""Generated request factories for Dogma."""

import msgspec

from pfmsoft.eve_link.models import EsiRequest

from .. import AcceptLanguage


def get_dogma_attributes(
    *,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetDogmaAttributes.

    Get attributes

    Get a list of dogma attribute ids

    This route expires daily at 11:05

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
        operation_id="GetDogmaAttributes",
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


def get_dogma_attributes_attribute_id(
    *,
    attribute_id: int,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetDogmaAttributesAttributeId.

    Get attribute information

    Get information on a dogma attribute

    This route expires daily at 11:05

    Args:
        attribute_id: Path parameter `attribute_id`.
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON object - OK
    """
    return EsiRequest(
        operation_id="GetDogmaAttributesAttributeId",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {"attribute_id": attribute_id}.items()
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


def get_dogma_dynamic_items_type_id_item_id(
    *,
    item_id: int,
    type_id: int,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetDogmaDynamicItemsTypeIdItemId.

    Get dynamic item information

    Returns info about a dynamic item resulting from mutation with a mutaplasmid.

    This route expires daily at 11:05

    Args:
        item_id: Path parameter `item_id`.
        type_id: Path parameter `type_id`.
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON object - OK
    """
    return EsiRequest(
        operation_id="GetDogmaDynamicItemsTypeIdItemId",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {"item_id": item_id, "type_id": type_id}.items()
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


def get_dogma_effects(
    *,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetDogmaEffects.

    Get effects

    Get a list of dogma effect ids

    This route expires daily at 11:05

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
        operation_id="GetDogmaEffects",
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


def get_dogma_effects_effect_id(
    *,
    effect_id: int,
    accept_language: AcceptLanguage | None = None,
    x_tenant: str | None = None,
    user_data: str | msgspec.UnsetType = msgspec.UNSET,
) -> EsiRequest:
    """Build a request for GetDogmaEffectsEffectId.

    Get effect information

    Get information on a dogma effect

    This route expires daily at 11:05

    Args:
        effect_id: Path parameter `effect_id`.
        accept_language: The language to use for the response.
        x_tenant: The tenant ID for the request.
        user_data: Optional caller-provided correlation value.

    Returns:
        A request pinned to compatibility date `2026-11-19`.

    Success response shapes:
    - 200: JSON object - OK
    """
    return EsiRequest(
        operation_id="GetDogmaEffectsEffectId",
        compatibility_date="2026-11-19",
        user_data=user_data,
        path_parameters={
            key: value
            for key, value in {"effect_id": effect_id}.items()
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
