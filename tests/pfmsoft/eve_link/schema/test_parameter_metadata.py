"""Tests for rewrite operation parameter metadata."""

from collections.abc import MutableMapping
from typing import cast

import pytest

from pfmsoft.eve_link.schema.operation_index import (
    SchemaIndexError,
    build_operation_index,
)
from pfmsoft.eve_link.schema.references import SchemaReferenceError


def _document(
    *,
    path_parameters: list[dict[str, object]] | None,
    operation_parameters: list[dict[str, object]],
) -> dict[str, object]:
    return {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items/{item_id}": {
                "parameters": path_parameters,
                "get": {"operationId": "GetItems", "parameters": operation_parameters},
            }
        },
        "components": {
            "schemas": {
                "Item": {"type": "integer"},
                "Alias": {"$ref": "#/components/schemas/Item"},
                "Recursive": {
                    "type": "array",
                    "items": {"$ref": "#/components/schemas/Recursive"},
                },
                "Choices": [{"type": "boolean"}],
            },
            "parameters": {
                "Tenant": {
                    "name": "X-Tenant",
                    "in": "header",
                    "schema": {"type": "string", "default": "tranquility"},
                },
                "TenantOverride": {
                    "name": "x-tenant",
                    "in": "header",
                    "schema": {"type": "string", "default": "singularity"},
                },
            },
        },
    }


def test_parameter_metadata_resolves_inheritance_and_overrides() -> None:
    """Resolve referenced headers and operation overrides without losing encoding."""
    doc = _document(
        path_parameters=[
            {"$ref": "#/components/parameters/Tenant"},
            {
                "name": "item_id",
                "in": "path",
                "required": True,
                "schema": {"type": "integer"},
            },
        ],
        operation_parameters=[
            {"$ref": "#/components/parameters/TenantOverride"},
            {
                "name": "ids",
                "in": "query",
                "style": "pipeDelimited",
                "explode": False,
                "allowReserved": True,
                "schema": {"type": "array", "items": {"type": "integer"}},
            },
            {"name": "active", "in": "query", "schema": {"type": "boolean"}},
        ],
    )

    operation = build_operation_index(doc).operations["GetItems"]
    parameters = {(p.location, p.name.casefold()): p for p in operation.parameters}

    assert len(parameters) == 4
    header = parameters["header", "x-tenant"]
    assert header.name == "x-tenant"
    assert header.schema == {"type": "string", "default": "singularity"}
    assert (header.style, header.explode) == ("simple", False)
    path = parameters["path", "item_id"]
    assert path.required
    assert (path.style, path.explode) == ("simple", False)
    ids = parameters["query", "ids"]
    assert (ids.style, ids.explode, ids.allow_reserved) == (
        "pipeDelimited",
        False,
        True,
    )
    assert ids.schema == {"type": "array", "items": {"type": "integer"}}
    active = parameters["query", "active"]
    assert (active.style, active.explode, active.required) == ("form", True, False)


def test_parameter_metadata_snapshots_nested_schema_and_references() -> None:
    """Keep unknown schema constraints and nested refs without mutable aliases."""
    schema: dict[str, object] = {
        "type": "array",
        "items": {"$ref": "#/components/schemas/Item"},
        "enum": [[1, 2]],
    }
    doc = _document(
        path_parameters=[{"$ref": "#/components/parameters/Tenant"}],
        operation_parameters=[{"name": "ids", "in": "query", "schema": schema}],
    )
    index = build_operation_index(doc)
    header, ids = index.operations["GetItems"].parameters
    schema["items"] = {"type": "string"}
    doc["components"] = {}

    assert header.schema == {"type": "string", "default": "tranquility"}
    assert ids.schema == {
        "type": "array",
        "items": {"$ref": "#/components/schemas/Item"},
        "enum": ((1, 2),),
    }
    assert index.resolve_schema_reference(reference="#/components/schemas/Alias") == {
        "type": "integer"
    }
    mutable_schema = cast(MutableMapping[str, object], ids.schema)
    with pytest.raises(TypeError):
        mutable_schema["type"] = "object"


def test_schema_references_use_a_deeply_immutable_snapshot() -> None:
    """Resolve nested or recursive references against the original schema snapshot."""
    doc = _document(
        path_parameters=[],
        operation_parameters=[
            {
                "name": "ids",
                "in": "query",
                "schema": {"$ref": "#/components/schemas/Recursive"},
            }
        ],
    )
    index = build_operation_index(doc)
    doc["components"] = {}

    recursive = index.resolve_schema_reference(
        reference="#/components/schemas/Recursive"
    )
    assert recursive == {
        "type": "array",
        "items": {"$ref": "#/components/schemas/Recursive"},
    }
    assert index.resolve_schema_reference(
        reference="#/components/schemas/Choices/0"
    ) == {"type": "boolean"}
    items = cast(MutableMapping[str, object], recursive["items"])
    with pytest.raises(TypeError):
        items["$ref"] = "changed"
    snapshot = cast(MutableMapping[str, object], index.schema_document)
    with pytest.raises(TypeError):
        snapshot["components"] = {}


