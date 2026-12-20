"""Tests for rewrite request parameter-map validation."""

from typing import cast

import msgspec
import pytest

from pfmsoft.eve_link.models import EsiRequest
from pfmsoft.eve_link.request_decoding import DecodedRequest, decode_request_record
from pfmsoft.eve_link.schema.operation_index import (
    OperationIndex,
    build_operation_index,
)
from pfmsoft.eve_link.schema.parameter_validation import ParameterSchemaError
from pfmsoft.eve_link.schema.request_parameters import validate_request_parameters


def _index(*, language_default: object = "en") -> OperationIndex:
    language: dict[str, object] = {
        "type": "string",
        "enum": ["en", "fr"],
    }
    if language_default is not msgspec.UNSET:
        language["default"] = language_default
    schema: dict[str, object] = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items/{item_id}": {
                "get": {
                    "operationId": "GetItems",
                    "parameters": [
                        {
                            "name": "item_id",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "integer"},
                        },
                        {
                            "name": "active",
                            "in": "query",
                            "required": True,
                            "schema": {"type": "boolean"},
                        },
                        {
                            "name": "ids",
                            "in": "query",
                            "schema": {
                                "type": "array",
                                "items": {"type": "integer"},
                            },
                        },
                        {"$ref": "#/components/parameters/Language"},
                        {
                            "name": "X-Tenant",
                            "in": "header",
                            "schema": {
                                "type": "string",
                                "enum": ["tranquility", "singularity"],
                                "default": "tranquility",
                            },
                        },
                        {
                            "name": "Authorization",
                            "in": "header",
                            "required": True,
                            "schema": {"type": "string"},
                        },
                    ],
                }
            }
        },
        "components": {
            "parameters": {
                "Language": {
                    "name": "Accept-Language",
                    "in": "header",
                    "required": True,
                    "schema": {"$ref": "#/components/schemas/Language"},
                }
            },
            "schemas": {"Language": language},
        },
    }
    return build_operation_index(schema)


def test_decoded_request_parameters_use_schema_and_preserve_input() -> None:
    """Validate path, boolean and array queries, and a referenced header."""
    decoded = decode_request_record(
        b'{"operation_id":"GetItems","path_parameters":{"item_id":42},'
        b'"query_parameters":{"active":true,"ids":[1,2]},'
        b'"header_parameters":{"accept-language":"fr"}}'
    )
    assert isinstance(decoded, DecodedRequest)

    assert validate_request_parameters(decoded.request, index=_index()) == []
    assert decoded.submitted["header_parameters"] == {"accept-language": "fr"}


def test_schema_header_default_satisfies_required_without_mutating_request() -> None:
    """A missing runtime-defaulted header is validated without changing input."""
    request = EsiRequest(
        operation_id="GetItems",
        path_parameters={"item_id": 42},
        query_parameters={"active": False},
    )

    assert validate_request_parameters(request, index=_index()) == []
    assert request.header_parameters is msgspec.UNSET


def test_invalid_default_is_schema_failure_not_a_success() -> None:
    """Invalid selected-schema defaults cannot pass as a valid request."""
    request = EsiRequest(
        operation_id="GetItems",
        path_parameters={"item_id": 42},
        query_parameters={"active": True},
    )
    with pytest.raises(ParameterSchemaError, match="default"):
        validate_request_parameters(request, index=_index(language_default="bad"))


def test_unknown_missing_and_invalid_parameters_return_structured_errors() -> None:
    """Bad inputs fail without exposing caller-supplied names or values."""
    request = EsiRequest(
        operation_id="GetItems",
        path_parameters={"item_id": "secret-value", "secret-name": 1},
        query_parameters={"ids": [1, False]},
        header_parameters={"Accept-Language": "xx"},
    )

    errors = validate_request_parameters(request, index=_index())

    assert len(errors) == 5
    assert all(error.code == "validation_error" for error in errors)
    assert any("Unknown path" in error.message for error in errors)
    assert any("Missing required query" in error.message for error in errors)
    assert all("secret" not in error.message for error in errors)


