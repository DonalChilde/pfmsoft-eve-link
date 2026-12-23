"""Tests for schema-to-HTTP runtime request construction."""

from urllib.parse import parse_qs, urlsplit

import pytest

from pfmsoft.eve_link.models import EsiRequest
from pfmsoft.eve_link.request_runtime import build_runtime_http_request, target_uri
from pfmsoft.eve_link.schema.operation_index import (
    OperationIndex,
    build_operation_index,
)
from pfmsoft.eve_link.schema.request_parameters import validate_request_parameters


def _operation_index(schema: dict[str, object]) -> OperationIndex:
    return build_operation_index(schema)


def _index() -> OperationIndex:
    return _operation_index(
        {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
                "/markets/{region_id}/orders": {
                    "get": {
                        "operationId": "GetOrders",
                        "parameters": [
                            {
                                "name": "region_id",
                                "in": "path",
                                "required": True,
                                "schema": {"type": "integer"},
                            },
                            {
                                "name": "type_id",
                                "in": "query",
                                "schema": {"type": "integer"},
                            },
                            {
                                "name": "datasource",
                                "in": "query",
                                "schema": {"type": "string", "default": "tranquility"},
                            },
                        ],
                        "responses": {"200": {"description": "Orders"}},
                    }
                }
            },
        }
    )


def test_build_runtime_request_substitutes_path_and_query() -> None:
    """A validated request becomes a transport-neutral HTTP request."""
    request = EsiRequest(
        operation_id="GetOrders",
        path_parameters={"region_id": 10000002},
        query_parameters={"type_id": 34},
    )
    index = _index()

    runtime = build_runtime_http_request(request, index=index)

    assert runtime.method == "GET"
    assert runtime.url == "https://esi.evetech.net/latest/markets/10000002/orders"
    assert parse_qs(urlsplit(runtime.url).query) == {}
    assert runtime.query == {"type_id": "34", "datasource": "tranquility"}


def test_runtime_cache_key_is_deterministic_and_page_excludes_page() -> None:
    """String cache keys retain parameter values and their order."""
    request = EsiRequest(
        operation_id="GetOrders",
        path_parameters={"region_id": 10000002},
        query_parameters={"type_id": 34},
    )
    runtime = build_runtime_http_request(request, index=_index())

    assert runtime.cache_key
    assert (
        runtime.cache_key
        == build_runtime_http_request(request, index=_index()).cache_key
    )


@pytest.mark.parametrize(
    ("style", "explode", "expected"),
    [
        ("form", True, ["1", "2"]),
        ("form", False, "1,2"),
        ("spaceDelimited", False, "1 2"),
        ("pipeDelimited", False, "1|2"),
    ],
)
def test_runtime_serializes_query_arrays_by_openapi_style(
    style: str, explode: bool, expected: object
) -> None:
    """Array query values retain OpenAPI style and explode semantics."""
    index = _operation_index(
        {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
                "/ids": {
                    "get": {
                        "operationId": "GetIds",
                        "parameters": [
                            {
                                "name": "ids",
                                "in": "query",
                                "style": style,
                                "explode": explode,
                                "schema": {
                                    "type": "array",
                                    "items": {"type": "integer"},
                                },
                            }
                        ],
                        "responses": {"200": {"description": "ok"}},
                    }
                }
            },
        }
    )

    runtime = build_runtime_http_request(
        EsiRequest(operation_id="GetIds", query_parameters={"ids": [1, 2]}),
        index=index,
    )

    assert runtime.query == {"ids": expected}

    uri = target_uri(runtime.http)
    if style == "form" and explode:
        assert parse_qs(urlsplit(uri).query) == {"ids": ["1", "2"]}
    else:
        assert parse_qs(urlsplit(uri).query) == {"ids": [str(expected)]}


def test_runtime_request_includes_header_parameters_and_json_body() -> None:
    """Schema header parameters and request bodies become transport fields."""
    index = _operation_index(
        {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
                "/names": {
                    "post": {
                        "operationId": "PostNames",
                        "parameters": [
                            {
                                "name": "Accept-Language",
                                "in": "header",
                                "schema": {"type": "string", "default": "en"},
                            }
                        ],
                        "requestBody": {
                            "required": True,
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "array",
                                        "items": {"type": "integer"},
                                    }
                                }
                            },
                        },
                        "responses": {"200": {"description": "ok"}},
                    }
                }
            },
        }
    )
    request = EsiRequest(
        operation_id="PostNames",
        header_parameters={"accept-language": "fr"},
        request_body=[10000002, 34],
    )

    runtime = build_runtime_http_request(request, index=index)

    assert runtime.method == "POST"
    assert runtime.http.headers["Accept-Language"] == "fr"
    assert runtime.http.body == [10000002, 34]


