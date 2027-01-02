"""Generated response validators for the User Interface tag."""

from pfmsoft.eve_link.models import EsiSuccess
from pfmsoft.eve_link.validation import (
    ValidatedSuccess,
    ValidationFailure,
    _validate_generated_response,
)

from ..models import user_interface as _models_user_interface


def validate_post_ui_autopilot_waypoint(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_user_interface.PostUiAutopilotWaypointResponse]
    | ValidationFailure
):
    """Validate successful responses for PostUiAutopilotWaypoint.

    Success response shapes:
    - 204: no body - Open window request received
    """
    result: (
        ValidatedSuccess[_models_user_interface.PostUiAutopilotWaypointResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PostUiAutopilotWaypoint",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_post_ui_openwindow_contract(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_user_interface.PostUiOpenwindowContractResponse]
    | ValidationFailure
):
    """Validate successful responses for PostUiOpenwindowContract.

    Success response shapes:
    - 204: no body - Open window request received
    """
    result: (
        ValidatedSuccess[_models_user_interface.PostUiOpenwindowContractResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PostUiOpenwindowContract",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_post_ui_openwindow_information(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_user_interface.PostUiOpenwindowInformationResponse]
    | ValidationFailure
):
    """Validate successful responses for PostUiOpenwindowInformation.

    Success response shapes:
    - 204: no body - Open window request received
    """
    result: (
        ValidatedSuccess[_models_user_interface.PostUiOpenwindowInformationResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PostUiOpenwindowInformation",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_post_ui_openwindow_marketdetails(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_user_interface.PostUiOpenwindowMarketdetailsResponse]
    | ValidationFailure
):
    """Validate successful responses for PostUiOpenwindowMarketdetails.

    Success response shapes:
    - 204: no body - Open window request received
    """
    result: (
        ValidatedSuccess[_models_user_interface.PostUiOpenwindowMarketdetailsResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PostUiOpenwindowMarketdetails",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
        one_of_decoders={},
        one_of_tags={},
    )
    return result


def validate_post_ui_openwindow_newmail(
    success: EsiSuccess,
) -> (
    ValidatedSuccess[_models_user_interface.PostUiOpenwindowNewmailResponse]
    | ValidationFailure
):
    """Validate successful responses for PostUiOpenwindowNewmail.

    Success response shapes:
    - 204: no body - Open window request received
    """
    result: (
        ValidatedSuccess[_models_user_interface.PostUiOpenwindowNewmailResponse]
        | ValidationFailure
    ) = _validate_generated_response(
        success=success,
        operation_id="PostUiOpenwindowNewmail",
        compatibility_date="2026-11-19",
        response_schemas={204: None},
        decoders={204: None},
        one_of_decoders={},
        one_of_tags={},
    )
    return result


__all__ = [
    "validate_post_ui_autopilot_waypoint",
    "validate_post_ui_openwindow_contract",
    "validate_post_ui_openwindow_information",
    "validate_post_ui_openwindow_marketdetails",
    "validate_post_ui_openwindow_newmail",
]
