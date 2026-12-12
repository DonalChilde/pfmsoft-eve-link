"""Fail-closed validation of a subset of OpenAPI parameter schemas.

This is not yet a complete request validator. Unsupported schema features raise an
explicit error instead of being silently ignored.
"""

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Literal, cast

from pfmsoft.eve_link.models import EsiError
from pfmsoft.eve_link.schema.operation_index import (
    FrozenJson,
    OperationIndex,
    ParameterMetadata,
)
from pfmsoft.eve_link.schema.references import SchemaReferenceError

type _Kind = Literal["string", "integer", "number", "boolean", "array"]
type _Number = int | float


class ParameterSchemaError(ValueError):
    """A parameter schema is invalid or uses an unsupported feature."""


@dataclass(frozen=True, slots=True, kw_only=True)
class _CompiledSchema:
    kind: _Kind
    nullable: bool
    enum: tuple[FrozenJson, ...] | None
    minimum: _Number | None = None
    maximum: _Number | None = None
    min_size: int | None = None
    max_size: int | None = None
    integer_format: str | None = None
    items: _CompiledSchema | None = None


_COMMON_KEYS = frozenset(
    {
        "type",
        "nullable",
        "enum",
        "title",
        "description",
        "default",
        "deprecated",
        "example",
        "externalDocs",
        "xml",
    }
)
_TYPE_KEYS: dict[_Kind, frozenset[str]] = {
    "string": frozenset({"minLength", "maxLength"}),
    "integer": frozenset({"minimum", "maximum", "format"}),
    "number": frozenset({"minimum", "maximum"}),
    "boolean": frozenset(),
    "array": frozenset({"items", "minItems", "maxItems"}),
}


def _number(value: object) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and (not isinstance(value, float) or math.isfinite(value))
    )


def _bound(schema: Mapping[str, FrozenJson], key: str) -> _Number | None:
    if key not in schema:
        return None
    value = schema[key]
    if not _number(value):
        raise ParameterSchemaError("Invalid numeric schema bound")
    return cast(_Number, value)


def _size(schema: Mapping[str, FrozenJson], key: str) -> int | None:
    if key not in schema:
        return None
    value = schema[key]
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ParameterSchemaError("Invalid size schema bound")
    return value


def _compile(
    schema: Mapping[str, FrozenJson],
    *,
    index: OperationIndex,
    references: frozenset[str],
) -> _CompiledSchema:
    if "$ref" in schema:
        reference = schema["$ref"]
        if len(schema) != 1 or not isinstance(reference, str):
            raise ParameterSchemaError("Invalid or ambiguous schema reference")
        if reference in references:
            raise ParameterSchemaError("Recursive parameter schemas are not supported")
        try:
            target = index.resolve_schema_reference(reference=reference)
        except SchemaReferenceError as exc:
            raise ParameterSchemaError("Invalid parameter schema reference") from exc
        return _compile(target, index=index, references=references | {reference})

    kind = schema.get("type")
    if not isinstance(kind, str) or kind not in _TYPE_KEYS:
        raise ParameterSchemaError("Unsupported parameter schema type")
    if any(
        key not in _COMMON_KEYS
        and key not in _TYPE_KEYS[kind]
        and not key.startswith("x-")
        for key in schema
    ):
        raise ParameterSchemaError("Unsupported parameter schema constraint")

    nullable = schema.get("nullable", False)
    if not isinstance(nullable, bool):
        raise ParameterSchemaError("Invalid nullable schema setting")
    enum = schema.get("enum")
    if "enum" in schema and (not isinstance(enum, tuple) or not enum):
        raise ParameterSchemaError("Invalid schema enum")
    enum = cast(tuple[FrozenJson, ...] | None, enum)

    integer_format: str | None = None
    if "format" in schema:
        format_value = schema["format"]
        if format_value not in ("int32", "int64"):
            raise ParameterSchemaError("Unsupported integer format")
        integer_format = cast(str, format_value)

    items: _CompiledSchema | None = None
    if kind == "array":
        raw_items = schema.get("items")
        if not isinstance(raw_items, Mapping):
            raise ParameterSchemaError("Array parameter requires an item schema")
        items = _compile(
            cast(Mapping[str, FrozenJson], raw_items),
            index=index,
            references=references,
        )

    min_key = "minLength" if kind == "string" else "minItems"
    max_key = "maxLength" if kind == "string" else "maxItems"
    return _CompiledSchema(
        kind=kind,
        nullable=nullable,
        enum=enum,
        minimum=_bound(schema, "minimum"),
        maximum=_bound(schema, "maximum"),
        min_size=_size(schema, min_key),
        max_size=_size(schema, max_key),
        integer_format=integer_format,
        items=items,
    )


