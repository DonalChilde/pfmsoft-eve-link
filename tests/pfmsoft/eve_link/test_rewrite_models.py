"""Tests for the rewrite request and result wire shapes."""

from datetime import timedelta
from http import HTTPStatus
from typing import cast

import msgspec
import pytest

from pfmsoft.eve_link.models import (
    EsiCacheStatus,
    EsiError,
    EsiFailure,
    EsiInvalid,
    EsiRequest,
    EsiResult,
    EsiSuccess,
    EsiValid,
    EsiWarning,
)


@pytest.mark.parametrize(
    "submitted",
    [
        {"operation_id": "GetStatus"},
        {"operation_id": "GetStatus", "compatibility_date": None},
        {"operation_id": "GetStatus", "compatibility_date": "latest"},
        {
            "operation_id": "GetExample",
            "user_data": '{"custom": true}',
            "query_parameters": {"active": True, "ids": [1, 2]},
            "request_body": {"nested": None},
            "authorization": {"credential_name": "app", "character_id": 42},
        },
    ],
)
def test_request_keeps_only_submitted_fields(submitted: dict[str, object]) -> None:
    """Omitted values, explicit null, and opaque user data remain distinguishable."""
    request = msgspec.convert(submitted, type=EsiRequest)

    assert msgspec.to_builtins(request) == submitted


@pytest.mark.parametrize(
    "submitted",
    [
        {"operation_id": "GetStatus", "unexpected": True},
        {
            "operation_id": "GetStatus",
            "authorization": {"credential_name": "app"},
        },
        {
            "operation_id": "GetStatus",
            "authorization": {
                "credential_name": "app",
                "character_id": 42,
                "extra": True,
            },
        },
        {
            "operation_id": "GetStatus",
            "authorization": {"credential_name": "app", "character_id": True},
        },
    ],
)
def test_request_rejects_unknown_and_invalid_envelope_fields(
    submitted: dict[str, object],
) -> None:
    """Unknown envelope fields and malformed authorizations are invalid."""
    with pytest.raises(msgspec.ValidationError):
        msgspec.convert(submitted, type=EsiRequest)


def test_success_envelope_preserves_metadata_and_json_null() -> None:
    """A 200 JSON null remains distinct from a bodyless 204."""
    result = EsiResult(
        input_index=0,
        request={"operation_id": "GetStatus"},
        result=EsiSuccess(
            data=None,
            http_status=200,
            received_at="2026-01-01T00:00:00Z",
            expires_at=None,
            cache_status="miss",
        ),
    )

    assert msgspec.json.decode(msgspec.json.encode(result)) == {
        "input_index": 0,
        "request": {"operation_id": "GetStatus"},
        "result": {
            "status": "success",
            "data": None,
            "http_status": 200,
            "received_at": "2026-01-01T00:00:00Z",
            "expires_at": None,
            "cache_status": "miss",
        },
    }


@pytest.mark.parametrize("status", [200, 201, 204, 299, HTTPStatus.OK])
def test_success_accepts_integer_2xx_statuses(status: int) -> None:
    """Direct construction and decoding accept the full success range."""
    payload: dict[str, object] = {
        "status": "success",
        "data": None,
        "http_status": status,
        "received_at": None,
        "expires_at": None,
        "cache_status": "not-cacheable",
    }

    direct = EsiSuccess(
        data=None,
        http_status=status,
        received_at=None,
        expires_at=None,
        cache_status="not-cacheable",
    )
    converted = msgspec.convert(payload, type=EsiSuccess)
    decoded = msgspec.json.decode(msgspec.json.encode(payload), type=EsiSuccess)

    assert direct.http_status == status
    assert converted.http_status == status
    assert decoded.http_status == status


@pytest.mark.parametrize(
    "status", [None, True, False, 199, 300, 304, 500, 200.0, "200"]
)
def test_success_rejects_invalid_status_at_all_boundaries(status: object) -> None:
    """Invalid statuses cannot be directly constructed or decoded."""
    payload: dict[str, object] = {
        "status": "success",
        "data": None,
        "http_status": status,
        "received_at": None,
        "expires_at": None,
        "cache_status": "not-cacheable",
    }

    with pytest.raises((TypeError, ValueError)):
        EsiSuccess(
            data=None,
            http_status=cast(int, status),
            received_at=None,
            expires_at=None,
            cache_status="not-cacheable",
        )
    with pytest.raises((TypeError, ValueError)):
        msgspec.convert(payload, type=EsiSuccess)
    with pytest.raises((TypeError, ValueError)):
        msgspec.json.decode(msgspec.json.encode(payload), type=EsiSuccess)


