"""Tests for schema-generation input handling."""

import pytest

from pfmsoft.eve_link.codegen.input import resolve_generation_input


def _raw_schema() -> dict[str, object]:
    return {
        "openapi": "3.0.3",
        "info": {"version": "2026-11-19"},
        "paths": {
            "/status/": {
                "get": {
                    "operationId": "GetStatus",
                    "responses": {"200": {"description": "OK"}},
                }
            }
        },
    }


@pytest.mark.parametrize("kind", ["raw", "schema", "dereferenced"])
def test_load_schema_resolves_missing_timestamp(kind: str) -> None:
    """Supply and normalize the receipt timestamp for each input shape."""
    raw = _raw_schema()
    value = (
        raw
        if kind == "raw"
        else {"schema": raw}
        if kind == "schema"
        else {"dereferenced_schema": raw}
    )
    schema = resolve_generation_input(value, received_at="2026-11-20T01:00:00+01:00")
    assert schema.timestamp == "2026-11-20T00:00:00Z"


def test_load_schema_preserves_original_reference_siblings() -> None:
    """Leave raw schema references and siblings intact for safe analysis."""
    raw = _raw_schema()
    raw["components"] = {"schemas": {"Value": {"type": "string"}}}
    raw["x-reference"] = {
        "$ref": "#/components/schemas/Value",
        "minimum": 2,
    }
    schema = resolve_generation_input(
        {"schema": raw, "timestamp": "2026-11-20T00:00:00Z"}
    )
    assert schema.raw_schema == raw


def test_load_schema_retains_both_envelope_schemas() -> None:
    """Keep the original schema when an envelope also has a dereferenced copy."""
    raw = _raw_schema()
    dereferenced = _raw_schema()
    raw["x-reference"] = {"$ref": "#/components/schemas/Value"}
    schema = resolve_generation_input(
        {
            "raw_schema": raw,
            "dereferenced_schema": dereferenced,
            "timestamp": "2026-11-20T00:00:00Z",
        }
    )
    assert schema.raw_schema == raw
    assert schema.dereferenced_schema == dereferenced


@pytest.mark.parametrize(
    "value",
    [None, [], {}, {"schema": None}, {"schema": {}, "dereferenced_schema": {}}],
)
def test_load_schema_rejects_invalid_envelopes(value: object) -> None:
    """Reject malformed input before schema analysis."""
    with pytest.raises((TypeError, ValueError), match="schema"):
        resolve_generation_input(value, received_at="2026-11-20T00:00:00Z")


@pytest.mark.parametrize(
    ("input_time", "argument", "matches"),
    [
        ("2026-11-20T00:00:00Z", "2026-11-20T01:00:00+01:00", True),
        ("2026-11-20T00:00:00Z", "2026-11-21T00:00:00Z", False),
        ("bad", "2026-11-20T00:00:00Z", False),
        ("2026-11-20T00:00:00Z", "bad", False),
        ("2026-11-20T00:00:00", None, False),
        (None, "2026-11-20T00:00:00", False),
        (None, None, False),
        (12, "2026-11-20T00:00:00Z", False),
    ],
)
def test_load_schema_validates_receipt_timestamps(
    input_time: object, argument: str | None, matches: bool
) -> None:
    """Compare supplied and embedded timestamps as instants and reject bad values."""
    value = {"schema": _raw_schema(), "timestamp": input_time}
    if matches:
        assert (
            resolve_generation_input(value, received_at=argument).timestamp
            == "2026-11-20T00:00:00Z"
        )
    else:
        with pytest.raises((TypeError, ValueError), match="timestamp|receipt"):
            resolve_generation_input(value, received_at=argument)
