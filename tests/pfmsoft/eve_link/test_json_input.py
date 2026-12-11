"""Tests for incremental JSON document request framing."""

import asyncio
from collections.abc import AsyncIterator

import pytest

from pfmsoft.eve_link.json_input import (
    JsonDocumentError,
    JsonDocumentEvent,
    JsonDocumentStart,
    decode_json_document,
)
from pfmsoft.eve_link.request_decoding import DecodedRequest, InvalidRequestRecord


@pytest.mark.parametrize("chunk_size", [1, 2, 7, 4096])
def test_json_array_streams_independent_records(chunk_size: int) -> None:
    """Chunk boundaries do not change shapes, nested data, or duplicate handling."""
    data = (
        b' [ {"operation_id":"a","request_body":{"items":[1,{"text":'
        b'"\xf0\x9f\x9a\x80, ] \\""}]}},'
        b'{"operation_id":"b","operation_id":"c"},null,'
        b'{"operation_id":"last"} ]\r\n'
    )

    async def chunks() -> AsyncIterator[bytes]:
        for offset in range(0, len(data), chunk_size):
            yield data[offset : offset + chunk_size]

    async def collect() -> list[JsonDocumentEvent]:
        return [event async for event in decode_json_document(chunks())]

    events = asyncio.run(collect())

    assert events[0] == JsonDocumentStart(is_batch=True)
    assert len(events) == 5
    assert isinstance(events[1], DecodedRequest)
    assert events[1].request.operation_id == "a"
    assert isinstance(events[2], InvalidRequestRecord)
    assert events[2].error.code == "duplicate_key"
    assert events[2].submitted is None
    assert isinstance(events[3], InvalidRequestRecord)
    assert events[3].error.code == "invalid_request"
    assert isinstance(events[4], DecodedRequest)
    assert events[4].request.operation_id == "last"


@pytest.mark.parametrize(
    ("data", "is_batch", "record_count"),
    [(b'  {"operation_id":"x"} ', False, 1), (b" [] \n", True, 0)],
)
def test_json_single_and_empty_batch_shapes(
    data: bytes, is_batch: bool, record_count: int
) -> None:
    """Expose the input shape even when a batch has no records."""

    async def chunks() -> AsyncIterator[bytes]:
        yield data

    async def collect() -> list[JsonDocumentEvent]:
        return [event async for event in decode_json_document(chunks())]

    events = asyncio.run(collect())
    assert events[0] == JsonDocumentStart(is_batch=is_batch)
    assert len(events) == record_count + 1


@pytest.mark.parametrize(
    "data",
    [
        b"",
        b"  ",
        b"null",
        b'[{"operation_id":"x"},]',
        b'[,{"operation_id":"x"}]',
        b'{"operation_id":}',
        b'[{"x":NaN}]',
        b'[{"x":"\xff"}]',
        b'[{"x":[1,2}}]',
        b'[{"x":0',
        b"[] trailing",
    ],
)
def test_malformed_document_is_invocation_error(data: bytes) -> None:
    """Malformed documents fail instead of producing per-record syntax errors."""

    async def chunks() -> AsyncIterator[bytes]:
        yield data

    async def collect() -> None:
        async for _ in decode_json_document(chunks()):
            pass

    with pytest.raises(JsonDocumentError):
        asyncio.run(collect())


def test_syntax_error_after_duplicate_is_not_hidden() -> None:
    """A malformed record fails the document even if it also has duplicate keys."""

    async def chunks() -> AsyncIterator[bytes]:
        yield (
            b'[{"operation_id":"first"},'
            b'{"operation_id":"secret","operation_id":"again","broken":}]'
        )

    async def check() -> None:
        events = decode_json_document(chunks())
        assert await anext(events) == JsonDocumentStart(is_batch=True)
        assert isinstance(await anext(events), DecodedRequest)
        with pytest.raises(JsonDocumentError) as exc_info:
            await anext(events)
        assert "secret" not in str(exc_info.value)
        assert exc_info.value.__context__ is None

    asyncio.run(check())


def test_invalid_record_redacts_authorization_in_array() -> None:
    """Malformed envelopes retain safe submitted fields and do not stop the batch."""

    async def chunks() -> AsyncIterator[bytes]:
        yield (
            b'[{"operation_id":"a","header_parameters":'
            b'{"aUtHoRiZaTiOn":"secret"},"extra":1},'
            b'{"operation_id":"b"}]'
        )

    async def check() -> None:
        events = decode_json_document(chunks())
        assert await anext(events) == JsonDocumentStart(is_batch=True)
        invalid = await anext(events)
        assert isinstance(invalid, InvalidRequestRecord)
        assert invalid.submitted is not None
        assert invalid.submitted["header_parameters"] == {"aUtHoRiZaTiOn": "[REDACTED]"}
        assert "secret" not in invalid.error.message
        assert isinstance(await anext(events), DecodedRequest)
        with pytest.raises(StopAsyncIteration):
            await anext(events)

    asyncio.run(check())


def test_json_stream_applies_backpressure_and_propagates_source_errors() -> None:
    """Records are yielded before pulling more data; input errors remain failures."""
    failure = OSError("source failure")

    class Source:
        reads = 0
        closed = False

        def __aiter__(self) -> Source:
            return self

        async def __anext__(self) -> bytes:
            self.reads += 1
            if self.reads == 1:
                return b'[{"operation_id":"a"},{"operation_id":"b"},'
            raise failure

        async def aclose(self) -> None:
            self.closed = True

    async def check() -> None:
        source = Source()
        events = decode_json_document(source)
        assert await anext(events) == JsonDocumentStart(is_batch=True)
        assert isinstance(await anext(events), DecodedRequest)
        assert isinstance(await anext(events), DecodedRequest)
        assert source.reads == 1
        with pytest.raises(OSError) as exc_info:
            await anext(events)
        assert exc_info.value is failure
        assert not source.closed

    asyncio.run(check())


def test_json_waiting_read_is_cooperative_and_cancellable() -> None:
    """Cancellation settles an in-progress read without explicitly closing its source."""

    class WaitingSource:
        def __init__(self) -> None:
            self.started = asyncio.Event()
            self.reads = 0
            self.cancelled = False
            self.closed = False

        def __aiter__(self) -> WaitingSource:
            return self

        async def __anext__(self) -> bytes:
            self.reads += 1
            if self.reads == 1:
                return b"["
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
        events = decode_json_document(source)
        assert await anext(events) == JsonDocumentStart(is_batch=True)
        read = asyncio.ensure_future(anext(events))
        await source.started.wait()
        read.cancel()
        with pytest.raises(asyncio.CancelledError):
            await read
        assert source.cancelled
        assert not source.closed

    asyncio.run(check())
