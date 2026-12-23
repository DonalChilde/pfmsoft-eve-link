"""Tests for cancellation-safe blocking backend calls."""

import asyncio
import threading

import pytest

from pfmsoft.eve_link.blocking import BlockingOperationCancelled, run_blocking


@pytest.mark.parametrize("fails", [False, True])
def test_cancel_waits_for_started_blocking_work(fails: bool) -> None:
    """Cancellation waits for a worker and reports a failure without its details."""

    async def scenario() -> None:
        started = threading.Event()
        release = threading.Event()

        def operation() -> None:
            started.set()
            if not release.wait(timeout=5):
                raise TimeoutError("test worker was not released")
            if fails:
                raise OSError("sensitive backend details")

        task = asyncio.create_task(run_blocking("cache write", operation))
        assert await asyncio.to_thread(started.wait, 1)
        task.cancel()
        await asyncio.sleep(0)
        task.cancel()
        await asyncio.sleep(0)
        finished_early = task.done()
        release.set()
        error_type = BlockingOperationCancelled if fails else asyncio.CancelledError
        with pytest.raises(error_type) as caught:
            await task
        assert not finished_early
        if fails:
            assert "cache write" in str(caught.value)
            assert "OSError" in str(caught.value)
            assert "sensitive backend details" not in str(caught.value)

    asyncio.run(scenario())