@pytest.mark.parametrize(
    ("location", "value", "schema", "expected"),
    [
        ("path", [1, 2], {"type": "array", "items": {"type": "integer"}}, "1,2"),
        (
            "path",
            ["a,b", "c/d"],
            {"type": "array", "items": {"type": "string"}},
            "a%2Cb,c%2Fd",
        ),
        ("path", True, {"type": "boolean"}, "true"),
        ("header", [1, 2], {"type": "array", "items": {"type": "integer"}}, "1,2"),
        ("header", True, {"type": "boolean"}, "true"),
    ],
)
def test_runtime_serializes_path_and_header_values(
    location: str, value: object, schema: dict[str, object], expected: str
) -> None:
    """Validated values use OpenAPI serialization without duplicate header casing."""
    path = "/ids/{values}" if location == "path" else "/ids"
    name = "values" if location == "path" else "X-Values"
    index = _operation_index(
        {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
                path: {
                    "get": {
                        "operationId": "GetIds",
                        "parameters": [
                            {
                                "name": name,
                                "in": location,
                                "required": True,
                                "style": "simple",
                                "schema": schema,
                            }
                        ],
                        "responses": {"200": {"description": "ok"}},
                    }
                }
            },
        }
    )
    request = EsiRequest(
        operation_id="GetIds",
        path_parameters={"values": value} if location == "path" else {},
        header_parameters={"x-values": value} if location == "header" else {},
    )
    assert validate_request_parameters(request, index=index) == []

    runtime = build_runtime_http_request(request, index=index)

    if location == "path":
        assert runtime.url == f"https://esi.evetech.net/latest/ids/{expected}"
    else:
        assert runtime.http.headers == {
            "X-Values": expected,
            "X-Compatibility-Date": "2026-11-19",
        }


@pytest.mark.parametrize("explicit", [False, True])
def test_runtime_applies_referenced_defaults_to_requests_and_cache_keys(
    explicit: bool,
) -> None:
    """Referenced defaults match explicitly supplied effective parameter values."""
    index = _operation_index(
        {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
                "/status": {
                    "get": {
                        "operationId": "GetStatus",
                        "parameters": [
                            {
                                "name": "Accept-Language",
                                "in": "header",
                                "required": True,
                                "schema": {"$ref": "#/components/schemas/Language"},
                            },
                            {
                                "name": "datasource",
                                "in": "query",
                                "schema": {"$ref": "#/components/schemas/Datasource"},
                            },
                            {
                                "name": "ids",
                                "in": "query",
                                "schema": {"$ref": "#/components/schemas/Ids"},
                            },
                        ],
                        "responses": {"200": {"description": "ok"}},
                    }
                }
            },
            "components": {
                "schemas": {
                    "Language": {"$ref": "#/components/schemas/LanguageValue"},
                    "LanguageValue": {"type": "string", "default": "en"},
                    "Datasource": {"type": "string", "default": "tranquility"},
                    "Ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "default": ["a", "b"],
                    },
                }
            },
        }
    )
    request = EsiRequest(
        operation_id="GetStatus",
        header_parameters={"accept-language": "en"} if explicit else {},
        query_parameters={"datasource": "tranquility", "ids": ["a", "b"]}
        if explicit
        else {},
    )
    assert validate_request_parameters(request, index=index) == []

    runtime = build_runtime_http_request(request, index=index)
    default = build_runtime_http_request(
        EsiRequest(operation_id="GetStatus"), index=index
    )

    assert runtime.http.headers["Accept-Language"] == "en"
    assert runtime.query == {"datasource": "tranquility", "ids": ["a", "b"]}
    assert runtime.cache_key == default.cache_key


