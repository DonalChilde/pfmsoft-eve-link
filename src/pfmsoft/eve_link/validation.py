"""Shared result types and runtime support for generated response validators."""

import keyword
import math
import re
from collections.abc import Callable, Mapping
from typing import Literal, Protocol, cast

import msgspec

from pfmsoft.eve_link.models import EsiSuccess

_FailureCode = Literal["invalid_status", "unsupported_status", "invalid_response"]
_OPAQUE_JSON_EXCEPTION_DATE = "2026-11-19"
_OPAQUE_JSON_EXCEPTION_OPERATION = "GetCorporationsProjectsDetail"
_OPAQUE_JSON_EXCEPTION_PATH = (
    "properties",
    "configuration",
    "oneOf",
    "16",
    "properties",
    "unknown",
    "properties",
    "data",
)
_FREELANCE_EXCEPTION_DATE = "2026-11-19"
_FREELANCE_EXCEPTION_OPERATION = "GetFreelanceJobsDetail"
_FREELANCE_EXCEPTION_PATH = (
    "properties",
    "configuration",
    "properties",
    "parameters",
)
_FREELANCE_PARAMETER_VARIANTS = (
    "matcher",
    "options",
    "boolean",
    "corporation_item_delivery",
)


class ValidatedSuccess[ModelT](msgspec.Struct, frozen=True, kw_only=True):
    """A typed response model paired with its original ESI success."""

    validated_model: ModelT
    success: EsiSuccess


class ValidationFailure(msgspec.Struct, frozen=True, kw_only=True):
    """A response validation failure that retains the original ESI success."""

    success: EsiSuccess
    operation_id: str
    code: _FailureCode
    message: str


class ValidatedSuccessView(Protocol):
    """Read-only fields shared by typed validation successes."""

    @property
    def validated_model(self) -> object:
        """Return the operation-specific typed response model."""
        ...

    @property
    def success(self) -> EsiSuccess:
        """Return the original successful response."""
        ...


class Validator(Protocol):
    """A callable that validates one operation's successful response."""

    def __call__(self, success: EsiSuccess) -> ValidatedSuccessView | ValidationFailure:
        """Validate a success result and retain it in the returned value."""
        ...


class _InvalidResponse(ValueError):
    """The response data does not match its declared schema."""


def _schema_mapping(value: object) -> Mapping[str, object]:
    if not isinstance(value, Mapping):
        raise TypeError("Generated response schema must be an object")
    mapping = cast(Mapping[object, object], value)
    if not all(isinstance(key, str) for key in mapping):
        raise TypeError("Generated response schema keys must be strings")
    return cast(Mapping[str, object], mapping)


def _json_value(value: object, *, active: frozenset[int] = frozenset()) -> bool:
    if value is None or isinstance(value, (str, bool, int)):
        return True
    if isinstance(value, float):
        return math.isfinite(value)
    if isinstance(value, list):
        identity = id(value)
        if identity in active:
            return False
        nested = active | {identity}
        return all(_json_value(item, active=nested) for item in value)
    if isinstance(value, dict):
        identity = id(value)
        if identity in active or any(not isinstance(key, str) for key in value):
            return False
        nested = active | {identity}
        return all(_json_value(item, active=nested) for item in value.values())
    return False


def _json_equal(value: object, expected: object) -> bool:
    if expected is None or isinstance(expected, (str, bool)):
        return type(value) is type(expected) and value == expected
    if isinstance(expected, (int, float)) and not isinstance(expected, bool):
        return (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and (not isinstance(value, float) or math.isfinite(value))
            and value == expected
        )
    if isinstance(expected, (list, tuple)):
        return (
            isinstance(value, list)
            and len(value) == len(expected)
            and all(
                _json_equal(actual, wanted)
                for actual, wanted in zip(value, expected, strict=True)
            )
        )
    if isinstance(expected, Mapping):
        return (
            isinstance(value, dict)
            and value.keys() == expected.keys()
            and all(_json_equal(value[key], wanted) for key, wanted in expected.items())
        )
    return False


