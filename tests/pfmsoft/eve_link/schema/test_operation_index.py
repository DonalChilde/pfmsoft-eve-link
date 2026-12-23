"""Tests for the rewrite's schema operation identity index."""

from collections.abc import MutableMapping
from datetime import timedelta
from typing import cast

import pytest

from pfmsoft.eve_link.schema.operation_index import (
    OperationIdentity,
    OperationIndex,
    RateLimitMetadata,
    SchemaIndexError,
    build_operation_index,
)


def test_index_extracts_schema_rate_limit_metadata() -> None:
    """Known groups and limits are pinned separately from unannotated routes."""
    schema: dict[str, object] = {
        "openapi": "3.1.0",
        "info": {"version": "2026-07-21"},
        "paths": {
            "/limited/": {
                "get": {
                    "operationId": "GetLimited",
                    "x-rate-limit": {
                        "group": "char-access",
                        "max-tokens": 600,
                        "window-size": "15m",
                    },
                }
            },
            "/unlimited/": {"get": {"operationId": "GetUnknown"}},
        },
    }

    index = build_operation_index(schema)
    schema["paths"] = {}
    assert index.operations["GetLimited"].rate_limit == RateLimitMetadata(
        group="char-access", max_tokens=600, window_size="15m"
    )
    metadata = index.operations["GetLimited"].rate_limit
    assert metadata is not None
    assert metadata.window_duration == timedelta(minutes=15)
    assert index.operations["GetUnknown"].rate_limit is None


@pytest.mark.parametrize(
    ("window", "expected"),
    [
        ("15m", timedelta(minutes=15)),
        ("2h", timedelta(hours=2)),
        ("0" * 5000 + "1m", timedelta(minutes=1)),
    ],
)
def test_schema_rate_limit_window_is_available_as_duration(
    window: str, expected: timedelta
) -> None:
    """Documented minute and hour windows retain their original meaning."""
    metadata = RateLimitMetadata(group="market", max_tokens=600, window_size=window)
    assert metadata.window_duration == expected


@pytest.mark.parametrize(
    "window",
    ["0m", "-1m", "1.5h", "1s", " 15m", "15M", "9999999999999h", "9" * 5000 + "h"],
)
def test_unsupported_schema_rate_limit_window_fails_on_interpretation(
    window: str,
) -> None:
    """Unknown and unrepresentable windows cannot become invented limits."""
    metadata = RateLimitMetadata(group="market", max_tokens=600, window_size=window)
    with pytest.raises(SchemaIndexError, match="window"):
        _ = metadata.window_duration


@pytest.mark.parametrize(
    "metadata",
    [
        None,
        [],
        {},
        {"group": "", "max-tokens": 600, "window-size": "15m"},
        {"group": "market", "max-tokens": 0, "window-size": "15m"},
        {"group": "market", "max-tokens": True, "window-size": "15m"},
        {"group": "market", "max-tokens": 600, "window-size": ""},
    ],
)
def test_index_rejects_malformed_rate_limit_metadata(metadata: object) -> None:
    """Invalid or incomplete declared limits cannot become an unknown bucket."""
    schema: dict[str, object] = {
        "openapi": "3.1.0",
        "info": {"version": "2026-07-21"},
        "paths": {
            "/limited/": {
                "get": {"operationId": "GetLimited", "x-rate-limit": metadata}
            }
        },
    }
    with pytest.raises(SchemaIndexError, match="rate-limit"):
        build_operation_index(schema)


def test_index_rejects_unresolved_request_body_reference() -> None:
    """A broken request-body reference cannot become an unvalidated body."""
    schema: dict[str, object] = {
        "openapi": "3.1.0",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/mail/": {
                "post": {
                    "operationId": "PostMail",
                    "requestBody": {"$ref": "#/components/requestBodies/Missing"},
                    "responses": {"200": {"description": "ok"}},
                }
            }
        },
    }

    with pytest.raises(SchemaIndexError, match="request body"):
        build_operation_index(schema)


def _schema() -> dict[str, object]:
    return {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/status/": {
                "parameters": [],
                "get": {"operationId": "GetStatus", "responses": {}},
            },
            "/characters/{character_id}/notes/": {
                "post": {
                    "operationId": "PostNotes",
                    "requestBody": {"$ref": "#/components/requestBodies/Notes"},
                }
            },
        },
        "components": {
            "requestBodies": {
                "Notes": {
                    "content": {"application/json": {"schema": {"type": "string"}}}
                }
            }
        },
    }


