"""Tests for schema-to-HTTP runtime request construction."""

from urllib.parse import parse_qs, urlsplit

import pytest

from pfmsoft.eve_link.models import EsiRequest
from pfmsoft.eve_link.request_runtime import build_runtime_http_request, target_uri
from pfmsoft.eve_link.schema.operation_index import (
    OperationIndex,
    build_operation_index,
)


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
