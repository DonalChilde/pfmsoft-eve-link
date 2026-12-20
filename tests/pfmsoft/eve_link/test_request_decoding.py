"""Tests for the rewrite's request decoding boundary."""

import asyncio
from collections.abc import AsyncIterator

import pytest

from pfmsoft.eve_link.request_decoding import (
    DecodedRequest,
    InvalidRequestRecord,
    decode_jsonl_records,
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
        (
            b'{"operation_id":"a","header_parameters":{"Authorization":"one",'
            b'"Authorization":"two"}}'
        ),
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


def test_malformed_header_map_is_redacted_before_any_error() -> None:
    """Malformed header maps can contain secrets and cannot be echoed."""
    decoded = decode_request_record(
        '{"operation_id":"GetStatus",'
        '"header_parameters":"Authorization: Bearer secret-token"}'
    )

    assert isinstance(decoded, InvalidRequestRecord)
    assert decoded.submitted is not None
    assert decoded.submitted["header_parameters"] == "[REDACTED]"
    assert "secret-token" not in decoded.error.message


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


def test_jsonl_recovers_across_chunks_and_invalid_records() -> None:
    """Split UTF-8, blank lines, and bad records do not prevent later records."""

    async def chunks() -> AsyncIterator[bytes]:
        yield b'{"operation_id":"a","user_data":"\xf0\x9f'
        yield b'\x9a\x80"}\r\n\n{"operation_id":\n'
        yield b'{"operation_id":"b","operation_id":"c"}\n'
        yield b'{"operation_id":"last"}'

    async def collect() -> list[DecodedRequest | InvalidRequestRecord]:
        return [record async for record in decode_jsonl_records(chunks())]

    records = asyncio.run(collect())

    assert len(records) == 5
    assert isinstance(records[0], DecodedRequest)
    assert records[0].submitted["user_data"] == "\U0001f680"
    assert isinstance(records[1], InvalidRequestRecord)
    assert records[1].error.code == "invalid_json"
    assert isinstance(records[2], InvalidRequestRecord)
    assert records[2].error.code == "invalid_json"
    assert isinstance(records[3], InvalidRequestRecord)
    assert records[3].error.code == "duplicate_key"
    assert isinstance(records[4], DecodedRequest)
    assert records[4].request.operation_id == "last"


@pytest.mark.parametrize(
    ("chunks_to_read", "expected_count"),
    [
        ([], 0),
        ([b""], 0),
        ([b'{"operation_id":"a"}\n'], 1),
        ([b'{"operation_id":"a"}\n', b"\n"], 2),
        ([b'{"operation_id":"a"}'], 1),
        ([b" "], 1),
    ],
)
def test_jsonl_final_newline_and_empty_input(
    chunks_to_read: list[bytes], expected_count: int
) -> None:
    """A terminating newline is not a second record, but blank lines are."""

    async def chunks() -> AsyncIterator[bytes]:
        for chunk in chunks_to_read:
            yield chunk

    async def count() -> int:
        return len([record async for record in decode_jsonl_records(chunks())])

    assert asyncio.run(count()) == expected_count


def test_jsonl_applies_backpressure_and_does_not_close_source() -> None:
    """Do not pull another chunk until its records are requested."""

    class Source:
        reads = 0
        closed = False

        def __aiter__(self) -> Source:
            return self

        async def __anext__(self) -> bytes:
            self.reads += 1
            if self.reads == 1:
                return b'{"operation_id":"a"}\n{"operation_id":"b"}\n'
            raise StopAsyncIteration

        async def aclose(self) -> None:
            self.closed = True

    async def check() -> None:
        source = Source()
        records = decode_jsonl_records(source)
        first = await anext(records)
        assert isinstance(first, DecodedRequest)
        assert source.reads == 1
        second = await anext(records)
        assert isinstance(second, DecodedRequest)
        assert source.reads == 1
        await records.aclose()
        assert not source.closed

    asyncio.run(check())


def test_jsonl_input_failure_propagates_after_previous_record() -> None:
    """An input-source failure is not turned into a per-record failure."""
    failure = OSError("read failed")

    async def chunks() -> AsyncIterator[bytes]:
        yield b'{"operation_id":"a"}\n'
        raise failure

    async def check() -> None:
        records = decode_jsonl_records(chunks())
        assert isinstance(await anext(records), DecodedRequest)
        with pytest.raises(OSError) as exc_info:
            await anext(records)
        assert exc_info.value is failure

    asyncio.run(check())


def test_jsonl_waiting_read_is_cooperative_and_cancellable() -> None:
    """A waiting source does not block the loop and is not explicitly closed."""

    class WaitingSource:
        def __init__(self) -> None:
            self.started = asyncio.Event()
            self.cancelled = False
            self.closed = False

        def __aiter__(self) -> WaitingSource:
            return self

        async def __anext__(self) -> bytes:
            self.started.set()
            try:
                await asyncio.Event().wait()
            except asyncio.CancelledError:
                self.cancelled = True
                raise
            raise StopAsyncIteration

        async def aclose(self) -> None:
            self.closed = True

    async def check() -> None:
        source = WaitingSource()
        records = decode_jsonl_records(source)
        read = asyncio.ensure_future(anext(records))
        await source.started.wait()
        read.cancel()
        with pytest.raises(asyncio.CancelledError):
            await read
        assert source.cancelled
        assert not source.closed

    asyncio.run(check())
