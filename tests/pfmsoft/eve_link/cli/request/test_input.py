"""Tests for incremental CLI request input."""

import asyncio
import os
from pathlib import Path
from types import SimpleNamespace

import pytest

import pfmsoft.eve_link.cli.request.input as request_input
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