def test_schema_reference_target_is_detached_from_source() -> None:
    """Mutating a nested source object cannot alter a pinned reference target."""
    target: dict[str, object] = {"type": "integer", "minimum": 1}
    doc = _document(path_parameters=[], operation_parameters=[])
    doc["components"] = {"schemas": {"Target": target}}
    index = build_operation_index(doc)

    target["type"] = "string"
    target["minimum"] = 20

    assert index.resolve_schema_reference(reference="#/components/schemas/Target") == {
        "type": "integer",
        "minimum": 1,
    }


@pytest.mark.parametrize(
    "reference",
    [
        "#/components/schemas/Missing",
        "https://example.invalid/schema",
        "#/info/version",
    ],
)
def test_invalid_schema_reference_fails_explicitly(reference: str) -> None:
    """Missing, external, and non-object schema references cannot become schemas."""
    index = build_operation_index(
        _document(path_parameters=[], operation_parameters=[])
    )

    with pytest.raises(SchemaReferenceError):
        index.resolve_schema_reference(reference=reference)


def test_schema_reference_does_not_silently_discard_siblings() -> None:
    """Ambiguous reference siblings are reported rather than silently discarded."""
    doc = _document(path_parameters=[], operation_parameters=[])
    doc["components"] = {
        "schemas": {
            "Alias": {"$ref": "#/components/schemas/Target", "nullable": True},
            "Target": {"type": "integer"},
        }
    }
    index = build_operation_index(doc)

    with pytest.raises(SchemaReferenceError):
        index.resolve_schema_reference(reference="#/components/schemas/Alias")


def test_parameter_names_are_scoped_by_location() -> None:
    """A query parameter does not override a path parameter of the same name."""
    doc = _document(
        path_parameters=[
            {
                "name": "item_id",
                "in": "path",
                "required": True,
                "schema": {"type": "integer"},
            }
        ],
        operation_parameters=[
            {"name": "item_id", "in": "query", "schema": {"type": "string"}}
        ],
    )
    parameters = build_operation_index(doc).operations["GetItems"].parameters
    assert {(p.location, p.name) for p in parameters} == {
        ("path", "item_id"),
        ("query", "item_id"),
    }


_INVALID_CASES: list[tuple[list[dict[str, object]] | None, list[dict[str, object]]]] = [
    ([{"$ref": "#/components/parameters/Missing"}], []),
    (
        [],
        [
            {"name": "accept", "in": "header", "schema": {"type": "string"}},
            {"name": "Accept", "in": "header", "schema": {"type": "string"}},
        ],
    ),
    (
        [],
        [
            {"name": "id", "in": "query", "schema": {"type": "integer"}},
            {"name": "id", "in": "query", "schema": {"type": "string"}},
        ],
    ),
    ([], [{"name": "id", "in": "path", "schema": {"type": "integer"}}]),
    ([], [{"name": "id", "in": "query"}]),
    (
        [],
        [{"name": "id", "in": "query", "content": {"application/json": {}}}],
    ),
    ([], [{"name": "id", "in": "cookie", "schema": {"type": "string"}}]),
    ([], [{"name": "id", "in": "query", "style": "simple", "schema": {}}]),
    ([], [{"name": "id", "in": "query", "required": "yes", "schema": {}}]),
    ([], [{"name": "id", "in": "query", "schema": {"default": float("nan")}}]),
    (None, []),
]


@pytest.mark.parametrize(("path_parameters", "operation_parameters"), _INVALID_CASES)
def test_invalid_parameter_metadata_fails_explicitly(
    path_parameters: list[dict[str, object]] | None,
    operation_parameters: list[dict[str, object]],
) -> None:
    """Invalid, unsupported, or ambiguous definitions never produce partial metadata."""
    with pytest.raises(SchemaIndexError):
        build_operation_index(
            _document(
                path_parameters=path_parameters,
                operation_parameters=operation_parameters,
            )
        )


def test_cyclic_parameter_schema_fails_explicitly() -> None:
    """Non-JSON cyclic Python structures cannot escape as a partial index."""
    cyclic: dict[str, object] = {}
    cyclic["items"] = cyclic
    with pytest.raises(SchemaIndexError, match="cyclic or too deeply nested"):
        build_operation_index(
            _document(
                path_parameters=[],
                operation_parameters=[{"name": "id", "in": "query", "schema": cyclic}],
            )
        )
