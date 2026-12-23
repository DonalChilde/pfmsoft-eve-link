"""Fail-closed validation of a subset of OpenAPI parameter schemas.

This is not yet a complete request validator. Unsupported schema features raise an
explicit error instead of being silently ignored.
"""

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Literal, cast

import msgspec

from pfmsoft.eve_link.models import EsiError
from pfmsoft.eve_link.schema.operation_index import (
    FrozenJson,
    OperationIndex,
    ParameterMetadata,
)
from pfmsoft.eve_link.schema.references import SchemaReferenceError

type _Kind = Literal["string", "integer", "number", "boolean", "array", "object"]
type _Number = int | float
type _Dialect = Literal["3.0", "3.1"]


class ParameterSchemaError(ValueError):
    """A parameter schema is invalid or uses an unsupported feature."""


def _parameter_default(
    parameter: ParameterMetadata, *, index: OperationIndex
) -> object:
    """Resolve a parameter's default against its pinned schema document."""
    schema = parameter.schema
    if "$ref" in schema:
        reference = schema["$ref"]
        if not isinstance(reference, str) or len(schema) != 1:
            raise ParameterSchemaError(
                "Invalid or ambiguous parameter schema reference"
            )
        try:
            schema = index.resolve_schema_reference(reference=reference)
        except SchemaReferenceError as error:
            raise ParameterSchemaError("Invalid parameter schema reference") from error
    return schema.get("default", msgspec.UNSET)


def _parameter_serialization_error(
    value: object, *, parameter: ParameterMetadata
) -> str | None:
    """Describe unsupported wire encodings without echoing parameter values."""
    supported = (
        {"form", "spaceDelimited", "pipeDelimited"}
        if parameter.location == "query"
        else {"simple"}
    )
    if parameter.style not in supported:
        return f"Unsupported parameter serialization style '{parameter.style}'"
    if parameter.style in {"spaceDelimited", "pipeDelimited"} and (
        parameter.explode or not isinstance(value, (list, tuple))
    ):
        return "Unsupported delimited-array parameter serialization settings"
    if isinstance(value, Mapping):
        return "Object parameter serialization is unsupported"
    if isinstance(value, (list, tuple)) and any(
        isinstance(item, (Mapping, list, tuple))
        for item in cast(Sequence[object], value)
    ):
        return "Nested array parameter serialization is unsupported"
    return None


@dataclass(frozen=True, slots=True, kw_only=True)
class _CompiledSchema:
    kind: _Kind
    nullable: bool
    enum: tuple[FrozenJson, ...] | None
    integral_floats: bool = False
    minimum: _Number | None = None
    maximum: _Number | None = None
    min_size: int | None = None
    max_size: int | None = None
    integer_format: str | None = None
    items: _CompiledSchema | None = None
    unique_items: bool = False
    properties: Mapping[str, _CompiledSchema] | None = None
    required: frozenset[str] = frozenset()
    additional_properties: bool = True