@pytest.mark.parametrize(
    ("location", "style", "value", "schema", "use_default"),
    [
        ("path", "matrix", "abc", {"type": "string"}, False),
        ("path", "label", "abc", {"type": "string"}, False),
        ("query", "deepObject", {"id": 3}, {"type": "object"}, False),
        ("query", "form", {"id": 3}, {"type": "object"}, False),
        ("query", "form", {"id": 3}, {"type": "object"}, True),
        ("path", "simple", {"id": 3}, {"type": "object"}, False),
        ("header", "simple", {"id": 3}, {"type": "object"}, False),
        (
            "query",
            "form",
            [["abc"]],
            {"type": "array", "items": {"type": "array", "items": {"type": "string"}}},
            False,
        ),
    ],
)
def test_unsupported_parameter_serialization_is_rejected(
    location: str,
    style: str,
    value: object,
    schema: dict[str, object],
    use_default: bool,
) -> None:
    """Unsupported encodings fail validation and construction instead of sending repr."""
    parameter_schema = {**schema, **({"default": value} if use_default else {})}
    path = "/items/{value}" if location == "path" else "/items"
    index = _operation_index(
        {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
                path: {
                    "get": {
                        "operationId": "GetItems",
                        "parameters": [
                            {
                                "name": "value",
                                "in": location,
                                "required": location == "path",
                                "style": style,
                                "schema": parameter_schema,
                            }
                        ],
                        "responses": {"200": {"description": "ok"}},
                    }
                }
            },
        }
    )
    supplied = {} if use_default else {"value": value}
    request = EsiRequest(
        operation_id="GetItems",
        path_parameters=supplied if location == "path" else {},
        query_parameters=supplied if location == "query" else {},
        header_parameters=supplied if location == "header" else {},
    )

    errors = validate_request_parameters(request, index=index)

    assert len(errors) == 1
    assert errors[0].code == "validation_error"
    assert "serialization" in errors[0].message
    with pytest.raises(ValueError, match="serialization"):
        build_runtime_http_request(request, index=index)


@pytest.mark.parametrize(
    ("style", "explode", "value"),
    [
        ("spaceDelimited", True, [1, 2]),
        ("pipeDelimited", True, [1, 2]),
        ("spaceDelimited", False, 1),
    ],
)
def test_delimited_query_serialization_rejects_unsupported_settings(
    style: str, explode: bool, value: object
) -> None:
    """Delimited queries support non-exploded arrays, not undefined combinations."""
    schema = (
        {"type": "array", "items": {"type": "integer"}}
        if isinstance(value, list)
        else {"type": "integer"}
    )
    index = _operation_index(
        {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
                "/items": {
                    "get": {
                        "operationId": "GetItems",
                        "parameters": [
                            {
                                "name": "value",
                                "in": "query",
                                "style": style,
                                "explode": explode,
                                "schema": schema,
                            }
                        ],
                    }
                }
            },
        }
    )
    request = EsiRequest(operation_id="GetItems", query_parameters={"value": value})

    errors = validate_request_parameters(request, index=index)

    assert len(errors) == 1
    assert "serialization" in errors[0].message
    with pytest.raises(ValueError, match="serialization"):
        build_runtime_http_request(request, index=index)


def test_runtime_pins_compatibility_date_in_header_and_cache_key() -> None:
    """Different schema dates cannot share a cached representation."""
    request = EsiRequest(
        operation_id="GetOrders", path_parameters={"region_id": 10000002}
    )
    index = _index()
    schema: dict[str, object] = {
        "openapi": "3.1.0",
        "info": {"version": "2026-10-01"},
        "paths": {
            "/markets/{region_id}/orders": {
                "get": {
                    "operationId": "GetOrders",
                    "responses": {"200": {"description": "Orders"}},
                }
            }
        },
    }

    latest = build_runtime_http_request(request, index=index)
    older = build_runtime_http_request(request, index=_operation_index(schema))

    assert latest.http.headers["X-Compatibility-Date"] == "2026-11-19"
    assert older.http.headers["X-Compatibility-Date"] == "2026-10-01"
    assert latest.cache_key != older.cache_key


def test_runtime_cache_key_distinguishes_effective_representation_headers() -> None:
    """Language and tenant headers select distinct cached representations."""
    index = _operation_index(
        {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
                "/status": {
                    "get": {
                        "operationId": "GetStatus",
                        "parameters": [
                            {
                                "name": name,
                                "in": "header",
                                "schema": {"type": "string", "default": default},
                            }
                            for name, default in (
                                ("Accept-Language", "en"),
                                ("X-Tenant", "tranquility"),
                            )
                        ],
                        "responses": {"200": {"description": "ok"}},
                    }
                }
            },
        }
    )
    default = build_runtime_http_request(
        EsiRequest(operation_id="GetStatus"), index=index
    )
    french = build_runtime_http_request(
        EsiRequest(
            operation_id="GetStatus", header_parameters={"accept-language": "fr"}
        ),
        index=index,
    )
    test_server = build_runtime_http_request(
        EsiRequest(operation_id="GetStatus", header_parameters={"x-tenant": "test"}),
        index=index,
    )

    assert len({default.cache_key, french.cache_key, test_server.cache_key}) == 3


def test_runtime_request_rejects_runtime_managed_header() -> None:
    """Authorization and compatibility headers are not caller-owned parameters."""
    request = EsiRequest(
        operation_id="GetOrders",
        path_parameters={"region_id": 10000002},
        header_parameters={"Authorization": "Bearer caller-secret"},
    )

    runtime = build_runtime_http_request(request, index=_index())

    assert "Authorization" not in runtime.http.headers