def _type_names(schema: Mapping[str, object]) -> tuple[str, ...]:
    raw_type = schema.get("type")
    if isinstance(raw_type, str):
        return (raw_type,)
    if isinstance(raw_type, (list, tuple)):
        if not all(isinstance(item, str) for item in raw_type):
            raise TypeError("Generated response schema has an invalid type list")
        return tuple(raw_type)
    if raw_type is not None:
        raise TypeError("Generated response schema has an invalid type")
    if "items" in schema:
        return ("array",)
    if "properties" in schema or "additionalProperties" in schema:
        return ("object",)
    return ()


def _exception_schema_matches(
    schema: Mapping[str, object],
    *,
    compatibility_date: str,
    operation_id: str,
    path: tuple[str, ...],
) -> bool:
    if (
        compatibility_date == _OPAQUE_JSON_EXCEPTION_DATE
        and operation_id == _OPAQUE_JSON_EXCEPTION_OPERATION
        and path == _OPAQUE_JSON_EXCEPTION_PATH
    ):
        if (
            set(schema) != {"description", "examples"}
            or not isinstance(schema.get("description"), str)
            or not isinstance(schema.get("examples"), (list, tuple))
        ):
            raise RuntimeError("Generated opaque JSON exception schema changed")
        return True
    if (
        compatibility_date == _FREELANCE_EXCEPTION_DATE
        and operation_id == _FREELANCE_EXCEPTION_OPERATION
        and path == _FREELANCE_EXCEPTION_PATH
    ):
        additional = _schema_mapping(schema.get("additionalProperties"))
        alternatives = additional.get("oneOf")
        if (
            schema.get("type") != "object"
            or additional.get("type") not in (None, "object")
            or not isinstance(alternatives, (list, tuple))
            or len(alternatives) != len(_FREELANCE_PARAMETER_VARIANTS)
        ):
            raise RuntimeError("Generated freelance parameters schema changed")
        for expected_title, alternative_value in zip(
            _FREELANCE_PARAMETER_VARIANTS, alternatives, strict=True
        ):
            alternative = _schema_mapping(alternative_value)
            properties = _schema_mapping(alternative.get("properties"))
            if (
                alternative.get("type") != "object"
                or alternative.get("title") != expected_title
                or tuple(properties) != (expected_title,)
            ):
                raise RuntimeError("Generated freelance parameter variants changed")
        return True
    return False


def _freelance_parameters_valid(value: object) -> bool:
    return isinstance(value, dict) and all(
        isinstance(key, str)
        and isinstance(item, dict)
        and all(isinstance(item_key, str) for item_key in item)
        for key, item in value.items()
    )


