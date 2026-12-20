"""Decode individual submitted requests without leaking rejected header values.

This boundary does not implement whole-document JSON framing, schema validation,
or server-error redaction.
"""

import json
import math
from collections.abc import AsyncGenerator, AsyncIterable, Mapping
from dataclasses import dataclass
from typing import TypeGuard, cast

import msgspec

from pfmsoft.eve_link.models import EsiError, EsiRequest

_REDACTED = "[REDACTED]"
_RUNTIME_HEADERS = frozenset(
    {
        "authorization",
        "user-agent",
        "x-compatibility-date",
        "if-none-match",
        "if-modified-since",
    }
)


@dataclass(slots=True, kw_only=True)
class DecodedRequest:
    """A typed request and the unchanged submitted object."""

    request: EsiRequest
    submitted: dict[str, object]


@dataclass(slots=True, kw_only=True)
class InvalidRequestRecord:
    """A safe error and submitted object, when it can be represented safely."""

    error: EsiError
    submitted: dict[str, object] | None


class _DuplicateKeyError(ValueError):
    """A JSON object contained duplicate keys."""


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise _DuplicateKeyError
        result[key] = value
    return result


def _finite_float(value: str) -> float:
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("JSON number is outside the supported range")
    return result


def _invalid_constant(_: str) -> object:
    raise ValueError("Invalid JSON constant")


def _is_json_object(value: object) -> TypeGuard[dict[str, object]]:
    return isinstance(value, dict) and all(
        isinstance(key, str) for key in cast(dict[object, object], value)
    )


def _validate_unicode(value: object) -> None:
    pending = [value]
    while pending:
        item = pending.pop()
        if isinstance(item, str):
            item.encode("utf-8")
        elif _is_json_object(item):
            pending.extend(item.keys())
            pending.extend(item.values())
        elif isinstance(item, list):
            pending.extend(cast(list[object], item))


def _invalid(
    code: str, message: str, submitted: dict[str, object] | None = None
) -> InvalidRequestRecord:
    return InvalidRequestRecord(
        error=EsiError(code=code, message=message), submitted=submitted
    )


def sanitize_submitted(submitted: dict[str, object]) -> dict[str, object]:
    """Redact authorization headers or an unrecognizable header map."""
    if "header_parameters" not in submitted:
        return submitted
    headers = submitted.get("header_parameters")
    sanitized = submitted.copy()
    if not _is_json_object(headers):
        sanitized["header_parameters"] = _REDACTED
        return sanitized
    sanitized["header_parameters"] = {
        key: _REDACTED if key.casefold() == "authorization" else value
        for key, value in headers.items()
    }
    return sanitized


def is_runtime_managed_header(name: str) -> bool:
    """Return whether the runtime owns a request header."""
    return name.casefold() in _RUNTIME_HEADERS


def has_invalid_request_headers(headers: Mapping[str, object]) -> bool:
    """Reject runtime-owned or case-insensitively duplicated request headers."""
    seen: set[str] = set()
    for name in headers:
        normalized = name.casefold()
        if normalized in seen or is_runtime_managed_header(name):
            return True
        seen.add(normalized)
    return False


def decode_request_record(raw: str | bytes) -> DecodedRequest | InvalidRequestRecord:
    """Decode one JSON request object, retaining a safe copy for result correlation.

    The caller handles record indexing and document or JSONL framing. An invalid
    record never includes raw input or parser diagnostics.
    """
    try:
        text = raw.decode("utf-8") if isinstance(raw, bytes) else raw
        submitted: object = json.loads(
            text,
            object_pairs_hook=_unique_object,
            parse_float=_finite_float,
            parse_constant=_invalid_constant,
        )
        _validate_unicode(submitted)
    except _DuplicateKeyError:
        return _invalid("duplicate_key", "Request contains duplicate JSON keys")
    except UnicodeDecodeError, ValueError, RecursionError:
        return _invalid("invalid_json", "Request is not valid supported JSON")

    if not _is_json_object(submitted):
        return _invalid("invalid_request", "Request must be a JSON object")

    safe_submitted = sanitize_submitted(submitted)
    headers = submitted.get("header_parameters")
    if _is_json_object(headers) and has_invalid_request_headers(headers):
        return _invalid(
            "invalid_request", "Request contains invalid headers", safe_submitted
        )
    try:
        request = msgspec.convert(submitted, type=EsiRequest, strict=True)
    except msgspec.ValidationError:
        return _invalid("invalid_request", "Invalid request envelope", safe_submitted)
    return DecodedRequest(request=request, submitted=safe_submitted)


async def decode_jsonl_records(
    chunks: AsyncIterable[bytes],
) -> AsyncGenerator[DecodedRequest | InvalidRequestRecord]:
    """Decode JSONL records on demand from a caller-owned async byte stream.

    The caller assigns input indexes and handles source exceptions as invocation
    failures. Only the current record and the current source chunk are buffered;
    callers should keep chunks bounded. The source is not explicitly closed.
    """
    pending = bytearray()
    async for chunk in chunks:
        start = 0
        while (end := chunk.find(b"\n", start)) != -1:
            pending.extend(memoryview(chunk)[start:end])
            record = decode_request_record(bytes(pending))
            pending.clear()
            yield record
            start = end + 1
        pending.extend(memoryview(chunk)[start:])

    if pending:
        yield decode_request_record(bytes(pending))