def test_success_requires_status_at_all_boundaries() -> None:
    """A missing status is invalid for direct construction and decoding."""
    payload: dict[str, object] = {
        "status": "success",
        "data": None,
        "received_at": None,
        "expires_at": None,
        "cache_status": "not-cacheable",
    }

    with pytest.raises(TypeError):
        EsiSuccess(  # pyright: ignore[reportCallIssue]
            data=None, received_at=None, expires_at=None, cache_status="not-cacheable"
        )
    with pytest.raises((TypeError, ValueError)):
        msgspec.convert(payload, type=EsiSuccess)
    with pytest.raises((TypeError, ValueError)):
        msgspec.json.decode(msgspec.json.encode(payload), type=EsiSuccess)


def test_failure_distinguishes_absent_and_null_server_error() -> None:
    """A present JSON null error body differs from an unavailable body."""
    absent = EsiError(code="http_error", message="failed")
    present = EsiError(
        code="http_error",
        message="failed",
        http_status=503,
        server_error=None,
        outcome_unknown=True,
    )

    assert msgspec.to_builtins(absent) == {"code": "http_error", "message": "failed"}
    assert msgspec.to_builtins(present) == {
        "code": "http_error",
        "message": "failed",
        "http_status": 503,
        "server_error": None,
        "outcome_unknown": True,
    }


def test_invalid_result_preserves_unknown_request_and_warning() -> None:
    """Invalid request records retain their submitted fields and optional warnings."""
    result = EsiResult(
        input_index=2,
        request={"operation_id": "BadOperation", "unexpected": "value"},
        result=EsiInvalid(errors=[EsiError(code="invalid", message="unknown field")]),
        warnings=[EsiWarning(code="example", message="warning")],
    )

    assert msgspec.to_builtins(result) == {
        "input_index": 2,
        "request": {"operation_id": "BadOperation", "unexpected": "value"},
        "result": {
            "status": "invalid",
            "errors": [{"code": "invalid", "message": "unknown field"}],
        },
        "warnings": [{"code": "example", "message": "warning"}],
    }


def test_validation_and_cancelled_result_shapes() -> None:
    """Validation success and cancellation share the result envelope."""
    valid = EsiResult(
        input_index=0,
        request={"operation_id": "GetStatus"},
        result=EsiValid(),
        warnings=[],
    )
    cancelled = EsiResult(
        input_index=1,
        request=None,
        result=EsiFailure(error=EsiError(code="cancelled", message="cancelled")),
    )

    assert msgspec.to_builtins(valid)["result"] == {"status": "valid"}
    assert msgspec.to_builtins(cancelled)["result"] == {
        "status": "error",
        "error": {"code": "cancelled", "message": "cancelled"},
    }
    assert "warnings" not in msgspec.to_builtins(valid)


def test_utc_timestamps_and_duration_serialization() -> None:
    """Detailed timing uses ISO durations and application timestamps use UTC."""
    from pfmsoft.eve_link.models import EsiDetails

    result = EsiSuccess(
        data=[],
        http_status=200,
        received_at="2026-01-01T02:00:00+02:00",
        expires_at=None,
        cache_status="hit",
        details=EsiDetails(
            elapsed=timedelta(seconds=1.2), http_elapsed=None, page_count=3
        ),
    )

    encoded = msgspec.json.decode(msgspec.json.encode(result))
    assert encoded["received_at"] == "2026-01-01T00:00:00Z"
    assert encoded["details"] == {
        "elapsed": "PT1.2S",
        "http_elapsed": None,
        "page_count": 3,
    }


def test_cache_status_serializes_correlated_request_metadata() -> None:
    """Cache checks use the result envelope without including response data."""
    result = EsiResult(
        input_index=0,
        request={"operation_id": "GetStatus"},
        result=EsiCacheStatus(
            cache_status="expired",
            expires_at="2026-01-01T00:00:00Z",
            revalidatable=True,
        ),
    )

    assert msgspec.to_builtins(result) == {
        "input_index": 0,
        "request": {"operation_id": "GetStatus"},
        "result": {
            "status": "cache-status",
            "cache_status": "expired",
            "expires_at": "2026-01-01T00:00:00Z",
            "revalidatable": True,
        },
    }


