"""Tests for response-schema analysis used by code generation."""

from collections.abc import Mapping
from typing import cast

import pytest

from pfmsoft.eve_link.codegen.schema import (
    ResponseFieldMetadata,
    ResponseSchemaContext,
    analyze_response_schemas,
    safe_dereference_schema,
)
from pfmsoft.eve_link.schema.models import EsiSchema
from pfmsoft.eve_link.schema.references import SchemaReferenceError


def test_safe_dereference_preserves_reference_annotations_and_provenance() -> None:
    """Resolve nested refs while retaining supported sibling annotations."""
    root: dict[str, object] = {
        "components": {
            "schemas": {
                "Item": {
                    "type": "object",
                    "properties": {
                        "item_id": {
                            "$ref": "#/components/schemas/Identifier",
                            "description": "The item ID.",
                            "example": 42,
                        }
                    },
                },
                "Identifier": {"type": "integer", "minimum": 1},
                "ItemAlias": {
                    "$ref": "#/components/schemas/Item",
                    "description": "A referenced item.",
                },
            }
        }
    }

    resolved = safe_dereference_schema(
        root=root,
        schema={"$ref": "#/components/schemas/ItemAlias"},
    )

    item = cast(Mapping[str, object], resolved.schema)
    properties = cast(Mapping[str, object], item["properties"])
    assert properties["item_id"] == {"type": "integer", "minimum": 1}
    assert [item.reference for item in resolved.provenance] == [
        "#/components/schemas/ItemAlias",
        "#/components/schemas/Item",
        "#/components/schemas/Identifier",
    ]
    assert resolved.provenance[1].sibling_annotations == {
        "description": "A referenced item.",
    }
    assert resolved.provenance[2].sibling_annotations == {
        "description": "The item ID.",
        "example": 42,
    }

    with pytest.raises(TypeError):
        item["type"] = "array"  # type: ignore[index]


def test_safe_dereference_rejects_unsupported_reference_siblings() -> None:
    """Reject validation constraints beside a reference instead of dropping them."""
    root = {"components": {"schemas": {"Count": {"type": "integer"}}}}

    with pytest.raises(
        SchemaReferenceError, match="Unsupported schema reference sibling"
    ):
        safe_dereference_schema(
            root=root,
            schema={"$ref": "#/components/schemas/Count", "minimum": 0},
        )


def test_safe_dereference_rejects_nested_recursive_schema_references() -> None:
    """Report recursive schemas instead of expanding them indefinitely."""
    node = {
        "type": "object",
        "properties": {"next": {"$ref": "#/components/schemas/Node"}},
    }
    root = {"components": {"schemas": {"Node": node}}}

    with pytest.raises(SchemaReferenceError, match="Cyclic"):
        safe_dereference_schema(
            root=root,
            schema={"$ref": "#/components/schemas/Node"},
        )


@pytest.mark.parametrize(
    ("reference", "target"),
    [
        ("https://example.invalid/schema.json", {"type": "integer"}),
        ("#/other", {"type": "integer"}),
        (
            "#/components/schemas/Scoped",
            {"$id": "https://example.invalid/schema", "type": "integer"},
        ),
        (
            "#/components/schemas/Dialect",
            {"$schema": "https://json-schema.org/draft/2020-12/schema"},
        ),
    ],
)
def test_safe_dereference_rejects_external_and_scoped_references(
    reference: str, target: dict[str, object]
) -> None:
    """Reject external refs and schema-resource or dialect boundaries."""
    root = {
        "other": {"type": "integer"},
        "components": {
            "schemas": {"Target": target, "Scoped": target, "Dialect": target}
        },
    }
    with pytest.raises(SchemaReferenceError):
        safe_dereference_schema(root=root, schema={"$ref": reference})


