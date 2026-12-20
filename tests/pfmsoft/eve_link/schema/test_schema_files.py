"""Tests for schema file loaders and shape detection helpers."""

import json
from pathlib import Path
from typing import cast

import pytest
from whenever import Instant

from pfmsoft.eve_link.schema.helpers.schema_check import (
    is_esi_schema_td,
    is_open_api_schema,
    is_raw_schema,
    is_timestamped_schema,
)
from pfmsoft.eve_link.schema.helpers.schema_files import (
    default_file_name_for_cached_schema,
    load_esi_schema,
    load_esi_schema_from_file,
)


def _raw_openapi_schema() -> dict[str, object]:
    """Build a minimal raw OpenAPI schema with an internal ref."""
    return {
        "openapi": "3.0.0",
        "info": {"version": "2026-06-09", "title": "test-schema"},
        "servers": [{"url": "https://esi.evetech.net"}],
        "paths": {
            "/status/": {
                "get": {
                    "operationId": "GetStatus",
                    "responses": {
                        "200": {
                            "description": "ok",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/Status"}
                                }
                            },
                        }
                    },
                }
            }
        },
        "components": {
            "schemas": {
                "Status": {
                    "type": "object",
                    "properties": {"status": {"type": "string"}},
                }
            }
        },
    }


def _dereferenced_openapi_schema() -> dict[str, object]:
    """Build a minimal dereferenced OpenAPI schema."""
    schema = _raw_openapi_schema()
    paths = cast(dict[str, object], schema["paths"])
    status = cast(dict[str, object], paths["/status/"])
    operation = cast(dict[str, object], status["get"])
    responses = cast(dict[str, object], operation["responses"])
    response = cast(dict[str, object], responses["200"])
    content = cast(dict[str, object], response["content"])
    json_content = cast(dict[str, object], content["application/json"])
    json_content["schema"] = {
        "type": "object",
        "properties": {"status": {"type": "string"}},
    }
    return schema


def test_schema_shape_helpers_identify_supported_payloads() -> None:
    """Recognize raw OpenAPI, EsiSchemaTD, and timestamped-schema shapes."""
    raw = _raw_openapi_schema()

    assert is_open_api_schema(raw) is True
    assert is_raw_schema(raw) is True
    assert is_esi_schema_td({"dereferenced_schema": {}, "timestamp": None}) is True
    assert (
        is_esi_schema_td(
            {
                "raw_schema": {},
                "dereferenced_schema": {},
                "timestamp": None,
            }
        )
        is True
    )
    assert is_timestamped_schema({"schema": {}, "timestamp": 1}) is True


def test_schema_shape_helpers_reject_non_matching_shapes() -> None:
    """Return false when required top-level keys are missing."""
    incomplete: dict[str, object] = {"openapi": "3.0.0", "info": {}, "paths": {}}

    assert is_open_api_schema(incomplete) is False
    assert is_raw_schema(_dereferenced_openapi_schema()) is False
    assert is_esi_schema_td({"schema": {}, "timestamp": 1}) is False
    assert is_timestamped_schema({"dereferenced_schema": {}, "timestamp": 1}) is False


def test_load_esi_schema_dereferences_raw_openapi_and_applies_timestamp() -> None:
    """Load raw OpenAPI payloads through the dereferencing path."""
    instant = Instant("2026-07-15T12:00:00Z")

    schema = load_esi_schema(_raw_openapi_schema(), timestamp=instant)

    assert schema.timestamp == instant.format_iso()
    assert schema.operations["GetStatus"].responses_200 == {
        "type": "object",
        "properties": {"status": {"type": "string"}},
    }
    assert schema.raw_schema == _raw_openapi_schema()


def test_esi_schema_serialization_preserves_raw_document() -> None:
    """Cached envelopes retain the original raw OpenAPI document."""
    schema = load_esi_schema(_raw_openapi_schema())

    restored = type(schema).deserialize(schema.serialize())

    assert restored.raw_schema == _raw_openapi_schema()
    assert restored.raw_schema is not restored.dereferenced_schema
    reloaded = load_esi_schema(json.loads(schema.serialize()))
    assert reloaded.raw_schema == _raw_openapi_schema()


def test_load_esi_schema_accepts_dereferenced_openapi_without_timestamp() -> None:
    """Treat already-dereferenced OpenAPI payloads as EsiSchemaTD content."""
    schema = load_esi_schema(_dereferenced_openapi_schema())

    assert schema.timestamp is None
    assert schema.version == "2026-06-09"
    assert schema.operations["GetStatus"].responses_200 == {
        "type": "object",
        "properties": {"status": {"type": "string"}},
    }


def test_load_esi_schema_accepts_esi_schema_td_envelope() -> None:
    """Load a pre-dereferenced EsiSchemaTD envelope directly."""
    schema = load_esi_schema(
        {
            "dereferenced_schema": _dereferenced_openapi_schema(),
            "timestamp": "1970-01-01T00:00:00.000000123Z",
        }
    )

    assert schema.timestamp == "1970-01-01T00:00:00.000000123Z"
    assert schema.compatibility_date == "2026-06-09"


def test_load_esi_schema_accepts_timestamped_schema_envelope() -> None:
    """Load a timestamped raw schema envelope through the raw-schema path."""
    schema = load_esi_schema(
        {
            "schema": _raw_openapi_schema(),
            "timestamp": "1970-01-01T00:00:00.000000456Z",
        }
    )

    assert schema.timestamp == "1970-01-01T00:00:00.000000456Z"
    assert schema.operations["GetStatus"].path == "/status/"


def test_load_esi_schema_from_file_loads_json_file(tmp_path: Path) -> None:
    """Read the JSON payload from disk before delegating to the loader."""
    file_path = tmp_path / "schema.json"
    file_path.write_text(
        json.dumps(
            {
                "schema": _raw_openapi_schema(),
                "timestamp": "1970-01-01T00:00:00.000000789Z",
            }
        ),
        encoding="utf-8",
    )

    schema = load_esi_schema_from_file(file_path)

    assert schema.timestamp == "1970-01-01T00:00:00.000000789Z"
    assert schema.base_url == "https://esi.evetech.net"


def test_load_esi_schema_rejects_unknown_top_level_shape() -> None:
    """Raise a descriptive error for unsupported schema payloads."""
    with pytest.raises(ValueError, match="top-level keys were invalid"):
        load_esi_schema({"invalid": True})


def test_default_file_name_for_cached_schema_uses_date_and_timestamp() -> None:
    """Generate cache filenames from compatibility date and timestamp."""
    schema = load_esi_schema(
        {
            "schema": _raw_openapi_schema(),
            "timestamp": "1970-01-01T00:00:00.000123456Z",
        }
    )

    assert (
        default_file_name_for_cached_schema(schema)
        == "schema_2026-06-09_123456_esi_schema.json"
    )
