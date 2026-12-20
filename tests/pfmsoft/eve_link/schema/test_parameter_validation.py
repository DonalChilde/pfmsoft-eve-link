"""Tests for fail-closed rewrite parameter value validation."""

import pytest

from pfmsoft.eve_link.schema.operation_index import (
    OperationIndex,
    ParameterMetadata,
    build_operation_index,
)
from pfmsoft.eve_link.schema.parameter_validation import (
    ParameterSchemaError,
    validate_parameter_value,
)

_ABSENT = object()


def _parameter(
    schema: dict[str, object],
    *,
    components: dict[str, object] | None = None,
    openapi: str = "3.0.3",
    json_schema_dialect: object = _ABSENT,
) -> tuple[OperationIndex, ParameterMetadata]:
    document: dict[str, object] = {
        "openapi": openapi,
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items": {
                "get": {
                    "operationId": "GetItems",
                    "parameters": [{"name": "value", "in": "query", "schema": schema}],
                }
            }
        },
        "components": {"schemas": components or {}},
    }
    if json_schema_dialect is not _ABSENT:
        document["jsonSchemaDialect"] = json_schema_dialect
    index = build_operation_index(document)
    return index, index.operations["GetItems"].parameters[0]


def test_parameter_examples_are_annotations_not_constraints() -> None:
    """OpenAPI 3.1 examples describe values without changing validation."""
    index, parameter = _parameter(
        {
            "type": "integer",
            "examples": [1, 2],
            "x-common-model": "true",
        },
        openapi="3.1.0",
    )

    assert validate_parameter_value(3, parameter=parameter, index=index) is None


def test_unique_items_constraint_rejects_duplicate_values() -> None:
    """OpenAPI array uniqueness applies to JSON-equivalent values."""
    index, parameter = _parameter(
        {
            "type": "array",
            "items": {"type": "integer"},
            "uniqueItems": True,
        }
    )

    assert validate_parameter_value([1, 2], parameter=parameter, index=index) is None
    assert (
        validate_parameter_value([1, 1], parameter=parameter, index=index) is not None
    )


@pytest.mark.parametrize(
    ("schema", "value", "valid"),
    [
        ({"type": "boolean"}, True, True),
        ({"type": "boolean"}, 1, False),
        ({"type": "integer"}, 3, True),
        ({"type": "integer"}, True, False),
        ({"type": "integer", "format": "int32"}, 2**31, False),
        ({"type": "number", "minimum": 1, "maximum": 3}, 2.5, True),
        ({"type": "number", "minimum": 1, "maximum": 3}, 0, False),
        ({"type": "string", "minLength": 2, "maxLength": 3}, "ab", True),
        ({"type": "string", "minLength": 2, "maxLength": 3}, "a", False),
        ({"type": "string", "nullable": True}, None, True),
        ({"type": "string", "nullable": False}, None, False),
        ({"type": "string", "nullable": True, "enum": [None]}, None, True),
        ({"type": "boolean", "enum": [1]}, True, False),
        ({"type": "array", "items": {"type": "integer"}}, [1, 2], True),
        ({"type": "array", "items": {"type": "integer"}}, [1, True], False),
        ({"type": "array", "minItems": 1, "items": {"type": "integer"}}, [], False),
        (
            {"type": "array", "items": {"type": "integer"}, "enum": [[1, 2]]},
            [1, 2],
            True,
        ),
        (
            {"type": "array", "items": {"type": "integer"}, "enum": [[1, 2]]},
            [1, 3],
            False,
        ),
        (
            {"type": "array", "items": {"type": "integer"}, "enum": [[True]]},
            [1],
            False,
        ),
    ],
)
def test_parameter_value_schema(
    schema: dict[str, object], value: object, valid: bool
) -> None:
    """Validate JSON types, bounds, nullability, and arrays without coercion."""
    index, parameter = _parameter(schema)
    error = validate_parameter_value(value, parameter=parameter, index=index)

    assert (error is None) is valid
    if error is not None:
        assert error.code == "validation_error"