def test_analyze_response_schemas_keeps_status_shapes_and_is_immutable() -> None:
    """Extract status-specific models and bodyless 204 metadata."""
    root: dict[str, object] = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items/": {
                "get": {
                    "operationId": "GetItems",
                    "tags": ["Items"],
                    "responses": {
                        "200": {
                            "description": "A list.",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "array",
                                        "items": {"$ref": "#/components/schemas/Item"},
                                    }
                                }
                            },
                        },
                        "201": {
                            "description": "Created.",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "created": {
                                                "$ref": "#/components/schemas/Flag",
                                                "description": "Creation result.",
                                            }
                                        },
                                        "required": ["created"],
                                    }
                                }
                            },
                        },
                        "204": {
                            "description": "No content.",
                            "content": {"application/json": {"schema": {}}},
                        },
                    },
                }
            }
        },
        "components": {
            "schemas": {
                "Flag": {
                    "type": "boolean",
                    "description": "Target description.",
                },
                "Item": {
                    "type": "object",
                    "properties": {"item_id": {"type": "integer"}},
                    "required": ["item_id"],
                },
            }
        },
    }
    schema = EsiSchema(raw_schema=root, dereferenced_schema=root)

    context = analyze_response_schemas(schema=schema)

    assert isinstance(context, ResponseSchemaContext)
    assert context.compatibility_date == "2026-11-19"
    assert len(context.models) == 1
    assert context.models[0].name == "GetItemsResponse"
    assert context.models[0].responses == context.responses
    assert [
        (response.operation_id, response.tag, response.status_code)
        for response in context.responses
    ] == [
        ("GetItems", "Items", 200),
        ("GetItems", "Items", 201),
        ("GetItems", "Items", 204),
    ]
    assert context.responses[0].media_type == "application/json"
    assert context.responses[0].model_name == "GetItemsResponse"
    assert context.responses[0].schema == {
        "type": "array",
        "items": {
            "type": "object",
            "properties": {"item_id": {"type": "integer"}},
            "required": ("item_id",),
        },
    }
    assert context.responses[2].media_type is None
    assert context.responses[2].schema is None
    assert context.responses[1].fields == (
        ResponseFieldMetadata(
            name="created",
            required=True,
            schema={"type": "boolean", "description": "Target description."},
            description="Creation result.",
        ),
    )
    with pytest.raises(TypeError):
        context.responses[0].schema["type"] = "object"  # type: ignore[index]
    assert context == analyze_response_schemas(schema=schema)


def test_analyze_response_schemas_uses_raw_schema_when_available() -> None:
    """Inspect raw reference siblings that a prior dereferencer might drop."""
    raw: dict[str, object] = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items/": {
                "get": {
                    "operationId": "GetItems",
                    "responses": {
                        "200": {
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/Count",
                                        "minimum": 0,
                                    }
                                }
                            }
                        }
                    },
                }
            }
        },
        "other": {"type": "integer"},
        "components": {
            "schemas": {"Count": {"type": "integer"}},
        },
    }
    dereferenced = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items/": {
                "get": {
                    "operationId": "GetItems",
                    "responses": {
                        "200": {
                            "content": {
                                "application/json": {"schema": {"type": "integer"}}
                            }
                        }
                    },
                }
            }
        },
    }
    schema = EsiSchema(raw_schema=raw, dereferenced_schema=dereferenced)

    context = analyze_response_schemas(schema=schema)

    assert context.responses == ()
    assert context.models == ()
    assert len(context.diagnostics) == 1
    assert context.diagnostics[0].operation_id == "GetItems"
    assert "minimum" in context.diagnostics[0].message


def test_analyze_response_schemas_reports_unsupported_success_status() -> None:
    """Do not silently accept success statuses outside the approved set."""
    root: dict[str, object] = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items/": {
                "get": {
                    "operationId": "GetItems",
                    "responses": {
                        "202": {
                            "description": "Accepted.",
                            "content": {
                                "application/json": {"schema": {"type": "integer"}}
                            },
                        },
                        "2XX": {"description": "Any success."},
                    },
                }
            }
        },
    }
    schema = EsiSchema(raw_schema=root, dereferenced_schema=root)

    context = analyze_response_schemas(schema=schema)

    assert context.responses == ()
    assert context.models == ()
    assert [(item.operation_id, item.message) for item in context.diagnostics] == [
        ("GetItems", "Unsupported success status 202"),
        ("GetItems", "Unsupported success status 2XX"),
    ]


def test_analyze_response_schemas_records_skipped_open_map_schemas() -> None:
    """Record paths for response shapes skipped by the additional-properties rule."""
    root: dict[str, object] = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items/": {
                "get": {
                    "operationId": "GetItems",
                    "responses": {
                        "200": {
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "attributes": {
                                                "type": "object",
                                                "additionalProperties": True,
                                            }
                                        },
                                    }
                                }
                            }
                        }
                    },
                }
            }
        },
    }
    schema = EsiSchema(raw_schema=root, dereferenced_schema=root)

    context = analyze_response_schemas(schema=schema)

    assert context.responses == ()
    assert context.models == ()
    assert len(context.diagnostics) == 1
    assert context.diagnostics[0].kind == "skip"
    assert context.diagnostics[0].operation_id == "GetItems"
    assert context.diagnostics[0].schema_path == (
        "properties",
        "attributes",
        "additionalProperties",
    )