def _matches_schema(
    value: object,
    schema_value: object,
    *,
    operation_id: str,
    compatibility_date: str,
    path: tuple[str, ...],
    allow_undefined_extras: bool,
) -> bool:
    if isinstance(schema_value, bool):
        return schema_value
    schema = _schema_mapping(schema_value)
    exception = _exception_schema_matches(
        schema,
        compatibility_date=compatibility_date,
        operation_id=operation_id,
        path=path,
    )
    if exception:
        if path == _OPAQUE_JSON_EXCEPTION_PATH:
            return _json_value(value)
        return _freelance_parameters_valid(value)

    nullable = schema.get("nullable", False)
    if not isinstance(nullable, bool):
        raise TypeError("Generated response schema has invalid nullable metadata")
    type_names = _type_names(schema)
    nullable = nullable or "null" in type_names
    if "enum" in schema:
        enum = schema["enum"]
        if not isinstance(enum, (list, tuple)) or not any(
            _json_equal(value, item) for item in enum
        ):
            return False

    if value is None:
        if not nullable:
            return False
    else:
        non_null_types = tuple(name for name in type_names if name != "null")
        if len(non_null_types) > 1:
            raise TypeError("Generated response schema has an unsupported type union")
        if non_null_types:
            schema_type = non_null_types[0]
            if schema_type == "string":
                if not isinstance(value, str):
                    return False
            elif schema_type == "integer":
                if not isinstance(value, int) or isinstance(value, bool):
                    return False
            elif schema_type == "number":
                if (
                    not isinstance(value, (int, float))
                    or isinstance(value, bool)
                    or (isinstance(value, float) and not math.isfinite(value))
                ):
                    return False
            elif schema_type == "boolean":
                if not isinstance(value, bool):
                    return False
            elif schema_type == "array":
                if not isinstance(value, list):
                    return False
            elif schema_type == "object":
                if not isinstance(value, dict):
                    return False
            elif schema_type != "null":
                raise TypeError(f"Unknown generated response type {schema_type!r}")
        elif not any(
            key in schema
            for key in ("oneOf", "enum", "properties", "additionalProperties")
        ):
            return False

    if "oneOf" in schema:
        alternatives = schema["oneOf"]
        if not isinstance(alternatives, (list, tuple)):
            raise TypeError("Generated response oneOf must be an array")
        matches = sum(
            _matches_schema(
                value,
                alternative,
                operation_id=operation_id,
                compatibility_date=compatibility_date,
                path=(*path, "oneOf", str(index)),
                allow_undefined_extras=True,
            )
            for index, alternative in enumerate(alternatives)
        )
        if matches != 1:
            return False

    if value is None:
        return True
    if "oneOf" in schema and not any(
        key in schema for key in ("properties", "required", "additionalProperties")
    ):
        return True

    schema_types = tuple(name for name in type_names if name != "null")
    if schema_types and schema_types[0] == "array":
        if "items" not in schema:
            raise TypeError("Generated array response has no item schema")
        items = cast(list[object], value)
        unique_items = schema.get("uniqueItems", False)
        if not isinstance(unique_items, bool):
            raise TypeError("Generated response uniqueItems setting is invalid")
        if unique_items and any(
            any(_json_equal(item, previous) for previous in items[:index])
            for index, item in enumerate(items)
        ):
            return False
        return all(
            _matches_schema(
                item,
                schema["items"],
                operation_id=operation_id,
                compatibility_date=compatibility_date,
                path=(*path, "items"),
                allow_undefined_extras=allow_undefined_extras,
            )
            for item in items
        )
    if schema_types and schema_types[0] == "object":
        if not isinstance(value, dict) or any(
            not isinstance(key, str) for key in value
        ):
            return False
        properties_value = schema.get("properties", {})
        properties = _schema_mapping(properties_value)
        required_value = schema.get("required", ())
        if not isinstance(required_value, (list, tuple)) or not all(
            isinstance(name, str) for name in required_value
        ):
            raise TypeError("Generated response required fields are invalid")
        if not set(required_value).issubset(value):
            return False
        for name, property_schema in properties.items():
            if name in value and not _matches_schema(
                value[name],
                property_schema,
                operation_id=operation_id,
                compatibility_date=compatibility_date,
                path=(*path, "properties", name),
                allow_undefined_extras=allow_undefined_extras,
            ):
                return False
        extras = value.keys() - properties.keys()
        additional = schema.get("additionalProperties")
        if isinstance(additional, Mapping):
            return all(
                _matches_schema(
                    value[name],
                    additional,
                    operation_id=operation_id,
                    compatibility_date=compatibility_date,
                    path=(*path, "additionalProperties"),
                    allow_undefined_extras=allow_undefined_extras,
                )
                for name in extras
            )
        if additional is False:
            return not extras
        if additional is True:
            return True
        if additional is not None:
            raise TypeError("Generated additionalProperties schema is invalid")
        return allow_undefined_extras or not extras
    return True


