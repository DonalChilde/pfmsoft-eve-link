"""Tests for schema-pinned request factory generation."""

import ast
import importlib
import inspect
import runpy
from pathlib import Path

import msgspec
import pytest

from pfmsoft.eve_link.codegen.request_factory import (
    RequestFactoryGenerationError,
    generate_request_factories,
)
from pfmsoft.eve_link.schema.models import EsiSchema


def test_factory_uses_direct_required_and_empty_parameter_maps() -> None:
    """Avoid filtering dictionaries containing no optional parameters."""
    source = generate_request_factories(schema=_schema()).files[
        "request_factory/items.py"
    ]
    module = ast.parse(source)
    function = next(node for node in module.body if isinstance(node, ast.FunctionDef))
    returned = function.body[-1]
    assert isinstance(returned, ast.Return)
    assert isinstance(returned.value, ast.Call)
    keywords = {keyword.arg: keyword.value for keyword in returned.value.keywords}
    assert isinstance(keywords["path_parameters"], ast.Dict)
    assert ast.unparse(keywords["path_parameters"]) == "{'item_id': item_id}"
    assert isinstance(keywords["header_parameters"], ast.Dict)
    assert ast.unparse(keywords["header_parameters"]) == "{}"


def test_factory_preserves_required_and_filters_optional_parameters(
    tmp_path: Path,
) -> None:
    """Keep required values and supplied optional zero or false values."""
    schema = _schema()
    assert schema.raw_schema is not None
    parameters = schema.raw_schema["paths"]["/items/{item_id}/"]["get"]["parameters"]
    parameters.extend(
        [
            {
                "name": "count",
                "in": "query",
                "required": True,
                "schema": {"type": "integer"},
            },
            {"name": "enabled", "in": "query", "schema": {"type": "boolean"}},
            {
                "name": "X-Required",
                "in": "header",
                "required": True,
                "schema": {"type": "string"},
            },
            {"name": "X-Optional", "in": "header", "schema": {"type": "integer"}},
        ]
    )
    generated = generate_request_factories(schema=schema)
    path = tmp_path / "factory.py"
    path.write_text(generated.files["request_factory/items.py"], encoding="utf-8")
    factory = runpy.run_path(str(path))["get_item"]
    omitted = factory(item_id=1, count=0, x_required="required")
    supplied = factory(
        item_id=1, count=0, x_required="required", enabled=False, x_optional=0
    )
    assert omitted.query_parameters == {"count": 0}
    assert omitted.header_parameters == {"X-Required": "required"}
    assert supplied.query_parameters == {"count": 0, "enabled": False}
    assert supplied.header_parameters == {"X-Required": "required", "X-Optional": 0}


def _schema(
    *,
    parameter_schema: dict[str, object] | None = None,
    pagination: bool = True,
    security: list[dict[str, list[str]]] | None = None,
    with_body: bool = False,
) -> EsiSchema:
    headers = {"X-Pages": {"schema": {"type": "integer"}}} if pagination else {}
    root = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items/{item_id}/": {
                "get": {
                    "operationId": "GetItem",
                    "tags": ["Items"],
                    **({"security": security} if security is not None else {}),
                    **(
                        {
                            "requestBody": {
                                "required": True,
                                "content": {
                                    "application/json": {"schema": {"type": "string"}}
                                },
                            }
                        }
                        if with_body
                        else {}
                    ),
                    "parameters": [
                        {
                            "name": "item_id",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "integer"},
                        },
                        {
                            "name": "order_type",
                            "in": "query",
                            "schema": parameter_schema
                            or {"type": "string", "enum": ["buy", "sell"]},
                        },
                        {
                            "name": "page",
                            "in": "query",
                            "schema": {"type": "integer"},
                        },
                    ],
                    "responses": {
                        "200": {
                            "description": "Items returned",
                            "headers": headers,
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "array",
                                        "items": {"type": "string"},
                                    }
                                }
                            },
                        }
                    },
                }
            }
        },
    }
    return EsiSchema(raw_schema=root, dereferenced_schema=root)


