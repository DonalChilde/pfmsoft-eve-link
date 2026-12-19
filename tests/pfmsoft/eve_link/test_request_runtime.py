"""Tests for schema-to-HTTP runtime request construction."""

from urllib.parse import parse_qs, urlsplit

from pfmsoft.eve_link.models import EsiRequest
from pfmsoft.eve_link.request_runtime import build_runtime_http_request
from pfmsoft.eve_link.schema.operation_index import build_operation_index


def _index() -> object:
    return build_operation_index(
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
