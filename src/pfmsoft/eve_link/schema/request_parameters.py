"""Validate submitted parameter maps against a selected schema snapshot."""

from typing import cast

import msgspec

from pfmsoft.eve_link.models import EsiError, EsiRequest
from pfmsoft.eve_link.request_decoding import (
    has_invalid_request_headers,
    is_runtime_managed_header,
)
from pfmsoft.eve_link.schema.operation_index import (
    OperationIndex,
    ParameterLocation,
    ParameterMetadata,
)
from pfmsoft.eve_link.schema.parameter_validation import (
    ParameterSchemaError,
    validate_parameter_value,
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
        parameter = declared.get(name)
        if parameter is None:
            errors.append(_error(f"Unknown {location} parameter"))
            continue
        error = validate_parameter_value(value, parameter=parameter, index=index)
        if error is not None:
            errors.append(_error(f"Invalid {location} parameter: {error.message}"))

    for name, parameter in declared.items():
        if name in supplied:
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
    return errors


def validate_request_parameters(
    request: EsiRequest, *, index: OperationIndex
) -> list[EsiError]:
    """Validate parameter maps only, using the caller-selected schema snapshot.

    An empty list does not certify the complete request: authorization, request
    bodies, schema selection, and runtime pagination require separate validation.
    Unsupported or malformed parameter schemas raise ParameterSchemaError.
    """
    operation_id = request.operation_id
    if type(operation_id) is not str:
        return [_error("Invalid operation identifier")]
    operation = index.operations.get(operation_id)
    if operation is None:
        return [_error("Unknown operation identifier")]

    errors: list[EsiError] = []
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
                values, location=location, parameters=operation.parameters, index=index
            )
        )
    return errors