def test_unknown_operation_is_not_treated_as_valid() -> None:
    """The selected schema must contain the requested operation."""
    errors = validate_request_parameters(
        EsiRequest(operation_id="secret-operation"), index=_index()
    )

    assert len(errors) == 1
    assert errors[0].code == "validation_error"
    assert "secret-operation" not in errors[0].message


def test_invalid_programmatic_operation_identifier_is_rejected() -> None:
    """Direct model construction cannot pass a non-string operation identifier."""
    request = EsiRequest(operation_id=cast(str, ["secret"]))

    errors = validate_request_parameters(request, index=_index())

    assert len(errors) == 1
    assert errors[0].message == "Invalid operation identifier"


def test_missing_header_without_default_and_unknown_parameters_are_rejected() -> None:
    """Missing required headers and unknown names are not silently accepted."""
    request = EsiRequest(
        operation_id="GetItems",
        path_parameters={"ITEM_ID": 1},
        query_parameters={"active": True, "extra": 1},
        header_parameters={"extra": "value"},
    )

    errors = validate_request_parameters(
        request, index=_index(language_default=msgspec.UNSET)
    )

    assert [error.message for error in errors] == [
        "Unknown path parameter",
        "Missing required path parameter",
        "Unknown query parameter",
        "Unknown header parameter",
        "Missing required header parameter",
    ]


@pytest.mark.parametrize(
    "headers",
    [
        {"Authorization": "secret"},
        {"accept-language": "en", "ACCEPT-LANGUAGE": "fr"},
        {"user-agent": "secret"},
        {"x-compatibility-date": "2026-11-19"},
        {"if-none-match": "tag"},
        {"If-Modified-Since": "date"},
    ],
)
def test_direct_requests_reject_runtime_owned_and_ambiguous_headers(
    headers: dict[str, object],
) -> None:
    """Programmatic requests cannot bypass decoder header policy."""
    request = EsiRequest(
        operation_id="GetItems",
        path_parameters={"item_id": 1},
        query_parameters={"active": True},
        header_parameters=headers,
    )

    errors = validate_request_parameters(request, index=_index())

    assert errors
    assert all("secret" not in error.message for error in errors)


@pytest.mark.parametrize("invalid", [None, {1: "value"}])
def test_invalid_programmatic_parameter_map_is_rejected(invalid: object) -> None:
    """A direct model constructor cannot silently replace an invalid map."""
    request = EsiRequest(
        operation_id="GetItems",
        path_parameters=cast(dict[str, object], invalid),
        query_parameters={"active": True},
    )
    errors = validate_request_parameters(request, index=_index())

    assert errors
    assert all(error.code == "validation_error" for error in errors)


def test_unsupported_supplied_parameter_schema_raises() -> None:
    """Unsupported schema constraints are never reported as a successful validation."""
    schema: dict[str, object] = {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items": {
                "get": {
                    "operationId": "GetItems",
                    "parameters": [
                        {
                            "name": "search",
                            "in": "query",
                            "schema": {"type": "string", "pattern": "^a"},
                        }
                    ],
                }
            }
        },
    }
    index = build_operation_index(schema)
    request = EsiRequest(operation_id="GetItems", query_parameters={"search": "abc"})

    with pytest.raises(ParameterSchemaError):
        validate_request_parameters(request, index=index)


def _pagination_index(
    *,
    response_headers: dict[str, object],
    page_schema: dict[str, object] | None = None,
    include_page: bool = True,
    page_style: str = "form",
    openapi: str = "3.0.3",
) -> OperationIndex:
    parameters: list[dict[str, object]] = []
    if include_page:
        parameters.append(
            {
                "name": "page",
                "in": "query",
                "required": True,
                "style": page_style,
                "schema": (
                    page_schema
                    if page_schema is not None
                    else {"type": "integer", "minimum": 1}
                ),
            }
        )
    schema: dict[str, object] = {
        "openapi": openapi,
        "info": {"version": "2026-11-19"},
        "paths": {
            "/items": {
                "get": {
                    "operationId": "GetItems",
                    "parameters": parameters,
                    "responses": {"200": {"headers": response_headers}},
                }
            }
        },
    }
    return build_operation_index(schema)