def test_index_pins_operation_identity_and_schema_date() -> None:
    """Look up methods and paths without retaining mutable source data."""
    schema = _schema()
    index = build_operation_index(schema)
    schema["paths"] = {}
    schema["info"] = {"version": "2020-01-01"}

    assert index.compatibility_date == "2026-11-19"
    assert index.operations["GetStatus"] == OperationIdentity(
        operation_id="GetStatus", method="GET", path="/status/"
    )
    assert index.operations["PostNotes"] == OperationIdentity(
        operation_id="PostNotes",
        method="POST",
        path="/characters/{character_id}/notes/",
        request_body_schema={"type": "string"},
    )
    assert index.operations.get("missing") is None
    mutable_operations = cast(MutableMapping[str, OperationIdentity], index.operations)
    with pytest.raises(TypeError):
        mutable_operations["other"] = index.operations["GetStatus"]


def test_index_detects_x_pages_from_referenced_response() -> None:
    """Pagination detection follows response references and HTTP header casing."""
    schema: dict[str, object] = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items": {
                "get": {
                    "operationId": "GetItems",
                    "responses": {"200": {"$ref": "#/components/responses/Items"}},
                }
            },
            "/other": {"get": {"operationId": "GetOther", "responses": {}}},
        },
        "components": {
            "responses": {
                "Items": {
                    "headers": {"x-PAGES": {"$ref": "#/components/headers/PageCount"}}
                }
            },
            "headers": {"PageCount": {"schema": {"type": "integer"}}},
        },
    }

    index = build_operation_index(schema)
    schema["components"] = {}

    assert index.operations["GetItems"].pagination == "x-pages"
    assert index.operations["GetOther"].pagination == "undetermined"


def test_index_identifies_explicit_cursor_pagination() -> None:
    """Positive x-pagination metadata is retained for explicit rejection."""
    schema: dict[str, object] = {
        "openapi": "3.1.0",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items/": {
                "get": {
                    "operationId": "GetItems",
                    "x-pagination": "cursor",
                    "responses": {"200": {"description": "ok"}},
                }
            }
        },
    }

    assert build_operation_index(schema).operations["GetItems"].pagination == "cursor"


def test_index_identifies_from_id_parameter_pagination() -> None:
    """A documented from_id query parameter identifies a single-page contract."""
    schema: dict[str, object] = {
        "openapi": "3.1.0",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/transactions/": {
                "get": {
                    "operationId": "GetTransactions",
                    "parameters": [
                        {
                            "name": "from_id",
                            "in": "query",
                            "schema": {"type": "integer"},
                        }
                    ],
                    "responses": {"200": {"description": "ok"}},
                }
            }
        },
    }

    assert (
        build_operation_index(schema).operations["GetTransactions"].pagination
        == "from-id"
    )


def test_index_rejects_unknown_explicit_pagination() -> None:
    """Unknown positive pagination metadata cannot be treated as unpaged."""
    schema: dict[str, object] = {
        "openapi": "3.1.0",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items/": {
                "get": {
                    "operationId": "GetItems",
                    "x-pagination": "unknown",
                    "responses": {"200": {"description": "ok"}},
                }
            }
        },
    }

    with pytest.raises(SchemaIndexError, match="pagination"):
        build_operation_index(schema)


def test_index_does_not_infer_pagination_from_query_names_or_error_headers() -> None:
    """Unrecognized metadata is not evidence that an operation is unpaginated."""
    schema: dict[str, object] = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items": {
                "get": {
                    "operationId": "GetItems",
                    "parameters": [
                        {"name": name, "in": "query", "schema": {"type": "string"}}
                        for name in ("before", "after")
                    ],
                    "responses": {
                        "200": {"headers": {}},
                        "400": {"headers": {"X-Pages": {}}},
                    },
                }
            }
        },
    }

    assert build_operation_index(schema).operations["GetItems"].pagination == (
        "undetermined"
    )


@pytest.mark.parametrize(
    "response",
    [
        {"$ref": "#/components/responses/Missing"},
        {"headers": []},
        {"headers": {"X-Pages": 123}},
        {"headers": {"X-Pages": {}, "x-pages": {}}},
    ],
)
def test_index_rejects_malformed_pagination_response_metadata(
    response: dict[str, object],
) -> None:
    """Malformed response references or header metadata are never silently ignored."""
    schema: dict[str, object] = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items": {
                "get": {"operationId": "GetItems", "responses": {"200": response}}
            }
        },
    }

    with pytest.raises(SchemaIndexError):
        build_operation_index(schema)


