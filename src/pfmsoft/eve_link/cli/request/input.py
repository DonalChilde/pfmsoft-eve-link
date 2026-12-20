"""Decode buffered CLI request input with its original document shape."""

import asyncio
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


async def stream_jsonl_requests(file_in: Path) -> AsyncGenerator[RequestRecord]:
    """Decode JSONL input on demand, closing files opened by this function."""
    async with aclosing(_input_chunks(file_in)) as chunks:
        async with aclosing(decode_jsonl_records(chunks)) as records:
            async for record in records:
                yield record


async def stream_json_document(file_in: Path) -> AsyncGenerator[JsonDocumentEvent]:
    """Decode a JSON document on demand, closing files opened by this function."""
    async with aclosing(_input_chunks(file_in)) as chunks:
        async with aclosing(decode_json_document(chunks)) as events:
            async for event in events:
                yield event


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
            raise ValueError("JSON document did not provide its input shape")

        async def records() -> AsyncGenerator[RequestRecord]:
            try:
                async for event in events:
                    if isinstance(event, JsonDocumentStart):
                        raise ValueError("JSON document provided multiple input shapes")
                    yield event
            except (JsonDocumentError, OSError) as error:
                raise ValueError(f"Unable to read request input: {error}") from error

        async with aclosing(records()) as source:
            yield start.is_batch, source


def read_input(file_in: Path) -> bytes:
    """Read request bytes from a file or standard input."""
    if file_in == Path("-"):
        return sys.stdin.buffer.read()
    return file_in.read_bytes()


def _detect_input_format(file_in: Path, data: bytes) -> InputFormat:
    if file_in.suffix.lower() == ".jsonl":
        return "jsonl"
    if file_in.suffix.lower() == ".json":
        return "json"
    stripped = data.strip()
    if stripped.startswith(b"["):
        return "json"
    if b"\n" in stripped:
        return "jsonl"
    return "json"


def parse_requests(
    data: bytes, *, input_format: InputFormat | None, file_in: Path
) -> tuple[list[RequestRecord], bool]:
    """Decode input records and return whether the input was a batch."""
    selected = input_format or _detect_input_format(file_in, data)

    async def chunks() -> AsyncIterator[bytes]:
        yield data

    async def decode() -> tuple[list[RequestRecord], bool]:
        if selected == "jsonl":
            return [record async for record in decode_jsonl_records(chunks())], True
        records: list[RequestRecord] = []
        is_batch = False
        async for event in decode_json_document(chunks()):
            if isinstance(event, JsonDocumentStart):
                is_batch = event.is_batch
            else:
                records.append(event)
        return records, is_batch

    return asyncio.run(decode())
