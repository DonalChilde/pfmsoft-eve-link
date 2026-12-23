"""Tests for incremental CLI result consumption."""

import asyncio
import io
import json
from pathlib import Path

import pytest

from pfmsoft.eve_link.api import EveLink
from pfmsoft.eve_link.blocking import BlockingOperationCancelled
from pfmsoft.eve_link.cli.request import output
from pfmsoft.eve_link.models import EsiRequest, EsiResult
from pfmsoft.eve_link.progress import ProgressSnapshot
from pfmsoft.eve_link.protocols import HttpRequest, HttpResponse
from tests.pfmsoft.eve_link.settings_helpers import make_settings


def test_result_progress_uses_job_snapshot(tmp_path: Path) -> None:
    """CLI progress reflects job completion rather than delivery count."""

    async def scenario() -> None:
        finished = asyncio.Event()

        class Transport:
            calls = 0

            async def send(self, request: HttpRequest) -> HttpResponse:
                self.calls += 1
                if self.calls == 2:
                    finished.set()
                return HttpResponse(status=200, data=None)

            async def close(self) -> None:
                pass

        settings = make_settings(application_directory=tmp_path)
        async with EveLink(settings=settings, transport=Transport()) as eve_link:
            job = eve_link.run(
                [EsiRequest(operation_id="a"), EsiRequest(operation_id="b")]
            )
            await asyncio.wait_for(finished.wait(), timeout=1)
            assert job.progress.completed == 2
            snapshots: list[ProgressSnapshot] = []
            writer = output.ResultWriter(
                stream=io.StringIO(), output_format="jsonl", is_batch=True, indent=None
            )
            async with job:
                await output.consume_results(
                    job, writer=writer, update_progress=snapshots.append
                )
            assert [snapshot.completed for snapshot in snapshots] == [2, 2]
            assert [snapshot.total for snapshot in snapshots] == [2, 2]

    asyncio.run(scenario())


def test_cancelled_consumer_drains_completed_and_cancelled_results(
    tmp_path: Path,
) -> None:
    """Cancellation retains finished results and waits for in-flight cleanup."""

    async def scenario() -> None:
        started = asyncio.Event()
        written = asyncio.Event()
        stopped = asyncio.Event()

        class Transport:
            calls = 0

            async def send(self, request: HttpRequest) -> HttpResponse:
                self.calls += 1
                if self.calls == 1:
                    return HttpResponse(status=200, data={"ok": True})
                started.set()
                try:
                    await asyncio.Event().wait()
                finally:
                    stopped.set()
                return HttpResponse(status=200, data=None)

            async def close(self) -> None:
                pass

        settings = make_settings(
            application_directory=tmp_path,
            max_in_flight=10,
            starts_per_minute=600,
            log_level="INFO",
        )
        async with EveLink(settings=settings, transport=Transport()) as eve_link:
            job = eve_link.run(
                [EsiRequest(operation_id="a"), EsiRequest(operation_id="b")]
            )
            stream = io.StringIO()
            writer = output.ResultWriter(
                stream=stream, output_format="jsonl", is_batch=True, indent=None
            )

            def on_progress(snapshot: ProgressSnapshot) -> None:
                if snapshot.completed:
                    written.set()

            async with job:
                consumer = asyncio.create_task(
                    output.consume_results(
                        job, writer=writer, update_progress=on_progress
                    )
                )
                await asyncio.wait_for(started.wait(), timeout=1)
                await asyncio.wait_for(written.wait(), timeout=1)
                consumer.cancel()
                summary = await asyncio.wait_for(consumer, timeout=1)

            records = [json.loads(line) for line in stream.getvalue().splitlines()]
            assert summary.cancelled
            assert [record["input_index"] for record in records] == [0, 1]
            assert records[0]["result"]["status"] == "success"
            assert records[1]["result"]["error"]["code"] == "cancelled"
            assert stopped.is_set()

    asyncio.run(scenario())


@pytest.mark.parametrize("failure", ["cleanup", "output"])
def test_cancelled_consumer_reports_failures_during_drain(
    tmp_path: Path, failure: str
) -> None:
    """Cleanup failures are reported and output failures are not suppressed."""

    async def scenario() -> None:
        started = asyncio.Event()
        written = asyncio.Event()

        class Transport:
            calls = 0

            async def send(self, request: HttpRequest) -> HttpResponse:
                self.calls += 1
                if self.calls == 1:
                    return HttpResponse(status=200, data=None)
                started.set()
                try:
                    await asyncio.Event().wait()
                except asyncio.CancelledError:
                    if failure == "cleanup":
                        raise BlockingOperationCancelled(
                            "transport", "OSError"
                        ) from None
                    raise
                return HttpResponse(status=200, data=None)

            async def close(self) -> None:
                pass

        class Writer(output.ResultWriter):
            def write(self, result: EsiResult) -> None:
                if failure == "output" and result.input_index == 1:
                    raise OSError("output failed")
                super().write(result)

        settings = make_settings(
            application_directory=tmp_path,
            max_in_flight=10,
            starts_per_minute=600,
            log_level="INFO",
        )
        async with EveLink(settings=settings, transport=Transport()) as eve_link:
            job = eve_link.run(
                [EsiRequest(operation_id="a"), EsiRequest(operation_id="b")]
            )
            writer = Writer(
                stream=io.StringIO(), output_format="jsonl", is_batch=True, indent=None
            )

            def on_progress(snapshot: ProgressSnapshot) -> None:
                if snapshot.completed:
                    written.set()

            async with job:
                consumer = asyncio.create_task(
                    output.consume_results(
                        job, writer=writer, update_progress=on_progress
                    )
                )
                await asyncio.wait_for(started.wait(), timeout=1)
                await asyncio.wait_for(written.wait(), timeout=1)
                consumer.cancel()
                if failure == "output":
                    with pytest.raises(OSError, match="output failed"):
                        await asyncio.wait_for(consumer, timeout=1)
                else:
                    summary = await asyncio.wait_for(consumer, timeout=1)
                    assert summary.cancelled
                    assert summary.error is not None
                    assert "transport failed during cancellation" in str(summary.error)

    asyncio.run(scenario())
