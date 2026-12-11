"""Tests for rewrite operation parameter metadata."""

from collections.abc import MutableMapping
from typing import cast

import pytest

from pfmsoft.eve_link.schema.operation_index import (
    SchemaIndexError,
    build_operation_index,
)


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
            }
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
    mutable_schema = cast(MutableMapping[str, object], ids.schema)
    with pytest.raises(TypeError):
        mutable_schema["type"] = "object"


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