def _json_equal(value: object, expected: FrozenJson) -> bool:
    if expected is None or isinstance(expected, (str, bool)):
        return type(value) is type(expected) and value == expected
    if isinstance(expected, (int, float)):
        return _number(value) and value == expected
    if isinstance(expected, tuple):
        if not isinstance(value, list):
            return False
        actual = cast(list[object], value)
        return len(actual) == len(expected) and all(
            _json_equal(item, comparison)
            for item, comparison in zip(actual, expected, strict=True)
        )
    if not isinstance(value, dict):
        return False
    actual_object = cast(dict[object, object], value)
    return len(actual_object) == len(expected) and all(
        key in actual_object and _json_equal(actual_object[key], item)
        for key, item in expected.items()
    )


def _validate(value: object, schema: _CompiledSchema) -> EsiError | None:
    if value is None:
        if not schema.nullable:
            return EsiError(code="validation_error", message="Parameter cannot be null")
    else:
        match schema.kind:
            case "string":
                valid_type = isinstance(value, str)
            case "integer":
                valid_type = isinstance(value, int) and not isinstance(value, bool)
            case "number":
                valid_type = _number(value)
            case "boolean":
                valid_type = isinstance(value, bool)
            case "array":
                valid_type = isinstance(value, list)
        if not valid_type:
            return EsiError(code="validation_error", message="Invalid parameter type")

    if schema.enum is not None and not any(
        _json_equal(value, item) for item in schema.enum
    ):
        return EsiError(
            code="validation_error", message="Parameter is not an allowed value"
        )
    if value is None:
        return None

    if schema.kind in ("integer", "number"):
        numeric = cast(_Number, value)
        if (schema.minimum is not None and numeric < schema.minimum) or (
            schema.maximum is not None and numeric > schema.maximum
        ):
            return EsiError(
                code="validation_error", message="Parameter is outside its bounds"
            )
        if schema.integer_format is not None:
            bits = 32 if schema.integer_format == "int32" else 64
            if not -(2 ** (bits - 1)) <= numeric < 2 ** (bits - 1):
                return EsiError(
                    code="validation_error", message="Integer is outside its format"
                )

    if schema.kind in ("string", "array"):
        sized = cast(str | list[object], value)
        if (schema.min_size is not None and len(sized) < schema.min_size) or (
            schema.max_size is not None and len(sized) > schema.max_size
        ):
            return EsiError(
                code="validation_error", message="Parameter size is outside its bounds"
            )
    if schema.kind == "array":
        assert schema.items is not None
        for item in cast(Sequence[object], value):
            error = _validate(item, schema.items)
            if error is not None:
                return error
    return None


def validate_parameter_value(
    value: object, *, parameter: ParameterMetadata, index: OperationIndex
) -> EsiError | None:
    """Validate a submitted value using a parameter from the same pinned index.

    Invalid values return a structured error without echoing the submitted value.
    Unsupported or malformed OpenAPI schemas raise ParameterSchemaError.
    """
    version = index.schema_document.get("openapi")
    if not isinstance(version, str):
        raise ParameterSchemaError("Only OpenAPI 3.0 parameter schemas are supported")
    parts = version.split(".")
    if (
        len(parts) != 3
        or parts[:2] != ["3", "0"]
        or not parts[2].isascii()
        or not parts[2].isdecimal()
    ):
        raise ParameterSchemaError("Only OpenAPI 3.0 parameter schemas are supported")
    if not any(
        candidate is parameter
        for operation in index.operations.values()
        for candidate in operation.parameters
    ):
        raise ParameterSchemaError("Parameter does not belong to the supplied schema")
    try:
        compiled = _compile(parameter.schema, index=index, references=frozenset())
    except RecursionError as exc:
        raise ParameterSchemaError("Parameter schema is too deeply nested") from exc
    try:
        return _validate(value, compiled)
    except RecursionError:
        return EsiError(
            code="validation_error", message="Parameter is too deeply nested"
        )