def _field_attribute(name: str, *, used: set[str]) -> str:
    candidate = name if name.isidentifier() and not keyword.iskeyword(name) else ""
    if not candidate:
        candidate = re.sub(r"[^A-Za-z0-9_]+", "_", name).strip("_").lower()
        if not candidate or candidate[0].isdigit():
            candidate = f"field_{candidate}"
    base = candidate
    suffix = 2
    while candidate in used or keyword.iskeyword(candidate):
        candidate = f"{base}_{suffix}"
        suffix += 1
    used.add(candidate)
    return candidate


def _additional_properties_attribute(
    properties: Mapping[str, object],
) -> str:
    used: set[str] = set()
    for name in sorted(properties):
        _field_attribute(name, used=used)
    return _field_attribute("additional_properties", used=used)


def _prepare_value(
    value: object,
    schema_value: object,
    *,
    operation_id: str,
    compatibility_date: str,
    path: tuple[str, ...],
    one_of_decoders: Mapping[tuple[str, ...], Mapping[int, Callable[[object], object]]],
    one_of_tags: Mapping[tuple[str, ...], Mapping[int, tuple[str, str]]],
) -> object:
    if isinstance(schema_value, bool):
        if schema_value:
            return value
        raise _InvalidResponse
    schema = _schema_mapping(schema_value)
    exception = _exception_schema_matches(
        schema,
        compatibility_date=compatibility_date,
        operation_id=operation_id,
        path=path,
    )
    if exception:
        if path == _OPAQUE_JSON_EXCEPTION_PATH:
            if _json_value(value):
                return value
            raise _InvalidResponse
        if not _freelance_parameters_valid(value):
            raise _InvalidResponse
        return {
            key: dict(item)
            for key, item in cast(dict[str, dict[str, object]], value).items()
        }

    if not _matches_schema(
        value,
        schema,
        operation_id=operation_id,
        compatibility_date=compatibility_date,
        path=path,
        allow_undefined_extras=False,
    ):
        raise _InvalidResponse
    if value is None:
        return None
    if "oneOf" in schema:
        alternatives = schema["oneOf"]
        if not isinstance(alternatives, (list, tuple)):
            raise TypeError("Generated response oneOf must be an array")
        matches = [
            (index, alternative)
            for index, alternative in enumerate(alternatives)
            if _matches_schema(
                value,
                alternative,
                operation_id=operation_id,
                compatibility_date=compatibility_date,
                path=(*path, "oneOf", str(index)),
                allow_undefined_extras=True,
            )
        ]
        if len(matches) != 1:
            raise _InvalidResponse
        index, alternative = matches[0]
        prepared = _prepare_value(
            value,
            alternative,
            operation_id=operation_id,
            compatibility_date=compatibility_date,
            path=(*path, "oneOf", str(index)),
            one_of_decoders=one_of_decoders,
            one_of_tags=one_of_tags,
        )
        tag = one_of_tags.get(path, {}).get(index)
        if tag is not None:
            tag_field, tag_value = tag
            if not isinstance(prepared, dict) or tag_field in prepared:
                raise TypeError("Generated oneOf tag cannot be inserted")
            prepared = {**prepared, tag_field: tag_value}
        branch_decoder = one_of_decoders.get(path, {}).get(index)
        if branch_decoder is not None:
            prepared = branch_decoder(prepared)
        return prepared

    type_names = tuple(name for name in _type_names(schema) if name != "null")
    if type_names and type_names[0] == "array":
        if "items" not in schema:
            raise TypeError("Generated array response has no item schema")
        return [
            _prepare_value(
                item,
                schema["items"],
                operation_id=operation_id,
                compatibility_date=compatibility_date,
                path=(*path, "items"),
                one_of_decoders=one_of_decoders,
                one_of_tags=one_of_tags,
            )
            for item in cast(list[object], value)
        ]

    if type_names and type_names[0] == "object":
        actual = cast(dict[str, object], value)
        properties_value = schema.get("properties", {})
        properties = _schema_mapping(properties_value)
        additional = schema.get("additionalProperties")
        if not properties and isinstance(additional, Mapping):
            return {
                name: _prepare_value(
                    item,
                    additional,
                    operation_id=operation_id,
                    compatibility_date=compatibility_date,
                    path=(*path, "additionalProperties"),
                    one_of_decoders=one_of_decoders,
                    one_of_tags=one_of_tags,
                )
                for name, item in actual.items()
            }

        prepared = {
            name: _prepare_value(
                actual[name],
                property_schema,
                operation_id=operation_id,
                compatibility_date=compatibility_date,
                path=(*path, "properties", name),
                one_of_decoders=one_of_decoders,
                one_of_tags=one_of_tags,
            )
            for name, property_schema in properties.items()
            if name in actual
        }
        if isinstance(additional, Mapping):
            extra_values = {
                name: _prepare_value(
                    item,
                    additional,
                    operation_id=operation_id,
                    compatibility_date=compatibility_date,
                    path=(*path, "additionalProperties"),
                    one_of_decoders=one_of_decoders,
                    one_of_tags=one_of_tags,
                )
                for name, item in actual.items()
                if name not in properties
            }
            if extra_values:
                prepared[_additional_properties_attribute(properties)] = extra_values
        return prepared

    return value