@pytest.mark.parametrize(
    "schema",
    [
        {"info": {"version": "2026-11-19"}, "paths": {}},
        {"openapi": "2.0.0", "info": {"version": "2026-11-19"}, "paths": {}},
        {"openapi": "3.0.3", "info": {"version": "2026-02-30"}, "paths": {}},
        {"openapi": "3.0.3", "info": {"version": "20261119"}, "paths": {}},
        {"openapi": "3.0.3", "info": {"version": "2026-11-19"}, "paths": []},
        {
            "openapi": "3.0.3",
            "info": {"version": "2026-11-19"},
            "paths": {"status": {"get": {"operationId": "GetStatus"}}},
        },
        {
            "openapi": "3.0.3",
            "info": {"version": "2026-11-19"},
            "paths": {"/status/": {"get": {}}},
        },
        {
            "openapi": "3.0.3",
            "info": {"version": "2026-11-19"},
            "paths": {"/status/": {"get": {"operationId": ""}}},
        },
        {
            "openapi": "3.0.3",
            "info": {"version": "2026-11-19"},
            "paths": {
                "/status/": {
                    "get": {"operationId": "same"},
                    "post": {"operationId": "same"},
                }
            },
        },
        {
            "openapi": "3.0.3",
            "info": {"version": "2026-11-19"},
            "paths": {"/status/": {"GET": {"operationId": "GetStatus"}}},
        },
    ],
)
def test_index_rejects_invalid_or_unresolved_identity_metadata(
    schema: dict[str, object],
) -> None:
    """Invalid or unresolved operation metadata must not become an incomplete index."""
    with pytest.raises(SchemaIndexError):
        build_operation_index(schema)


def test_empty_paths_form_a_valid_empty_index() -> None:
    """An explicitly empty OpenAPI paths object has no operations."""
    index = build_operation_index(
        {"openapi": "3.0.3", "info": {"version": "2026-11-19"}, "paths": {}}
    )
    assert not index.operations


def test_index_detaches_from_caller_supplied_operation_mapping() -> None:
    """Direct construction cannot leave a mutable alias into an index."""
    operations = {
        "GetStatus": OperationIdentity(
            operation_id="GetStatus", method="GET", path="/status/"
        )
    }
    index = OperationIndex(
        compatibility_date="2026-11-19", operations=operations, schema_document={}
    )

    operations.clear()

    assert "GetStatus" in index.operations


def test_index_handles_openapi_extensions_and_trace_method() -> None:
    """OpenAPI extensions are ignored without being mistaken for operations."""
    index = build_operation_index(
        {
            "openapi": "3.0.3",
            "info": {"version": "2026-11-19"},
            "paths": {
                "x-metadata": "extension",
                "/status/": {
                    "x-metadata": "extension",
                    "trace": {"operationId": "TraceStatus"},
                },
            },
        }
    )
    assert index.operations["TraceStatus"].method == "TRACE"


def test_index_resolves_path_item_reference() -> None:
    """Path-item references contribute operations at the submitted path."""
    schema: dict[str, object] = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {"/status/": {"$ref": "#/components/pathItems/Status"}},
        "components": {"pathItems": {"Status": {"get": {"operationId": "GetStatus"}}}},
    }

    index = build_operation_index(schema)
    schema["components"] = {}

    assert index.operations["GetStatus"] == OperationIdentity(
        operation_id="GetStatus", method="GET", path="/status/"
    )


@pytest.mark.parametrize(
    "path_item",
    [
        {"$ref": "#/components/pathItems/Missing"},
        {"$ref": "https://example.invalid/schema.json"},
        {"$ref": "#/components/pathItems/Status", "post": {"operationId": "Extra"}},
        {"$ref": "#/paths/~1status~1"},
    ],
)
def test_index_rejects_unresolvable_path_item_references(
    path_item: dict[str, object],
) -> None:
    """Unsupported, missing, ambiguous, and cyclic path references fail explicitly."""
    schema: dict[str, object] = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {"/status/": path_item},
        "components": {"pathItems": {"Status": {"get": {"operationId": "GetStatus"}}}},
    }
    with pytest.raises(SchemaIndexError):
        build_operation_index(schema)