def test_referenced_array_item_uses_pinned_schema() -> None:
    """Resolve an item's schema from the same immutable snapshot as its operation."""
    index, parameter = _parameter(
        {"type": "array", "items": {"$ref": "#/components/schemas/Id"}},
        components={"Id": {"type": "integer", "minimum": 1}},
    )

    assert validate_parameter_value([1, 2], parameter=parameter, index=index) is None
    assert (
        validate_parameter_value([1, 0], parameter=parameter, index=index) is not None
    )


def test_nullable_value_must_still_satisfy_enum() -> None:
    """Nullability does not bypass other constraints such as enum."""
    index, parameter = _parameter(
        {"type": "string", "nullable": True, "enum": ["hello"]}
    )

    assert validate_parameter_value(None, parameter=parameter, index=index) is not None


@pytest.mark.parametrize(
    "schema",
    [
        {"type": "string", "pattern": "^a"},
        {"type": "integer", "format": "unknown"},
        {"type": "array", "items": {"type": "string", "pattern": "^a"}},
        {"type": "array"},
        {"type": "string", "minLength": -1},
        {"type": "number", "minimum": True},
        {"type": {"unexpected": True}},
        {"type": "array", "items": {"$ref": "#/components/schemas/Missing"}},
    ],
)
def test_unsupported_or_invalid_schema_is_not_treated_as_valid(
    schema: dict[str, object],
) -> None:
    """Unsupported constraints fail even when the value would skip item checks."""
    index, parameter = _parameter(schema)

    with pytest.raises(ParameterSchemaError):
        validate_parameter_value([], parameter=parameter, index=index)


def test_recursive_parameter_schema_fails_explicitly() -> None:
    """Recursive schemas are not accepted until recursive evaluation is supported."""
    index, parameter = _parameter(
        {"$ref": "#/components/schemas/Node"},
        components={
            "Node": {
                "type": "array",
                "items": {"$ref": "#/components/schemas/Node"},
            }
        },
    )
    with pytest.raises(ParameterSchemaError):
        validate_parameter_value([], parameter=parameter, index=index)


def test_validation_error_does_not_echo_submitted_value() -> None:
    """Structured parameter errors do not disclose the submitted value."""
    index, parameter = _parameter({"type": "integer"})
    error = validate_parameter_value("secret-value", parameter=parameter, index=index)

    assert error is not None
    assert "secret-value" not in error.message


def test_parameter_cannot_be_validated_against_another_schema_snapshot() -> None:
    """Identical-looking descriptors cannot use another snapshot's references."""
    first, parameter = _parameter(
        {"$ref": "#/components/schemas/Id"},
        components={"Id": {"type": "integer"}},
    )
    second, _ = _parameter(
        {"$ref": "#/components/schemas/Id"},
        components={"Id": {"type": "string"}},
    )

    assert validate_parameter_value(1, parameter=parameter, index=first) is None
    with pytest.raises(ParameterSchemaError, match="does not belong"):
        validate_parameter_value(1, parameter=parameter, index=second)


@pytest.mark.parametrize("version", ["3.2.0", "3.0.invalid"])
def test_unsupported_openapi_dialect_fails_explicitly(version: str) -> None:
    """Do not apply supported semantics to an unknown OpenAPI dialect."""
    index, parameter = _parameter({"type": "string"}, openapi=version)
    with pytest.raises(ParameterSchemaError, match="OpenAPI 3"):
        validate_parameter_value("value", parameter=parameter, index=index)