def _failure(
    success: EsiSuccess,
    *,
    operation_id: str,
    code: _FailureCode,
    message: str,
) -> ValidationFailure:
    return ValidationFailure(
        success=success,
        operation_id=operation_id,
        code=code,
        message=message,
    )


def _validate_generated_response[ModelT](
    *,
    success: EsiSuccess,
    operation_id: str,
    compatibility_date: str,
    response_schemas: Mapping[int, object | None],
    decoders: Mapping[int, Callable[[object], ModelT] | None],
    one_of_decoders: (
        Mapping[
            int,
            Mapping[tuple[str, ...], Mapping[int, Callable[[object], object]]],
        ]
        | None
    ) = None,
    one_of_tags: (
        Mapping[int, Mapping[tuple[str, ...], Mapping[int, tuple[str, str]]]] | None
    ) = None,
) -> ValidatedSuccess[ModelT] | ValidationFailure:
    """Validate one generated operation response without exposing error details."""
    status = success.http_status
    if (
        isinstance(status, bool)
        or not isinstance(status, int)
        or not 200 <= status <= 299
    ):
        return _failure(
            success,
            operation_id=operation_id,
            code="invalid_status",
            message="The successful response has an invalid HTTP status.",
        )
    if status not in response_schemas:
        return _failure(
            success,
            operation_id=operation_id,
            code="unsupported_status",
            message="The HTTP status is not declared for this operation.",
        )
    schema = response_schemas[status]
    if schema is None:
        if success.data is not None:
            return _failure(
                success,
                operation_id=operation_id,
                code="invalid_response",
                message="The response body does not match the declared schema.",
            )
        return ValidatedSuccess(
            validated_model=cast(ModelT, None),
            success=success,
        )
    decoder = decoders.get(status)
    if decoder is None:
        raise RuntimeError("Generated response decoder is missing")
    try:
        prepared = _prepare_value(
            success.data,
            schema,
            operation_id=operation_id,
            compatibility_date=compatibility_date,
            path=(),
            one_of_decoders=(one_of_decoders or {}).get(status, {}),
            one_of_tags=(one_of_tags or {}).get(status, {}),
        )
        validated_model = decoder(prepared)
    except _InvalidResponse, msgspec.ValidationError, RecursionError:
        return _failure(
            success,
            operation_id=operation_id,
            code="invalid_response",
            message="The response body does not match the declared schema.",
        )
    return ValidatedSuccess(
        validated_model=validated_model,
        success=success,
    )


__all__ = [
    "ValidatedSuccess",
    "ValidatedSuccessView",
    "ValidationFailure",
    "Validator",
]