def test_x_pages_parameter_is_runtime_managed() -> None:
    """A required page is supplied internally, never by the logical request."""
    index = _pagination_index(response_headers={"X-Pages": {"schema": {}}})

    assert (
        validate_request_parameters(EsiRequest(operation_id="GetItems"), index=index)
        == []
    )
    errors = validate_request_parameters(
        EsiRequest(operation_id="GetItems", query_parameters={"page": "secret"}),
        index=index,
    )
    assert len(errors) == 1
    assert errors[0].message == "Page parameter is managed by the runtime"


def test_unknown_pagination_does_not_make_page_runtime_managed() -> None:
    """A page query parameter alone does not establish an X-Pages contract."""
    index = _pagination_index(response_headers={})

    missing = validate_request_parameters(
        EsiRequest(operation_id="GetItems"), index=index
    )
    supplied = validate_request_parameters(
        EsiRequest(operation_id="GetItems", query_parameters={"page": 2}), index=index
    )

    assert [error.message for error in missing] == ["Missing required query parameter"]
    assert supplied == []


@pytest.mark.parametrize(
    "page_schema,include_page",
    [
        ({"type": "integer", "minimum": 2}, True),
        ({"type": "string"}, True),
        ({"type": "integer", "multipleOf": 2}, True),
        (None, False),
    ],
)
def test_invalid_x_pages_contract_fails_explicitly(
    page_schema: dict[str, object] | None, include_page: bool
) -> None:
    """The selected schema must support an internally generated first page."""
    index = _pagination_index(
        response_headers={"X-Pages": {}},
        page_schema=page_schema,
        include_page=include_page,
    )

    with pytest.raises(ParameterSchemaError):
        validate_request_parameters(EsiRequest(operation_id="GetItems"), index=index)


def test_unsupported_page_serialization_fails_explicitly() -> None:
    """The runtime cannot schedule pages using an unsupported query style."""
    index = _pagination_index(
        response_headers={"X-Pages": {}}, page_style="spaceDelimited"
    )

    with pytest.raises(ParameterSchemaError, match="page parameter"):
        validate_request_parameters(EsiRequest(operation_id="GetItems"), index=index)


def test_x_pages_supports_openapi_31() -> None:
    """The internally generated first page validates against OpenAPI 3.1."""
    index = _pagination_index(response_headers={"X-Pages": {}}, openapi="3.1.0")

    assert (
        validate_request_parameters(EsiRequest(operation_id="GetItems"), index=index)
        == []
    )


def test_cursor_rejects_after_and_before_together() -> None:
    """Cursor requests retain caller-owned paging and reject conflicting directions."""
    index = build_operation_index(
        {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
                "/items": {
                    "get": {
                        "operationId": "GetItems",
                        "x-pagination": "cursor",
                        "parameters": [
                            {
                                "name": name,
                                "in": "query",
                                "schema": {"type": "string"},
                            }
                            for name in ("after", "before")
                        ],
                        "responses": {"200": {"description": "ok"}},
                    }
                }
            },
        }
    )

    valid = validate_request_parameters(
        EsiRequest(operation_id="GetItems", query_parameters={"after": "next"}),
        index=index,
    )
    invalid = validate_request_parameters(
        EsiRequest(
            operation_id="GetItems",
            query_parameters={"after": "next", "before": "previous"},
        ),
        index=index,
    )

    assert valid == []
    assert [error.message for error in invalid] == [
        "Cursor parameters after and before are mutually exclusive"
    ]