def test_factory_pins_date_and_preserves_optional_correlation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Create pinned requests with only caller-supplied optional values."""
    schema = _schema()
    assert schema.raw_schema is not None
    parameters = schema.raw_schema["paths"]["/items/{item_id}/"]["get"]["parameters"]
    parameters.extend(
        [
            {"name": "X-Example", "in": "header", "schema": {"type": "string"}},
            {
                "name": "X-Compatibility-Date",
                "in": "header",
                "schema": {"type": "string"},
            },
        ]
    )
    generated = generate_request_factories(schema=schema)
    package = tmp_path / "factory_test"
    package.mkdir()
    (package / "__init__.py").write_text("", encoding="utf-8")
    for path, source in generated.files.items():
        target = package / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(source, encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))
    module = importlib.import_module("factory_test.request_factory.items")

    request = module.get_item(
        item_id=42, order_type="buy", x_example="example", user_data="batch-1"
    )
    omitted = module.get_item(item_id=42)

    assert request.operation_id == "GetItem"
    assert request.compatibility_date == "2026-11-19"
    assert request.path_parameters == {"item_id": 42}
    assert request.query_parameters == {"order_type": "buy"}
    assert request.header_parameters == {"X-Example": "example"}
    assert request.user_data == "batch-1"
    assert omitted.user_data is msgspec.UNSET
    assert omitted.query_parameters == {}
    assert "GetItem" in module.get_item.__doc__
    with pytest.raises(TypeError):
        module.get_item(item_id=42, page=2)
    with pytest.raises(TypeError):
        module.get_item(item_id=42, compatibility_date="latest")
    with pytest.raises(TypeError):
        module.get_item(item_id=42, x_compatibility_date="2026-12-10")


def test_factory_documents_schema_and_generated_arguments(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Include operation details and resolved parameter descriptions safely."""
    schema = _schema(security=[{"oauth": ["scope"]}], with_body=True)
    assert schema.raw_schema is not None
    root = schema.raw_schema
    item = root["paths"]["/items/{item_id}/"]
    operation = item["get"]
    operation["summary"] = "Find items"
    operation["description"] = (
        'Search for """items""" using a \\literal value.\n'
        "Text after the embedded quotes."
    )
    root["components"] = {
        "parameters": {
            "ItemId": {
                "name": "item_id",
                "in": "path",
                "required": True,
                "description": "The requested item.",
                "schema": {"type": "integer"},
            }
        }
    }
    operation["parameters"][0] = {"$ref": "#/components/parameters/ItemId"}
    item["parameters"] = [
        {
            "name": "order_type",
            "in": "query",
            "description": "Inherited order description.",
            "schema": {"type": "string"},
        },
        {
            "name": "scope",
            "in": "query",
            "description": "Inherited filter.",
            "schema": {"type": "string"},
        },
    ]
    operation["parameters"][1]["description"] = "The selected order."
    operation["requestBody"]["description"] = "A JSON request body."

    generated = generate_request_factories(schema=schema)
    package = tmp_path / "factory_documentation_test"
    package.mkdir()
    (package / "__init__.py").write_text("", encoding="utf-8")
    for path, source in generated.files.items():
        target = package / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(source, encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))
    module = importlib.import_module("factory_documentation_test.request_factory.items")
    doc = inspect.getdoc(module.get_item)
    assert doc is not None
    assert "Find items" in doc
    assert 'Search for """items""" using a \\literal value.' in doc
    assert "Text after the embedded quotes." in doc
    assert "GetItem" in doc
    assert "item_id: The requested item." in doc
    assert "order_type: The selected order." in doc
    assert "Inherited order description." not in doc
    assert "scope: Inherited filter." in doc
    assert "auth_character_id:" in doc
    assert "credential_name:" in doc
    assert "request_body: A JSON request body." in doc
    assert "user_data:" in doc
    assert "Success response shapes:" in doc


def test_factory_rejects_non_paginated_page_parameter() -> None:
    """Never silently drop a page parameter not owned by X-Pages."""
    with pytest.raises(RequestFactoryGenerationError, match="GetItem.*page"):
        generate_request_factories(schema=_schema(pagination=False))


def test_factory_includes_required_authorization_and_body(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Keep credential selection and request bodies in the generated request."""
    generated = generate_request_factories(
        schema=_schema(security=[{"oauth": ["scope"]}], with_body=True)
    )
    package = tmp_path / "factory_auth_test"
    package.mkdir()
    (package / "__init__.py").write_text("", encoding="utf-8")
    for path, source in generated.files.items():
        target = package / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(source, encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))
    module = importlib.import_module("factory_auth_test.request_factory.items")

    request = module.get_item(
        item_id=3,
        auth_character_id=8,
        credential_name="pilot",
        request_body="payload",
    )

    assert request.authorization.character_id == 8
    assert request.authorization.credential_name == "pilot"
    assert request.request_body == "payload"
    with pytest.raises(TypeError):
        module.get_item(item_id=3)


def test_factory_rejects_optional_authentication() -> None:
    """Do not silently remove authentication from optional-security operations."""
    with pytest.raises(RequestFactoryGenerationError, match="GetItem.*security"):
        generate_request_factories(schema=_schema(security=[{}, {"oauth": []}]))


@pytest.mark.parametrize(
    "parameter_schema",
    [
        {"type": "string", "nullable": True},
        {"type": ["string", "null"]},
        {"type": "object"},
    ],
)
def test_factory_rejects_unrepresentable_parameters(
    parameter_schema: dict[str, object],
) -> None:
    """Report unsupported parameter forms with their operation and location."""
    with pytest.raises(
        RequestFactoryGenerationError, match="GetItem.*query.*order_type"
    ):
        generate_request_factories(schema=_schema(parameter_schema=parameter_schema))
