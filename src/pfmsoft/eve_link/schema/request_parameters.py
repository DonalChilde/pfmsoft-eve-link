"""Validate submitted parameter maps against a selected schema snapshot."""

from typing import cast

import msgspec

from pfmsoft.eve_link.models import EsiError, EsiRequest
from pfmsoft.eve_link.request_decoding import (
    has_invalid_request_headers,
    is_runtime_managed_header,
)
from pfmsoft.eve_link.schema.operation_index import (
    OperationIdentity,
    OperationIndex,
    ParameterLocation,
    ParameterMetadata,
)
from pfmsoft.eve_link.schema.parameter_validation import (
    ParameterSchemaError,
    _parameter_default,
    _parameter_serialization_error,
    validate_parameter_value,
    validate_schema_value,
)
from pfmsoft.eve_link.schema.references import SchemaReferenceError

_DEFAULTED_HEADERS = frozenset({"accept-language", "x-tenant"})


def _error(message: str) -> EsiError:
    return EsiError(code="validation_error", message=message)


def _parameter_map(value: object) -> dict[str, object] | None:
    if isinstance(value, msgspec.UnsetType):
        return {}
    if not isinstance(value, dict):
        return None
    result = cast(dict[object, object], value)
    if not all(isinstance(key, str) for key in result):
        return None
    return cast(dict[str, object], result)


def _has_header_default(parameter: ParameterMetadata, *, index: OperationIndex) -> bool:
    schema = parameter.schema
    if "$ref" in schema:
        reference = schema["$ref"]
        if len(schema) != 1 or not isinstance(reference, str):
            raise ParameterSchemaError("Invalid or ambiguous schema reference")
        try:
            schema = index.resolve_schema_reference(reference=reference)
        except SchemaReferenceError as exc:
            raise ParameterSchemaError("Invalid parameter schema reference") from exc
    if "default" not in schema:
        return False
    default = schema["default"]
    if not isinstance(default, str) or validate_parameter_value(
        default, parameter=parameter, index=index
    ):
        raise ParameterSchemaError("Invalid runtime header default")
    return True


def _validate_location(
    values: dict[str, object],
    *,
    location: ParameterLocation,
    parameters: tuple[ParameterMetadata, ...],
    index: OperationIndex,
    managed_page: bool,
) -> list[EsiError]:
    if location == "header" and has_invalid_request_headers(values):
        return [_error("Request contains invalid headers")]

    normalize = str.casefold if location == "header" else str
    declared = {
        normalize(parameter.name): parameter
        for parameter in parameters
        if parameter.location == location
    }
    supplied = {normalize(name): value for name, value in values.items()}
    errors: list[EsiError] = []
    for name, value in supplied.items():
        if location == "query" and name == "page" and managed_page:
            errors.append(_error("Page parameter is managed by the runtime"))
            continue
        parameter = declared.get(name)
        if parameter is None:
            errors.append(_error(f"Unknown {location} parameter"))
            continue
        error = validate_parameter_value(value, parameter=parameter, index=index)
        if error is not None:
            errors.append(_error(f"Invalid {location} parameter: {error.message}"))
        else:
            serialization_error = _parameter_serialization_error(
                value, parameter=parameter
            )
            if serialization_error is not None:
                errors.append(
                    _error(f"Invalid {location} parameter: {serialization_error}")
                )

    for name, parameter in declared.items():
        if name in supplied:
            continue
        if location == "query" and name == "page" and managed_page:
            continue
        if location == "header":
            if is_runtime_managed_header(name):
                continue
            if name in _DEFAULTED_HEADERS and _has_header_default(
                parameter, index=index
            ):
                continue
        if parameter.required:
            errors.append(_error(f"Missing required {location} parameter"))
    for name, parameter in declared.items():
        if name in supplied or (
            location == "query" and name == "page" and managed_page
        ):
            continue
        if location == "header" and is_runtime_managed_header(name):
            continue
        default = _parameter_default(parameter, index=index)
        if isinstance(default, msgspec.UnsetType):
            continue
        serialization_error = _parameter_serialization_error(
            default, parameter=parameter
        )
        if serialization_error is not None:
            errors.append(
                _error(f"Invalid {location} parameter default: {serialization_error}")
            )
    return errors


def _validate_x_pages_contract(
    operation: OperationIdentity, *, index: OperationIndex
) -> bool:
    if operation.pagination != "x-pages":
        return False
    parameter = next(
        (
            parameter
            for parameter in operation.parameters
            if parameter.location == "query" and parameter.name == "page"
        ),
        None,
    )
    if parameter is None or parameter.style != "form":
        raise ParameterSchemaError("Invalid X-Pages page parameter")
    if validate_parameter_value(1, parameter=parameter, index=index) is not None:
        raise ParameterSchemaError("X-Pages page parameter does not allow page 1")
    return True


def _validate_cursor_contract(
    request: EsiRequest, *, operation: OperationIdentity
) -> list[EsiError]:
    values = _parameter_map(request.query_parameters)
    if values is None:
        return []
    declared = {
        parameter.name
        for parameter in operation.parameters
        if parameter.location == "query"
    }
    if not {"after", "before"} <= declared:
        raise ParameterSchemaError(
            "Cursor operation requires after and before parameters"
        )
    if "after" in values and "before" in values:
        return [_error("Cursor parameters after and before are mutually exclusive")]
    return []


def validate_request_parameters(
    request: EsiRequest, *, index: OperationIndex
) -> list[EsiError]:
    """Validate parameter maps and JSON request bodies from the pinned snapshot.

    Unsupported parameter wire encodings return validation errors. Authorization
    and runtime pagination require separate validation. Unsupported or malformed
    request schemas raise ParameterSchemaError.
    """
    operation_id = request.operation_id
    if type(operation_id) is not str:
        return [_error("Invalid operation identifier")]
    operation = index.operations.get(operation_id)
    if operation is None:
        return [_error("Unknown operation identifier")]

    managed_page = _validate_x_pages_contract(operation, index=index)
    errors: list[EsiError] = []
    if operation.pagination == "cursor":
        errors.extend(_validate_cursor_contract(request, operation=operation))
    maps: tuple[tuple[ParameterLocation, object], ...] = (
        ("path", request.path_parameters),
        ("query", request.query_parameters),
        ("header", request.header_parameters),
    )
    for location, value in maps:
        values = _parameter_map(value)
        if values is None:
            errors.append(_error(f"Invalid {location} parameter map"))
            continue
        errors.extend(
            _validate_location(
                values,
                location=location,
                parameters=operation.parameters,
                index=index,
                managed_page=managed_page,
            )
        )
    if operation.request_body_required and (
        isinstance(request.request_body, msgspec.UnsetType)
        or request.request_body is None
    ):
        errors.append(_error("Missing required request body"))
    if (
        not isinstance(request.request_body, msgspec.UnsetType)
        and operation.request_body_schema is None
    ):
        errors.append(_error("Operation does not define a request body"))
    if (
        not isinstance(request.request_body, msgspec.UnsetType)
        and request.request_body is not None
        and operation.request_body_schema is not None
    ) and (
        validate_schema_value(
            request.request_body,
            schema=operation.request_body_schema,
            index=index,
        )
        is not None
    ):
        errors.append(_error("Invalid request body"))
    return errors
