"""Decode buffered CLI request input with its original document shape."""

import asyncio
import sys
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Literal

from pfmsoft.eve_link.json_input import JsonDocumentStart, decode_json_document
from pfmsoft.eve_link.request_decoding import (
    DecodedRequest,
    InvalidRequestRecord,
    decode_jsonl_records,
)

type InputFormat = Literal["json", "jsonl"]
type RequestRecord = DecodedRequest | InvalidRequestRecord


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
