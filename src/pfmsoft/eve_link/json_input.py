"""Incrementally frame JSON document input for the rewrite."""

import json
from collections.abc import AsyncGenerator, AsyncIterable
from dataclasses import dataclass
from enum import Enum, auto

from pfmsoft.eve_link.request_decoding import (
    DecodedRequest,
    InvalidRequestRecord,
    decode_request_record,
)


@dataclass(frozen=True, slots=True, kw_only=True)
class JsonDocumentStart:
    """The document's output shape, available before its first request."""

    is_batch: bool


class JsonDocumentError(ValueError):
    """The input is not a supported, syntactically valid JSON document."""


type JsonDocumentEvent = JsonDocumentStart | DecodedRequest | InvalidRequestRecord


class _State(Enum):
    START = auto()
    ARRAY_FIRST = auto()
    ARRAY_NEXT = auto()
    ARRAY_VALUE = auto()
    SINGLE = auto()
    END = auto()


def _invalid_constant(_: str) -> object:
    raise ValueError("Invalid JSON constant")


def _decode_framed_record(raw: bytes) -> DecodedRequest | InvalidRequestRecord:
    try:
        json.loads(raw.decode("utf-8"), parse_constant=_invalid_constant)
    except UnicodeDecodeError, ValueError, RecursionError:
        valid = False
    else:
        valid = True
    if not valid:
        raise JsonDocumentError("Invalid JSON document")
    return decode_request_record(raw)


class _JsonFramer:
    """Recognize record boundaries while leaving JSON validation to the decoder."""

    def __init__(self) -> None:
        self._state = _State.START
        self._record = bytearray()
        self._closers: list[int] = []
        self._in_string = False
        self._escaped = False

    def consume(self, byte: int) -> JsonDocumentEvent | None:
        """Consume one byte and return an event when a boundary is reached."""
        match self._state:
            case _State.START:
                if byte in b" \t\r\n":
                    return None
                if byte == ord("["):
                    self._state = _State.ARRAY_FIRST
                    return JsonDocumentStart(is_batch=True)
                if byte == ord("{"):
                    self._state = _State.SINGLE
                    self._record.append(byte)
                    self._closers.append(ord("}"))
                    return JsonDocumentStart(is_batch=False)
                raise JsonDocumentError("JSON document must be an object or array")
            case _State.ARRAY_FIRST | _State.ARRAY_NEXT:
                if byte in b" \t\r\n":
                    return None
                if byte == ord("]") and self._state == _State.ARRAY_FIRST:
                    self._state = _State.END
                    return None
                if byte in b",]":
                    raise JsonDocumentError("Invalid JSON document")
                self._state = _State.ARRAY_VALUE
                return self._consume_value(byte)
            case _State.ARRAY_VALUE | _State.SINGLE:
                return self._consume_value(byte)
            case _State.END:
                if byte not in b" \t\r\n":
                    raise JsonDocumentError("Invalid JSON document")
                return None

    def _consume_value(self, byte: int) -> JsonDocumentEvent | None:
        if (
            self._state == _State.ARRAY_VALUE
            and not self._in_string
            and not self._closers
            and byte in b",]"
        ):
            event = self._finish_record()
            self._state = _State.ARRAY_NEXT if byte == ord(",") else _State.END
            return event

        self._record.append(byte)
        if self._in_string:
            if self._escaped:
                self._escaped = False
            elif byte == ord("\\"):
                self._escaped = True
            elif byte == ord('"'):
                self._in_string = False
        elif byte == ord('"'):
            self._in_string = True
        elif byte == ord("{"):
            self._closers.append(ord("}"))
        elif byte == ord("["):
            self._closers.append(ord("]"))
        elif byte in b"}]":
            if not self._closers or self._closers.pop() != byte:
                raise JsonDocumentError("Invalid JSON document")
            if self._state == _State.SINGLE and not self._closers:
                event = self._finish_record()
                self._state = _State.END
                return event
        return None

    def _finish_record(self) -> DecodedRequest | InvalidRequestRecord:
        raw = bytes(self._record)
        self._record.clear()
        return _decode_framed_record(raw)

    def finish(self) -> None:
        """Reject incomplete or missing documents at the end of the source."""
        if self._state != _State.END:
            raise JsonDocumentError("Invalid JSON document")


async def decode_json_document(
    chunks: AsyncIterable[bytes],
) -> AsyncGenerator[JsonDocumentEvent]:
    """Decode a single object or array from a caller-owned async byte stream.

    Yield the document shape first, then records in input order. Malformed JSON
    raises JsonDocumentError, potentially after records have been yielded; source
    errors propagate. The caller assigns indexes, handles invocation failures, and
    owns the source. Only the current record and source chunk are buffered, so
    callers should keep chunks bounded.
    """
    framer = _JsonFramer()
    async for chunk in chunks:
        for byte in chunk:
            event = framer.consume(byte)
            if event is not None:
                yield event
    framer.finish()
