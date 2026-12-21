"""Read and decode CLI request input incrementally."""

import asyncio
import json
import os
import stat
import sys
from collections.abc import AsyncGenerator, AsyncIterator
from contextlib import aclosing, asynccontextmanager, nullcontext
from io import UnsupportedOperation
from pathlib import Path
from typing import BinaryIO, Literal

from pfmsoft.eve_link.blocking import run_blocking
from pfmsoft.eve_link.json_input import (
    JsonDocumentError,
    JsonDocumentEvent,
    JsonDocumentStart,
    decode_json_document,
)
from pfmsoft.eve_link.request_decoding import (
    DecodedRequest,
    InvalidRequestRecord,
    decode_jsonl_records,
)

type InputFormat = Literal["json", "jsonl"]
type RequestRecord = DecodedRequest | InvalidRequestRecord


class SizedAsyncStream[T]:
    """Expose a known count while preserving async streaming."""

    def __init__(self, source: AsyncGenerator[T], *, total: int) -> None:
        """Wrap an async generator with its independently known item count."""
        self._source = source
        self._total = total

    def __len__(self) -> int:
        """Return the number of records expected from the source."""
        return self._total

    def __aiter__(self) -> AsyncIterator[T]:
        """Iterate without buffering source records."""
        return self

    async def __anext__(self) -> T:
        """Return the next source record."""
        return await anext(self._source)

    async def aclose(self) -> None:
        """Close the wrapped async generator."""
        await self._source.aclose()


async def _read_chunks(stream: BinaryIO) -> AsyncGenerator[bytes]:
    try:
        descriptor = stream.fileno()
    except OSError, UnsupportedOperation:
        descriptor = None

    mode = os.fstat(descriptor).st_mode if descriptor is not None else None
    use_reader = (
        descriptor is not None
        and mode is not None
        and (stat.S_ISFIFO(mode) or stat.S_ISSOCK(mode) or os.isatty(descriptor))
    )
    while True:
        if use_reader and descriptor is not None:
            ready = asyncio.Event()
            loop = asyncio.get_running_loop()
            loop.add_reader(descriptor, ready.set)
            try:
                await ready.wait()
            finally:
                loop.remove_reader(descriptor)
            chunk = os.read(descriptor, 65536)
        else:
            chunk = await run_blocking("Reading request input", stream.read, 65536)
        if not chunk:
            break
        yield chunk


async def _input_chunks(file_in: Path) -> AsyncGenerator[bytes]:
    source = (
        nullcontext(sys.stdin.buffer) if file_in == Path("-") else file_in.open("rb")
    )
    with source as stream:
        async with aclosing(_read_chunks(stream)) as chunks:
            async for chunk in chunks:
                yield chunk


async def _stream_jsonl_requests(file_in: Path) -> AsyncGenerator[RequestRecord]:
    """Decode JSONL input on demand, closing files opened by this function."""
    async with (
        aclosing(_input_chunks(file_in)) as chunks,
        aclosing(decode_jsonl_records(chunks)) as records,
    ):
        async for record in records:
            yield record


def _regular_jsonl_line_count(file_in: Path) -> int | None:
    """Count regular-file records without consuming or decoding the stream."""
    if file_in == Path("-"):
        return None
    try:
        if not stat.S_ISREG(file_in.stat().st_mode):
            return None
        with file_in.open("rb") as source:
            return sum(1 for _ in source)
    except OSError:
        return None


def stream_jsonl_requests(
    file_in: Path,
) -> AsyncGenerator[RequestRecord] | SizedAsyncStream[RequestRecord]:
    """Decode JSONL on demand and retain a regular file's known count."""
    source = _stream_jsonl_requests(file_in)
    total = _regular_jsonl_line_count(file_in)
    return source if total is None else SizedAsyncStream(source, total=total)


async def stream_json_document(file_in: Path) -> AsyncGenerator[JsonDocumentEvent]:
    """Decode a JSON document on demand, closing files opened by this function."""
    async with (
        aclosing(_input_chunks(file_in)) as chunks,
        aclosing(decode_json_document(chunks)) as events,
    ):
        async for event in events:
            yield event


def regular_json_request_count(file_in: Path) -> int | None:
    """Count regular JSON-file records with a whole-document pre-pass."""
    if file_in == Path("-"):
        return None
    try:
        if not stat.S_ISREG(file_in.stat().st_mode):
            return None
        with file_in.open("r", encoding="utf-8") as source:
            document: object = json.load(source)
        if isinstance(document, list):
            return len(document)
        if isinstance(document, dict):
            return 1
        raise TypeError("JSON request input must be an object or array")
    except (json.JSONDecodeError, OSError, TypeError) as error:
        raise ValueError(f"Unable to count request input: {error}") from error


@asynccontextmanager
async def open_json_requests(
    events: AsyncGenerator[JsonDocumentEvent],
) -> AsyncGenerator[tuple[bool, AsyncGenerator[RequestRecord]]]:
    """Expose the input shape and a closable stream of framed request records."""
    async with aclosing(events):
        try:
            start = await anext(events)
        except (JsonDocumentError, OSError) as error:
            raise ValueError(f"Unable to read request input: {error}") from error
        if not isinstance(start, JsonDocumentStart):
            raise TypeError("JSON document did not provide its input shape")

        async def records() -> AsyncGenerator[RequestRecord]:
            try:
                async for event in events:
                    if isinstance(event, JsonDocumentStart):
                        raise TypeError("JSON document provided multiple input shapes")
                    yield event
            except (JsonDocumentError, OSError) as error:
                raise ValueError(f"Unable to read request input: {error}") from error

        async with aclosing(records()) as source:
            yield start.is_batch, source


def select_input_format(
    *, source: Path, input_format: InputFormat | None
) -> InputFormat:
    """Resolve the input format without guessing from a stream or filename."""
    if input_format is not None:
        return input_format
    if source.suffix.lower() == ".json":
        return "json"
    if source.suffix.lower() == ".jsonl":
        return "jsonl"
    raise ValueError("Specify --input-format for stdin or an unrecognized filename")
