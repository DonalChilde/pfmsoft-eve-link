"""Tests for the rewrite's individual request decoding boundary."""

import pytest

from pfmsoft.eve_link.request_decoding import (
    DecodedRequest,
    InvalidRequestRecord,
    decode_request_record,
)


def test_valid_record_preserves_submitted_fields() -> None:
    """Keep the caller's original values alongside the typed request."""
    decoded = decode_request_record(
        b'{"operation_id":"GetStatus","compatibility_date":null,'
        b'"request_body":{"items":[null,true]}}'
    )

    assert isinstance(decoded, DecodedRequest)
    assert decoded.submitted == {
        "operation_id": "GetStatus",
        "compatibility_date": None,
        "request_body": {"items": [None, True]},
    }
    assert decoded.request.operation_id == "GetStatus"


def test_valid_unicode_and_non_runtime_header() -> None:
    """Valid surrogate pairs and ordinary request headers remain unchanged."""
    decoded = decode_request_record(
        b'{"operation_id":"GetStatus","header_parameters":'
        b'{"Accept":"application/json"},"user_data":"\\ud83d\\ude80"}'
    )

    assert isinstance(decoded, DecodedRequest)
    assert decoded.submitted["user_data"] == "\U0001f680"
    assert decoded.submitted["header_parameters"] == {"Accept": "application/json"}


@pytest.mark.parametrize(
    "raw",
    [
        b'{"operation_id":"a","operation_id":"b"}',
        b'{"operation_id":"a","request_body":[{"x":1,"x":2}]}',
        b'{"operation_id":"a","header_parameters":{"Authorization":"one",'
        b'"Authorization":"two"}}',
    ],
)
def test_duplicate_keys_never_echo_record(raw: bytes) -> None:
    """Duplicates anywhere invalidate the record without exposing its contents."""
    decoded = decode_request_record(raw)

    assert isinstance(decoded, InvalidRequestRecord)
    assert decoded.submitted is None
    assert decoded.error.code == "duplicate_key"
    assert "one" not in decoded.error.message
    assert "two" not in decoded.error.message


@pytest.mark.parametrize(
    "raw",
    [
        b"",
        b"  ",
        b'{"operation_id":',
        b'{"x":NaN}',
        b'{"x":1e9999}',
        b"\xff",
        b'{"operation_id":"GetStatus","request_body":"\\ud800"}',
        b'{"operation_id":"GetStatus","request_body":{"\\ud800":1}}',
    ],
)
def test_malformed_record_is_not_echoed(raw: bytes) -> None:
    """Invalid UTF-8, JSON syntax, and non-JSON numbers never expose input."""
    decoded = decode_request_record(raw)

    assert isinstance(decoded, InvalidRequestRecord)
    assert decoded.submitted is None
    assert decoded.error.code == "invalid_json"


def test_unknown_fields_preserved_for_invalid_record() -> None:
    """A valid JSON object with an invalid envelope retains its submitted fields."""
    decoded = decode_request_record(
        '{"operation_id":"GetStatus","unknown":{"other":true}}'
    )

    assert isinstance(decoded, InvalidRequestRecord)
    assert decoded.submitted == {
        "operation_id": "GetStatus",
        "unknown": {"other": True},
    }
    assert decoded.error.code == "invalid_request"


@pytest.mark.parametrize("raw", ["null", "[]", '"text"', "42"])
def test_non_object_record_is_invalid(raw: str) -> None:
    """Request records must be objects."""
    decoded = decode_request_record(raw)

    assert isinstance(decoded, InvalidRequestRecord)
    assert decoded.submitted is None
    assert decoded.error.code == "invalid_request"


def test_invalid_headers_are_redacted_before_any_error() -> None:
    """Redact every case variant even if the request has other envelope errors."""
    decoded = decode_request_record(
        '{"operation_id":5,"unknown":true,"header_parameters":'
        '{"Authorization":"secret-one","authorization":"secret-two",'
        '"Accept":"application/json"}}'
    )

    assert isinstance(decoded, InvalidRequestRecord)
    assert decoded.submitted is not None
    headers = decoded.submitted["header_parameters"]
    assert headers == {
        "Authorization": "[REDACTED]",
        "authorization": "[REDACTED]",
        "Accept": "application/json",
    }
    assert "secret-one" not in decoded.error.message
    assert "secret-two" not in decoded.error.message


@pytest.mark.parametrize(
    "headers",
    [
        '{"Authorization":"secret"}',
        '{"accept":"a","Accept":"b"}',
        '{"USER-AGENT":"caller"}',
        '{"X-Compatibility-Date":"2026-01-01"}',
        '{"If-None-Match":"tag"}',
        '{"IF-MODIFIED-SINCE":"date"}',
    ],
)
def test_runtime_owned_and_ambiguous_headers_rejected(headers: str) -> None:
    """Caller-owned headers cannot conflict with the runtime or each other."""
    decoded = decode_request_record(
        '{"operation_id":"GetStatus","header_parameters":' + headers + "}"
    )

    assert isinstance(decoded, InvalidRequestRecord)
    assert decoded.error.code == "invalid_request"
    assert "secret" not in decoded.error.message