@pytest.mark.parametrize("timestamp", ["2026-01-01T00:00:00", "not-a-timestamp", 123])
def test_invalid_timestamp_is_rejected(timestamp: object) -> None:
    """Application-managed timestamps must identify an instant."""
    with pytest.raises((TypeError, ValueError)):
        EsiSuccess(
            data=[],
            http_status=200,
            received_at=cast(str, timestamp),
            expires_at=None,
            cache_status="miss",
        )
    with pytest.raises((TypeError, ValueError)):
        msgspec.convert(
            {
                "status": "cache-status",
                "cache_status": "fresh",
                "expires_at": timestamp,
            },
            type=EsiCacheStatus,
        )


def test_timestamp_normalization_preserves_nanoseconds_at_all_boundaries() -> None:
    """Offset timestamps retain nanoseconds in direct and decoded results."""
    timestamp = "2026-01-01T02:00:00.123456789+02:00"
    expected = "2026-01-01T00:00:00.123456789Z"
    payload = {
        "status": "success",
        "data": {"timestamp": timestamp},
        "http_status": 200,
        "received_at": timestamp,
        "expires_at": timestamp,
        "cache_status": "hit",
    }
    direct = EsiSuccess(
        data=payload["data"],
        http_status=200,
        received_at=timestamp,
        expires_at=timestamp,
        cache_status="hit",
    )
    converted = msgspec.convert(payload, type=EsiSuccess)
    decoded = msgspec.json.decode(msgspec.json.encode(payload), type=EsiSuccess)
    for result in (direct, converted, decoded):
        assert result.received_at == expected
        assert result.expires_at == expected
        assert result.data == {"timestamp": timestamp}
    cache_status = EsiCacheStatus(cache_status="fresh", expires_at=timestamp)
    assert cache_status.expires_at == expected
    assert EsiCacheStatus(cache_status="not-cached").expires_at is msgspec.UNSET


@pytest.mark.parametrize(
    ("data", "cache_status"),
    [([], "not-cacheable"), (None, "hit")],
)
def test_204_result_cannot_have_a_body_or_be_cached(
    data: object, cache_status: str
) -> None:
    """A 204 has no body and cannot be represented as a cached success."""
    with pytest.raises((ValueError, msgspec.ValidationError)):
        msgspec.convert(
            {
                "status": "success",
                "data": data,
                "http_status": 204,
                "received_at": None,
                "expires_at": None,
                "cache_status": cache_status,
            },
            type=EsiSuccess,
        )


def test_tagged_result_can_be_decoded() -> None:
    """Tagged success and failure variants round-trip through the result envelope."""
    encoded = (
        b'{"input_index":1,"request":null,"result":{"status":"error",'
        b'"error":{"code":"cancelled","message":"cancelled","outcome_unknown":true}}}'
    )

    decoded = msgspec.json.decode(encoded, type=EsiResult)

    assert isinstance(decoded.result, EsiFailure)
    assert decoded.result.error.outcome_unknown is True
    assert msgspec.json.decode(msgspec.json.encode(decoded)) == msgspec.json.decode(
        encoded
    )


def test_server_error_redaction_is_recursive_and_preserves_json_null() -> None:
    """Authorization-like keys are redacted at every nested level."""
    from pfmsoft.eve_link.redaction import redact_server_error

    value: dict[str, object] = {
        "error": "denied",
        "Authorization": "Bearer secret",
        "nested": {
            "authorization": "secret",
            "null": None,
            "items": [{"X-Api-Key": "key", "safe": True}],
        },
    }

    redacted = redact_server_error(value)

    assert isinstance(redacted, dict)
    nested = redacted["nested"]
    assert isinstance(nested, dict)
    items = nested["items"]
    assert isinstance(items, list)
    first = items[0]
    assert isinstance(first, dict)
    assert redacted["Authorization"] == "[REDACTED]"
    assert nested["authorization"] == "[REDACTED]"
    assert nested["null"] is None
    assert first["X-Api-Key"] == "[REDACTED]"
    assert first["safe"] is True


def test_server_error_redaction_rejects_non_json_values() -> None:
    """Non-JSON response values are not exposed as server_error."""
    from pfmsoft.eve_link.redaction import redact_server_error

    assert redact_server_error("plain text") is None
    assert redact_server_error(b"bytes") is None


def test_server_error_redaction_replaces_known_token_values() -> None:
    """Caller-held secrets are not echoed inside otherwise safe JSON strings."""
    from pfmsoft.eve_link.redaction import redact_server_error

    redacted = redact_server_error(
        {
            "error": "Authorization Bearer secret-token",
            "nested": ["secret-token", "safe"],
        },
        sensitive_values=("secret-token",),
    )

    assert redacted == {
        "error": "Authorization Bearer [REDACTED]",
        "nested": ["[REDACTED]", "safe"],
    }
