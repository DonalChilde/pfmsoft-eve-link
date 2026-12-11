"""Tests for local OpenAPI reference-object resolution."""

import pytest

from pfmsoft.eve_link.schema.references import (
    SchemaReferenceError,
    resolve_reference_object,
)


def test_resolves_chained_escaped_parameter_references() -> None:
    """Resolve URI escapes, JSON pointer escapes, and a chain of references."""
    parameter: dict[str, object] = {
        "in": "header",
        "name": "X-Tenant",
        "schema": {"type": "string"},
    }
    schema: dict[str, object] = {
        "components": {
            "parameters": {
                "Tenant Name": {"$ref": "#/components/parameters/A~1B~0C"},
                "A/B~C": parameter,
            }
        }
    }

    resolved = resolve_reference_object(
        schema, value={"$ref": "#/components/parameters/Tenant%20Name"}
    )

    assert resolved == parameter
    assert schema["components"] == {
        "parameters": {
            "Tenant Name": {"$ref": "#/components/parameters/A~1B~0C"},
            "A/B~C": parameter,
        }
    }


def test_pointer_can_reference_array_element() -> None:
    """JSON pointers may traverse arrays using canonical indices."""
    assert resolve_reference_object(
        {"items": [{"name": "first"}, {"name": "second"}]},
        value={"$ref": "#/items/1"},
    ) == {"name": "second"}


def test_nested_recursive_schema_reference_is_not_expanded() -> None:
    """Resolving one object leaves recursive references in its children intact."""
    node: dict[str, object] = {
        "type": "object",
        "properties": {"next": {"$ref": "#/components/schemas/Node"}},
    }
    schema: dict[str, object] = {"components": {"schemas": {"Node": node}}}

    assert (
        resolve_reference_object(schema, value={"$ref": "#/components/schemas/Node"})
        == node
    )


def test_indirect_reference_cycle_is_rejected() -> None:
    """Cycles through multiple reference objects cannot loop indefinitely."""
    schema: dict[str, object] = {
        "first": {"$ref": "#/second"},
        "second": {"$ref": "#/first"},
    }
    with pytest.raises(SchemaReferenceError, match="Cyclic"):
        resolve_reference_object(schema, value={"$ref": "#/first"})


@pytest.mark.parametrize(
    "reference",
    [
        "https://example.invalid/schema.json#/parameter",
        "relative.json#/parameter",
        "#/missing",
        "#/items/01",
        "#/items/3",
        "#/items/-",
        "#/items/~2",
        "#/items/%GG",
        "#/items/%FF",
        "#/scalar/key",
        "#/scalar",
        "#/loop",
    ],
)
def test_rejects_unsupported_or_invalid_references(reference: str) -> None:
    """Never silently substitute unresolved, invalid, or cyclic references."""
    schema: dict[str, object] = {
        "items": [{"name": "first"}],
        "scalar": "not an object",
        "loop": {"$ref": "#/loop"},
    }
    with pytest.raises(SchemaReferenceError):
        resolve_reference_object(schema, value={"$ref": reference})


@pytest.mark.parametrize(
    "value",
    [
        {"$ref": None},
        {"$ref": "#/parameter", "required": True},
        [],
    ],
)
def test_rejects_invalid_or_ambiguous_reference_objects(value: object) -> None:
    """Invalid reference objects cannot silently discard sibling properties."""
    with pytest.raises(SchemaReferenceError):
        resolve_reference_object({"parameter": {"name": "x"}}, value=value)
