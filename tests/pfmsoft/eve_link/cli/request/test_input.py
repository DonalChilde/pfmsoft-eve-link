"""Tests for incremental CLI request input."""

import asyncio
import os
from pathlib import Path
from types import SimpleNamespace

import pytest

import pfmsoft.eve_link.cli.request.input as request_input
from pfmsoft.eve_link.json_input import JsonDocumentError, JsonDocumentStart
from pfmsoft.eve_link.request_decoding import DecodedRequest


@pytest.mark.skipif(os.name != "posix", reason="POSIX pipe readiness")
def test_jsonl_stdin_read_can_be_cancelled_without_closing_stdin(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A pending pipe read is cancellable and leaves caller-owned stdin open."""

    async def scenario() -> None:
        read_fd, write_fd = os.pipe()
        with os.fdopen(read_fd, "rb", buffering=0) as source:
            monkeypatch.setattr(
                request_input.sys, "stdin", SimpleNamespace(buffer=source)
            )
            try:
                os.write(write_fd, b'{"operation_id":"GetStatus"}\n')
                records = request_input.stream_jsonl_requests(Path("-"))
                first = await asyncio.wait_for(anext(records), timeout=1)
                assert isinstance(first, DecodedRequest)
                pending = asyncio.create_task(anext(records))
                await asyncio.sleep(0)
                pending.cancel()
                with pytest.raises(asyncio.CancelledError):
                    await asyncio.wait_for(pending, timeout=1)
                await records.aclose()
                assert not source.closed
            finally:
                os.close(write_fd)

    asyncio.run(scenario())


def test_jsonl_file_stream_retains_known_record_count(tmp_path: Path) -> None:
    """Regular JSONL files expose a count without buffering request records."""
    source_path = tmp_path / "requests.jsonl"
    source_path.write_text(
        '{"operation_id":"GetStatus"}\n{"operation_id":"GetStatus"}\n',
        encoding="utf-8",
    )

    source = request_input.stream_jsonl_requests(source_path)
    assert isinstance(source, request_input.SizedAsyncStream)
    assert len(source) == 2

    async def consume() -> list[object]:
        return [record async for record in source]

    assert len(asyncio.run(consume())) == 2


def test_json_file_count_is_known_without_buffering_records(tmp_path: Path) -> None:
    """Regular JSON batches are counted as one whole document."""
    source_path = tmp_path / "requests.json"
    source_path.write_text(
        '[{"operation_id":"GetStatus"},{"operation_id":"GetStatus"}]',
        encoding="utf-8",
    )

    assert request_input.regular_json_request_count(source_path) == 2


@pytest.mark.skipif(os.name != "posix", reason="POSIX pipe readiness")
def test_json_document_streams_before_eof_and_reports_late_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Document shape and records arrive before EOF; later syntax errors propagate."""

    async def scenario() -> None:
        read_fd, write_fd = os.pipe()
        with os.fdopen(read_fd, "rb", buffering=0) as source:
            monkeypatch.setattr(
                request_input.sys, "stdin", SimpleNamespace(buffer=source)
            )
            try:
                os.write(write_fd, b'[{"operation_id":"GetStatus"},')
                events = request_input.stream_json_document(Path("-"))
                assert await asyncio.wait_for(anext(events), timeout=1) == (
                    JsonDocumentStart(is_batch=True)
                )
                assert isinstance(
                    await asyncio.wait_for(anext(events), timeout=1), DecodedRequest
                )
                os.write(write_fd, b"]")
                with pytest.raises(JsonDocumentError):
                    await asyncio.wait_for(anext(events), timeout=1)
                await events.aclose()
                assert not source.closed
            finally:
                os.close(write_fd)

    asyncio.run(scenario())