@pytest.mark.parametrize(
    ("schema", "value", "valid"),
    [
        ({"type": "integer", "minimum": 1, "format": "int32"}, 1, True),
        ({"type": "integer"}, 1.0, True),
        ({"type": "integer"}, 1.5, False),
        ({"type": "integer"}, True, False),
        ({"type": "integer"}, float("inf"), False),
        ({"type": ["string", "null"]}, None, True),
        ({"type": ["null", "string"], "minLength": 2}, "a", False),
        ({"type": ["integer"]}, 1.0, True),
        ({"type": ["integer", "null"], "enum": [1]}, None, False),
        ({"type": "array", "items": {"type": ["integer", "null"]}}, [1.0, None], True),
        ({"type": "array", "items": {"type": "integer"}}, [1.5], False),
    ],
)
def test_openapi_31_parameter_semantics(
    schema: dict[str, object], value: object, valid: bool
) -> None:
    """Use JSON Schema integer and nullable-union semantics in OpenAPI 3.1."""
    index, parameter = _parameter(schema, openapi="3.1.0")

    assert (
        validate_parameter_value(value, parameter=parameter, index=index) is None
    ) is valid


def test_openapi_30_integer_handling_is_unchanged() -> None:
    """Enabling JSON Schema integer semantics does not change 3.0 validation."""
    index, parameter = _parameter({"type": "integer"}, openapi="3.0.3")

    assert validate_parameter_value(1.0, parameter=parameter, index=index) is not None


@pytest.mark.parametrize(
    "schema",
    [
        {"type": "string", "nullable": True},
        {"type": "string", "nullable": False},
        {"type": ["string", "integer"]},
        {"type": ["string", "string"]},
        {"type": []},
        {"type": ["string", 3]},
        {"type": "string", "const": "value"},
        {"type": "string", "$schema": "https://json-schema.org/draft/2020-12/schema"},
        {"$ref": "#/components/schemas/Value", "minLength": 2},
    ],
)
def test_openapi_31_unsupported_schemas_fail_closed(schema: dict[str, object]) -> None:
    """Do not silently apply 3.0 keywords or ignore 3.1 validation constraints."""
    index, parameter = _parameter(
        schema, openapi="3.1.0", components={"Value": {"type": "string"}}
    )

    with pytest.raises(ParameterSchemaError):
        validate_parameter_value("value", parameter=parameter, index=index)


@pytest.mark.parametrize(
    ("dialect", "supported"),
    [
        ("https://spec.openapis.org/oas/3.1/dialect/base", True),
        ("https://json-schema.org/draft/2020-12/schema", False),
        ("https://example.invalid/custom-dialect", False),
        (None, False),
    ],
)
def test_openapi_31_explicit_document_dialect(dialect: object, supported: bool) -> None:
    """Only the recognized OpenAPI base dialect can be evaluated."""
    index, parameter = _parameter(
        {"type": "string"}, openapi="3.1.0", json_schema_dialect=dialect
    )

    if supported:
        assert (
            validate_parameter_value("value", parameter=parameter, index=index) is None
        )
    else:
        with pytest.raises(ParameterSchemaError, match="dialect"):
            validate_parameter_value("value", parameter=parameter, index=index)


def test_openapi_31_nested_reference_uses_selected_dialect() -> None:
    """Referenced array items retain 3.1 nullable and integer semantics."""
    index, parameter = _parameter(
        {"type": "array", "items": {"$ref": "#/components/schemas/Id"}},
        components={"Id": {"type": ["integer", "null"]}},
        openapi="3.1.0",
    )

    assert (
        validate_parameter_value([1.0, None], parameter=parameter, index=index) is None
    )


@pytest.mark.parametrize(
    "reference",
    ["#/components/schemas/Scoped/items", "#/components/schemas/Alias"],
)
@pytest.mark.parametrize("scope_keyword", ["$id", "$schema"])
def test_openapi_31_references_reject_ancestor_scope_changes(
    reference: str, scope_keyword: str
) -> None:
    """Local pointers cannot bypass a nested schema resource or dialect boundary."""
    index, parameter = _parameter(
        {"$ref": reference},
        components={
            "Alias": {"$ref": "#/components/schemas/Scoped/items"},
            "Scoped": {
                scope_keyword: "https://example.invalid/scope",
                "items": {"type": "integer"},
            },
        },
        openapi="3.1.0",
    )

    with pytest.raises(ParameterSchemaError):
        validate_parameter_value(1, parameter=parameter, index=index)