_COMMON_KEYS = frozenset(
    {
        "type",
        "enum",
        "title",
        "description",
        "default",
        "deprecated",
        "example",
        "examples",
        "externalDocs",
        "xml",
    }
)
_OAS_31_DIALECT = "https://spec.openapis.org/oas/3.1/dialect/base"
_TYPE_KEYS: dict[_Kind, frozenset[str]] = {
    "string": frozenset({"minLength", "maxLength"}),
    "integer": frozenset({"minimum", "maximum", "format"}),
    "number": frozenset({"minimum", "maximum"}),
    "boolean": frozenset(),
    "array": frozenset({"items", "minItems", "maxItems", "uniqueItems"}),
    "object": frozenset(
        {
            "properties",
            "required",
            "additionalProperties",
            "minProperties",
            "maxProperties",
        }
    ),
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
    dialect: _Dialect,
) -> _CompiledSchema:
    if "$ref" in schema:
        reference = schema["$ref"]
        if len(schema) != 1 or not isinstance(reference, str):
            raise ParameterSchemaError("Invalid or ambiguous schema reference")
        if reference in references:
            raise ParameterSchemaError("Recursive parameter schemas are not supported")
        try:
            target = index.resolve_schema_reference(
                reference=reference, reject_schema_scopes=dialect == "3.1"
            )
        except SchemaReferenceError as exc:
            raise ParameterSchemaError("Invalid parameter schema reference") from exc
        return _compile(
            target, index=index, references=references | {reference}, dialect=dialect
        )

    raw_type = schema.get("type")
    nullable = False
    if dialect == "3.1" and isinstance(raw_type, tuple):
        if (
            not raw_type
            or not all(isinstance(item, str) for item in raw_type)
            or len(set(raw_type)) != len(raw_type)
        ):
            raise ParameterSchemaError("Invalid parameter schema type")
        nullable = "null" in raw_type
        non_null_types = [item for item in raw_type if item != "null"]
        if len(non_null_types) != 1:
            raise ParameterSchemaError("Unsupported parameter schema type")
        kind = non_null_types[0]
    else:
        kind = raw_type
    if not isinstance(kind, str) or kind not in _TYPE_KEYS:
        raise ParameterSchemaError("Unsupported parameter schema type")
    if any(
        key not in _COMMON_KEYS
        and not (key == "nullable" and dialect == "3.0")
        and key not in _TYPE_KEYS[kind]
        and not key.startswith("x-")
        for key in schema
    ):
        raise ParameterSchemaError("Unsupported parameter schema constraint")

    if dialect == "3.0":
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
    unique_items = False
    if kind == "array":
        raw_items = schema.get("items")
        if not isinstance(raw_items, Mapping):
            raise ParameterSchemaError("Array parameter requires an item schema")
        items = _compile(
            cast(Mapping[str, FrozenJson], raw_items),
            index=index,
            references=references,
            dialect=dialect,
        )
        raw_unique = schema.get("uniqueItems", False)
        if not isinstance(raw_unique, bool):
            raise ParameterSchemaError("Invalid uniqueItems setting")
        unique_items = raw_unique

    properties: dict[str, _CompiledSchema] | None = None
    required: frozenset[str] = frozenset()
    additional_properties = True
    if kind == "object":
        raw_properties = schema.get("properties", {})
        if not isinstance(raw_properties, Mapping):
            raise ParameterSchemaError("Object properties must be a mapping")
        properties = {}
        for name, property_schema in cast(
            Mapping[object, object], raw_properties
        ).items():
            if not isinstance(name, str) or not isinstance(property_schema, Mapping):
                raise ParameterSchemaError("Invalid object property schema")
            properties[name] = _compile(
                cast(Mapping[str, FrozenJson], property_schema),
                index=index,
                references=references,
                dialect=dialect,
            )
        raw_required = schema.get("required", ())
        if (
            not isinstance(raw_required, tuple)
            or not all(isinstance(name, str) for name in raw_required)
            or len(set(raw_required)) != len(raw_required)
        ):
            raise ParameterSchemaError("Invalid object required property list")
        required = frozenset(cast(tuple[str, ...], raw_required))
        if not required.issubset(properties):
            raise ParameterSchemaError("Required object property is undeclared")
        raw_additional = schema.get("additionalProperties", True)
        if not isinstance(raw_additional, bool):
            raise ParameterSchemaError("Object additionalProperties must be boolean")
        additional_properties = raw_additional

    size_keys = {
        "string": ("minLength", "maxLength"),
        "array": ("minItems", "maxItems"),
        "object": ("minProperties", "maxProperties"),
    }
    min_key, max_key = size_keys.get(kind, ("minItems", "maxItems"))
    return _CompiledSchema(
        kind=kind,
        nullable=nullable,
        enum=enum,
        integral_floats=dialect == "3.1",
        minimum=_bound(schema, "minimum"),
        maximum=_bound(schema, "maximum"),
        min_size=_size(schema, min_key),
        max_size=_size(schema, max_key),
        integer_format=integer_format,
        items=items,
        unique_items=unique_items,
        properties=properties,
        required=required,
        additional_properties=additional_properties,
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
                valid_type = (
                    isinstance(value, int) and not isinstance(value, bool)
                ) or (
                    schema.integral_floats
                    and isinstance(value, float)
                    and math.isfinite(value)
                    and value.is_integer()
                )
            case "number":
                valid_type = _number(value)
            case "boolean":
                valid_type = isinstance(value, bool)
            case "array":
                valid_type = isinstance(value, list)
            case "object":
                valid_type = isinstance(value, dict)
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

    if schema.kind in ("string", "array", "object"):
        sized = cast(str | list[object] | dict[object, object], value)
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
        if schema.unique_items:
            values = cast(list[object], value)
            for index, item in enumerate(values):
                if any(
                    _json_equal(item, cast(FrozenJson, previous))
                    for previous in values[:index]
                ):
                    return EsiError(
                        code="validation_error",
                        message="Array items must be unique",
                    )
    if schema.kind == "object":
        actual = cast(dict[object, object], value)
        if any(not isinstance(key, str) for key in actual):
            return EsiError(
                code="validation_error", message="Object keys must be strings"
            )
        string_object = cast(dict[str, object], actual)
        assert schema.properties is not None
        if not schema.required.issubset(string_object):
            return EsiError(
                code="validation_error",
                message="Object is missing a required property",
            )
        if not schema.additional_properties and not set(string_object).issubset(
            schema.properties
        ):
            return EsiError(
                code="validation_error", message="Object has an unknown property"
            )
        for name, property_schema in schema.properties.items():
            if name in string_object:
                error = _validate(string_object[name], property_schema)
                if error is not None:
                    return error
    return None


def _dialect(index: OperationIndex) -> _Dialect:
    version = index.schema_document.get("openapi")
    if not isinstance(version, str):
        raise ParameterSchemaError("Only OpenAPI 3.0 and 3.1 schemas are supported")
    parts = version.split(".")
    if (
        len(parts) != 3
        or parts[:2] not in (["3", "0"], ["3", "1"])
        or not parts[2].isascii()
        or not parts[2].isdecimal()
    ):
        raise ParameterSchemaError("Only OpenAPI 3.0 and 3.1 schemas are supported")
    if parts[1] == "0":
        return "3.0"
    if (
        "jsonSchemaDialect" in index.schema_document
        and index.schema_document["jsonSchemaDialect"] != _OAS_31_DIALECT
    ):
        raise ParameterSchemaError("Unsupported OpenAPI 3.1 schema dialect")
    return "3.1"


def validate_parameter_value(
    value: object, *, parameter: ParameterMetadata, index: OperationIndex
) -> EsiError | None:
    """Validate a submitted value using a parameter from the same pinned index.

    Invalid values return a structured error without echoing the submitted value.
    Subsets of OpenAPI 3.0 and the OpenAPI 3.1 base dialect are supported.
    Unsupported or malformed schemas raise ParameterSchemaError.
    """
    dialect = _dialect(index)
    if not any(
        candidate is parameter
        for operation in index.operations.values()
        for candidate in operation.parameters
    ):
        raise ParameterSchemaError("Parameter does not belong to the supplied schema")
    try:
        compiled = _compile(
            parameter.schema, index=index, references=frozenset(), dialect=dialect
        )
    except RecursionError as exc:
        raise ParameterSchemaError("Parameter schema is too deeply nested") from exc
    try:
        return _validate(value, compiled)
    except RecursionError:
        return EsiError(
            code="validation_error", message="Parameter is too deeply nested"
        )


def validate_schema_value(
    value: object, *, schema: Mapping[str, FrozenJson], index: OperationIndex
) -> EsiError | None:
    """Validate a JSON value against a supported schema from the pinned index."""
    dialect = _dialect(index)
    try:
        compiled = _compile(
            schema, index=index, references=frozenset(), dialect=dialect
        )
    except RecursionError as exc:
        raise ParameterSchemaError("Schema is too deeply nested") from exc
    try:
        return _validate(value, compiled)
    except RecursionError:
        return EsiError(code="validation_error", message="Value is too deeply nested")