def _body_index(
    *,
    required: bool,
    schema: dict[str, object],
) -> OperationIndex:
    return build_operation_index(
        {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
                "/names": {
                    "post": {
                        "operationId": "PostNames",
                        "requestBody": {
                            "required": required,
                            "content": {
                                "application/json": {
                                    "schema": schema,
                                }
                            },
                        },
                        "responses": {"200": {"description": "ok"}},
                    }
                }
            },
        }
    )


def test_required_json_body_must_be_supplied() -> None:
    """A required request body is missing until request_body is present."""
    index = _body_index(
        required=True, schema={"type": "array", "items": {"type": "integer"}}
    )

    errors = validate_request_parameters(
        EsiRequest(operation_id="PostNames"),
        index=index,
    )

    assert [error.message for error in errors] == ["Missing required request body"]


def test_optional_json_body_allows_omitted_or_null() -> None:
    """Omitted and null bodies are valid for an optional request body."""
    index = _body_index(required=False, schema={"type": "object"})

    assert (
        validate_request_parameters(
            EsiRequest(operation_id="PostNames"),
            index=index,
        )
        == []
    )
    assert (
        validate_request_parameters(
            EsiRequest(operation_id="PostNames", request_body=None),
            index=index,
        )
        == []
    )


@pytest.mark.parametrize("body", [None, {}, "unexpected"])
def test_json_body_is_rejected_when_operation_has_no_request_body(
    body: object,
) -> None:
    """A supplied body is invalid when the operation declares none."""
    index = build_operation_index(
        {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
                "/status": {
                    "get": {
                        "operationId": "GetStatus",
                        "responses": {"200": {"description": "ok"}},
                    }
                }
            },
        }
    )

    errors = validate_request_parameters(
        EsiRequest(operation_id="GetStatus", request_body=body),
        index=index,
    )

    assert [error.message for error in errors] == [
        "Operation does not define a request body"
    ]


@pytest.mark.parametrize(
    ("body", "message"),
    [
        ([1, False], "Invalid request body"),
        ("names", "Invalid request body"),
    ],
)
def test_json_body_schema_is_validated(body: object, message: str) -> None:
    """Array and primitive bodies follow the operation requestBody schema."""
    index = _body_index(
        required=True, schema={"type": "array", "items": {"type": "integer"}}
    )

    errors = validate_request_parameters(
        EsiRequest(operation_id="PostNames", request_body=body),
        index=index,
    )

    assert [error.message for error in errors] == [message]


@pytest.mark.parametrize(
    ("body", "message"),
    [
        ({}, "Invalid request body"),
        ({"quantity": "4"}, "Invalid request body"),
        ({"quantity": 4, "unexpected": True}, "Invalid request body"),
        ({"quantity": 4, "details": {"count": 0}}, "Invalid request body"),
    ],
)
def test_json_object_body_validates_nested_properties(
    body: object, message: str
) -> None:
    """Object request bodies enforce required, typed, nested, and extra fields."""
    index = _body_index(
        required=True,
        schema={
            "type": "object",
            "required": ["quantity"],
            "additionalProperties": False,
            "properties": {
                "quantity": {"type": "integer", "minimum": 1},
                "details": {
                    "type": "object",
                    "required": ["count"],
                    "properties": {"count": {"type": "integer", "minimum": 1}},
                },
            },
        },
    )

    errors = validate_request_parameters(
        EsiRequest(operation_id="PostNames", request_body=body),
        index=index,
    )

    assert [error.message for error in errors] == [message]


def test_json_object_body_accepts_valid_nested_values() -> None:
    """Valid nested object bodies remain accepted."""
    index = _body_index(
        required=True,
        schema={
            "type": "object",
            "required": ["quantity"],
            "properties": {
                "quantity": {"type": "integer", "minimum": 1},
                "details": {
                    "type": "object",
                    "properties": {"count": {"type": "integer"}},
                },
            },
        },
    )

    errors = validate_request_parameters(
        EsiRequest(
            operation_id="PostNames",
            request_body={"quantity": 2, "details": {"count": 4}},
        ),
        index=index,
    )

    assert errors == []
