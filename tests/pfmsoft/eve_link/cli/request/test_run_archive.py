"""Tests for archiving `run` command results."""

import asyncio
import json
import os
import subprocess
import sys
import textwrap
import zipfile
from collections.abc import AsyncIterator, Callable
from functools import partial
from pathlib import Path
from typing import Any

import pytest
from typer.testing import CliRunner

import pfmsoft.eve_link.cli.request.run as run_command
from pfmsoft.eve_link import factory
from pfmsoft.eve_link.cli.request import archive as archive_module
from pfmsoft.eve_link.cli.request.output import ResultSummary
from pfmsoft.eve_link.cli.request.run import app
from pfmsoft.eve_link.models import EsiRequest
from pfmsoft.eve_link.protocols import HttpRequest, HttpResponse
from pfmsoft.eve_link.settings import SETTINGS_KEY, EveLinkSettings


class _NetworkTransport:
    """Provide deterministic responses at the HTTP boundary."""

    def __init__(self) -> None:
        self.calls = 0
        self.statuses: list[int] = []
        self.delay_first = False
        self.received_at: str | None = None
        self.headers: dict[str, str] = {}

    async def send(self, request: HttpRequest) -> HttpResponse:
        """Return the configured response for a request."""
        del request
        self.calls += 1
        call = self.calls
        if self.delay_first and call == 1:
            await asyncio.sleep(0.05)
        status = self.statuses[call - 1] if call <= len(self.statuses) else 200
        return HttpResponse(
            status=status,
            data={"call": call},
            received_at=self.received_at,
            headers=self.headers,
        )

    async def close(self) -> None:
        """Close the mock transport."""


@pytest.fixture
def run_services(
    cli_settings: EveLinkSettings, monkeypatch: pytest.MonkeyPatch
) -> tuple[CliRunner, _NetworkTransport]:
    """Provide an isolated CLI context and mocked network transport."""
    runner = CliRunner()
    transport = _NetworkTransport()
    monkeypatch.setattr(
        runner, "invoke", partial(runner.invoke, obj={SETTINGS_KEY: cli_settings})
    )
    monkeypatch.setattr(factory, "HttpTransportAdapter", lambda **_kwargs: transport)
    return runner, transport


def _read_archive(path: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Read the manifest and result envelopes from a run archive."""
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        assert len(names) == 2
        assert "manifest.json" in names
        manifest = json.loads(archive.read("manifest.json"))
        member = manifest["result_member"]
        assert member in names
        contents = archive.read(member).decode("utf-8")
    if member == "results.json":
        results = [json.loads(contents)]
    else:
        results = [json.loads(line) for line in contents.splitlines()]
    return manifest, results


@pytest.mark.parametrize(
    ("payload", "input_format", "expected_single"),
    [
        ('{"operation_id":"GetStatus"}', "json", True),
        ('[{"operation_id":"GetStatus"}]', "json", False),
        ('{"operation_id":"GetStatus"}\n', "jsonl", False),
    ],
    ids=["single-object", "one-item-array", "one-line-jsonl"],
)
def test_single_result_uses_json_member_and_preserves_envelope(
    tmp_path: Path,
    run_services: tuple[CliRunner, _NetworkTransport],
    payload: str,
    input_format: str,
    expected_single: bool,
) -> None:
    """One actual result uses JSON regardless of the input's shape."""
    runner, _transport = run_services
    archive = tmp_path / "results.zip"
    result = runner.invoke(
        app,
        [
            "--quiet",
            "--input-format",
            input_format,
            "--archive",
            str(archive),
        ],
        input=payload,
    )

    assert result.exit_code == 0, result.stderr
    normal = json.loads(result.stdout)
    expected_envelope = normal if expected_single else normal[0]
    manifest, records = _read_archive(archive)
    assert manifest == {
        "version": 1,
        "status": "complete",
        "result_member": "results.json",
        "result_count": 1,
        "invalid_count": 0,
        "error_count": 0,
    }
    assert records == [expected_envelope]
    assert result.stderr == ""


def test_details_are_archived_with_stdout_envelope(
    tmp_path: Path,
    run_services: tuple[CliRunner, _NetworkTransport],
) -> None:
    """The archive mirrors the detailed envelope emitted to stdout."""
    runner, _transport = run_services
    archive = tmp_path / "detailed.zip"
    result = runner.invoke(
        app,
        [
            "--quiet",
            "--details",
            "--input-format",
            "json",
            "--indent",
            "2",
            "--archive",
            str(archive),
        ],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0, result.stderr
    output_envelope = json.loads(result.stdout)
    manifest, records = _read_archive(archive)
    assert "details" in output_envelope["result"]
    assert records == [output_envelope]
    assert manifest["result_count"] == 1
    assert result.stderr == ""


def test_archive_and_stdout_preserve_precise_utc_timestamps(
    tmp_path: Path, run_services: tuple[CliRunner, _NetworkTransport]
) -> None:
    """CLI and archive results share canonical nanosecond timestamps."""
    runner, transport = run_services
    transport.received_at = "2026-01-01T02:00:00.123456789+02:00"
    transport.headers = {"Cache-Control": "max-age=60"}
    archive = tmp_path / "timestamps.zip"
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json", "--archive", str(archive)],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0, result.stderr
    normal = json.loads(result.stdout)
    _, records = _read_archive(archive)
    assert records == [normal]
    assert normal["result"]["received_at"] == "2026-01-01T00:00:00.123456789Z"
    assert normal["result"]["expires_at"] == "2026-01-01T00:01:00.123456789Z"


def test_unknown_length_jsonl_archives_completion_order_and_correlation(
    tmp_path: Path,
    run_services: tuple[CliRunner, _NetworkTransport],
) -> None:
    """A streamed batch archives compact JSONL in the same completion order."""
    runner, transport = run_services
    transport.delay_first = True
    archive = tmp_path / "batch.zip"
    result = runner.invoke(
        app,
        [
            "--quiet",
            "--input-format",
            "jsonl",
            "--output-format",
            "jsonl",
            "--archive",
            str(archive),
        ],
        input=('{"operation_id":"GetStatus"}\n{"operation_id":"GetStatus"}\n'),
    )

    assert result.exit_code == 0, result.stderr
    normal_records = [json.loads(line) for line in result.stdout.splitlines()]
    manifest, archived_records = _read_archive(archive)
    assert manifest["status"] == "complete"
    assert manifest["result_member"] == "results.jsonl"
    assert manifest["result_count"] == 2
    assert sorted(record["input_index"] for record in normal_records) == [0, 1]
    assert archived_records == normal_records


def test_empty_successful_batch_has_empty_jsonl_member(
    tmp_path: Path,
    run_services: tuple[CliRunner, _NetworkTransport],
) -> None:
    """An empty batch still produces a complete archive with JSONL results."""
    runner, transport = run_services
    archive = tmp_path / "empty.zip"
    result = runner.invoke(
        app,
        [
            "--quiet",
            "--input-format",
            "jsonl",
            "--output-format",
            "jsonl",
            "--archive",
            str(archive),
        ],
        input="",
    )

    assert result.exit_code == 0, result.stderr
    assert result.stdout == ""
    assert transport.calls == 0
    manifest, records = _read_archive(archive)
    assert manifest["status"] == "complete"
    assert manifest["result_member"] == "results.jsonl"
    assert manifest["result_count"] == 0
    assert manifest["invalid_count"] == 0
    assert manifest["error_count"] == 0
    assert records == []


def test_mixed_request_results_keep_envelopes_and_error_counts(
    tmp_path: Path,
    run_services: tuple[CliRunner, _NetworkTransport],
) -> None:
    """Invalid and HTTP-failed envelopes remain failures in the archive."""
    runner, transport = run_services
    transport.statuses = [200, 400]
    archive = tmp_path / "mixed.zip"
    result = runner.invoke(
        app,
        [
            "--quiet",
            "--input-format",
            "jsonl",
            "--archive",
            str(archive),
        ],
        input=(
            '{"operation_id":"GetStatus"}\n'
            '{"operation_id":"NotInSchema"}\n'
            '{"operation_id":"GetStatus"}\n'
        ),
    )

    assert result.exit_code == 1
    normal_records = json.loads(result.stdout)
    manifest, archived_records = _read_archive(archive)
    assert {record["result"]["status"] for record in archived_records} == {
        "success",
        "invalid",
        "error",
    }
    assert archived_records == normal_records
    assert manifest["result_count"] == 3
    assert manifest["invalid_count"] == 1
    assert manifest["error_count"] == 1
    assert "2 requests failed" in result.stderr


def test_job_level_input_error_archives_results_as_partial(
    tmp_path: Path,
    run_services: tuple[CliRunner, _NetworkTransport],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A source failure after a result preserves available envelopes."""
    runner, transport = run_services
    archive = tmp_path / "partial-input.zip"

    async def broken_source(_source: Path) -> AsyncIterator[EsiRequest]:
        yield EsiRequest(operation_id="GetStatus")
        await asyncio.sleep(0.05)
        raise ValueError("input stream failed")

    monkeypatch.setattr(
        run_command, "stream_jsonl_requests", lambda _source: broken_source(Path("-"))
    )
    result = runner.invoke(
        app,
        [
            "--quiet",
            "--input-format",
            "jsonl",
            "--archive",
            str(archive),
        ],
        input='{"operation_id":"GetStatus"}\n',
    )

    assert result.exit_code == 1
    assert transport.calls == 1
    assert "input stream failed" in result.stderr
    manifest, records = _read_archive(archive)
    assert manifest["status"] == "partial"
    assert manifest["result_count"] == len(records) == 1
    assert records[0]["input_index"] == 0


@pytest.mark.parametrize("alias", ["same", "symlink", "hardlink"])
def test_archive_refuses_input_alias_before_request_execution(
    tmp_path: Path,
    run_services: tuple[CliRunner, _NetworkTransport],
    alias: str,
) -> None:
    """An archive cannot overwrite or alias the input, even with overwrite."""
    runner, transport = run_services
    source = tmp_path / "requests.json"
    source.write_text('{"operation_id":"GetStatus"}', encoding="utf-8")
    archive = source
    if alias == "symlink":
        archive = tmp_path / "archive-link.zip"
        archive.symlink_to(source)
    elif alias == "hardlink":
        archive = tmp_path / "archive-hardlink.zip"
        os.link(source, archive)

    result = runner.invoke(
        app,
        [
            "--quiet",
            "--from",
            str(source),
            "--archive",
            str(archive),
            "--overwrite",
        ],
    )

    assert result.exit_code != 0
    assert transport.calls == 0
    assert source.read_text(encoding="utf-8") == '{"operation_id":"GetStatus"}'


@pytest.mark.parametrize("alias", ["same", "symlink", "hardlink"])
def test_archive_refuses_normal_output_collision_before_execution(
    tmp_path: Path,
    run_services: tuple[CliRunner, _NetworkTransport],
    alias: str,
) -> None:
    """The archive and normal file output must be distinct destinations."""
    runner, transport = run_services
    destination = tmp_path / "same.json"
    archive = destination
    if alias != "same":
        destination.write_text("existing output", encoding="utf-8")
        archive = tmp_path / "alias.zip"
        if alias == "symlink":
            archive.symlink_to(destination)
        else:
            os.link(destination, archive)
    result = runner.invoke(
        app,
        [
            "--quiet",
            "--input-format",
            "json",
            "--to",
            str(destination),
            "--archive",
            str(archive),
            "--overwrite",
        ],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code != 0
    assert transport.calls == 0
    if alias == "same":
        assert not destination.exists()
    else:
        assert destination.read_text(encoding="utf-8") == "existing output"


def test_overwrite_replaces_existing_archive(
    tmp_path: Path,
    run_services: tuple[CliRunner, _NetworkTransport],
) -> None:
    """The existing overwrite option applies to the archive destination."""
    runner, _transport = run_services
    archive = tmp_path / "results.zip"
    archive.write_bytes(b"old archive")
    result = runner.invoke(
        app,
        [
            "--quiet",
            "--input-format",
            "json",
            "--archive",
            str(archive),
            "--overwrite",
        ],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0, result.stderr
    manifest, records = _read_archive(archive)
    assert manifest["result_count"] == 1
    assert records[0]["result"]["status"] == "success"


def test_normal_output_failure_does_not_publish_archive(
    tmp_path: Path,
    run_services: tuple[CliRunner, _NetworkTransport],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A failure while writing normal results prevents archive publication."""
    runner, _transport = run_services
    archive = tmp_path / "results.zip"

    def fail_write(*_args: object, **_kwargs: object) -> None:
        raise OSError("normal output failed")

    monkeypatch.setattr(run_command.ResultWriter, "write", fail_write)
    result = runner.invoke(
        app,
        [
            "--quiet",
            "--input-format",
            "json",
            "--archive",
            str(archive),
        ],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 1
    assert "normal output failed" in result.stderr
    assert not archive.exists()


@pytest.mark.parametrize("failure", ["staging", "serialization", "finalization"])
def test_archive_failures_preserve_normal_output(
    tmp_path: Path,
    run_services: tuple[CliRunner, _NetworkTransport],
    monkeypatch: pytest.MonkeyPatch,
    failure: str,
) -> None:
    """Archive errors do not stop normal result consumption or file publication."""
    runner, _transport = run_services
    archive = tmp_path / "results.zip"
    normal = tmp_path / "results.json"

    def fail(*_args: object, **_kwargs: object) -> None:
        raise OSError(f"{failure} failed")

    if failure == "staging":
        monkeypatch.setattr(archive_module.tempfile, "TemporaryFile", fail)
    elif failure == "serialization":
        original = archive_module.json.dumps
        calls = 0

        def fail_first(*args: object, **kwargs: object) -> str:
            nonlocal calls
            if kwargs.get("separators") == (",", ":"):
                calls += 1
                if calls == 2:
                    raise ValueError("serialization failed")
            return original(*args, **kwargs)

        monkeypatch.setattr(archive_module.json, "dumps", fail_first)
    else:
        monkeypatch.setattr(archive_module.zipfile, "ZipFile", fail)

    result = runner.invoke(
        app,
        [
            "--quiet",
            "--input-format",
            "jsonl",
            "--to",
            str(normal),
            "--archive",
            str(archive),
        ],
        input=(
            '{"operation_id":"GetStatus"}\n'
            '{"operation_id":"GetStatus"}\n'
            '{"operation_id":"GetStatus"}\n'
        ),
    )

    assert result.exit_code == 1
    assert f"{failure} failed" in result.stderr
    assert len(json.loads(normal.read_text(encoding="utf-8"))) == 3
    assert not archive.exists()
    assert not list(tmp_path.glob(".*.tmp"))


def test_publication_time_input_alias_is_rejected(
    tmp_path: Path,
    run_services: tuple[CliRunner, _NetworkTransport],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Recheck links created after preflight before publishing the archive."""
    runner, transport = run_services
    source = tmp_path / "requests.json"
    source.write_text('{"operation_id":"GetStatus"}', encoding="utf-8")
    archive = tmp_path / "results.zip"
    normal = tmp_path / "normal.json"
    send = transport.send

    async def create_alias(request: HttpRequest) -> HttpResponse:
        os.link(source, archive)
        return await send(request)

    monkeypatch.setattr(transport, "send", create_alias)
    result = runner.invoke(
        app,
        [
            "--quiet",
            "--from",
            str(source),
            "--to",
            str(normal),
            "--archive",
            str(archive),
            "--overwrite",
        ],
    )

    assert result.exit_code == 1
    assert "Unable to save archive" in result.stderr
    assert source.read_text(encoding="utf-8") == '{"operation_id":"GetStatus"}'
    assert os.path.samefile(source, archive)
    assert json.loads(normal.read_text(encoding="utf-8"))["input_index"] == 0


@pytest.mark.parametrize("outcome", ["cancelled", "error"])
def test_interruption_before_first_result_does_not_publish_archive(
    tmp_path: Path,
    run_services: tuple[CliRunner, _NetworkTransport],
    monkeypatch: pytest.MonkeyPatch,
    outcome: str,
) -> None:
    """A cancellation or job error without results does not make an archive."""
    runner, _transport = run_services
    archive = tmp_path / "empty-partial.zip"
    if outcome == "cancelled":

        async def cancel_before_result(*_args: Any, **_kwargs: Any) -> ResultSummary:
            return ResultSummary(cancelled=True)

        monkeypatch.setattr(run_command, "consume_results", cancel_before_result)
    else:

        async def broken_source(_source: Path) -> AsyncIterator[EsiRequest]:
            if _source == Path("-"):
                raise ValueError("input stream failed")
            yield EsiRequest(operation_id="GetStatus")

        monkeypatch.setattr(run_command, "stream_jsonl_requests", broken_source)
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "jsonl", "--archive", str(archive)],
        input="",
    )

    assert result.exit_code == (130 if outcome == "cancelled" else 1)
    assert not archive.exists()


def test_archive_uses_redacted_envelopes(
    tmp_path: Path,
    run_services: tuple[CliRunner, _NetworkTransport],
) -> None:
    """The archive does not reveal rejected authorization header values."""
    runner, _transport = run_services
    archive = tmp_path / "redacted.zip"
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json", "--archive", str(archive)],
        input=(
            '{"operation_id":"GetStatus","header_parameters":'
            '{"Authorization":"Bearer secret-token"}}'
        ),
    )

    assert result.exit_code == 1
    manifest, records = _read_archive(archive)
    assert manifest["invalid_count"] == 1
    assert "secret-token" not in json.dumps(records)
    assert "secret-token" not in result.stdout + result.stderr


def test_archive_omits_unsafe_response_headers(
    tmp_path: Path,
    run_services: tuple[CliRunner, _NetworkTransport],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Detailed archived responses exclude unsafe response headers."""
    runner, transport = run_services
    archive = tmp_path / "response.zip"

    async def send(_request: HttpRequest) -> HttpResponse:
        return HttpResponse(
            status=200,
            data={"ok": True},
            headers={
                "Authorization": "Bearer secret-token",
                "Set-Cookie": "secret-cookie",
            },
        )

    monkeypatch.setattr(transport, "send", send)
    result = runner.invoke(
        app,
        ["--quiet", "--details", "--input-format", "json", "--archive", str(archive)],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0, result.stderr
    _manifest, records = _read_archive(archive)
    assert records == [json.loads(result.stdout)]
    assert "secret-token" not in json.dumps(records)
    assert "secret-cookie" not in json.dumps(records)


def test_run_help_describes_archive(
    run_services: tuple[CliRunner, _NetworkTransport],
) -> None:
    """Rendered help exposes the option and its privacy and partial-run limits."""
    runner, _transport = run_services
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "--archive" in result.stdout
    assert "not encrypted" in result.stdout
    assert "partial archive" in result.stdout


@pytest.mark.parametrize("failure", ["archive", "normal"])
def test_publication_failure_overrides_cancellation(
    tmp_path: Path,
    run_services: tuple[CliRunner, _NetworkTransport],
    monkeypatch: pytest.MonkeyPatch,
    failure: str,
) -> None:
    """Either publication error takes precedence over cancellation status."""
    runner, _transport = run_services
    archive = tmp_path / "results.zip"
    normal = tmp_path / "results.json"
    original_consume = run_command.consume_results
    original_replace = os.replace

    async def cancel_after_results(*args: Any, **kwargs: Any) -> ResultSummary:
        summary = await original_consume(*args, **kwargs)
        summary.cancelled = True
        return summary

    def fail_publication(
        source: str | os.PathLike[str], destination: str | os.PathLike[str]
    ) -> None:
        if Path(destination) == (archive if failure == "archive" else normal):
            raise OSError(f"{failure} publication failed")
        original_replace(source, destination)

    monkeypatch.setattr(run_command, "consume_results", cancel_after_results)
    monkeypatch.setattr(os, "replace", fail_publication)
    result = runner.invoke(
        app,
        [
            "--quiet",
            "--input-format",
            "json",
            "--to",
            str(normal),
            "--archive",
            str(archive),
            "--overwrite",
        ],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 1
    assert f"{failure} publication failed" in result.stderr
    assert archive.exists() is (failure == "normal")
    assert normal.exists() is (failure == "archive")
    if archive.exists():
        manifest, _records = _read_archive(archive)
        assert manifest["status"] == "partial"


@pytest.mark.parametrize("destination", ["dash", "directory", "existing"])
def test_invalid_archive_destination_is_rejected_before_execution(
    tmp_path: Path,
    run_services: tuple[CliRunner, _NetworkTransport],
    destination: str,
) -> None:
    """Reject invalid archive destinations before starting requests."""
    runner, transport = run_services
    archive = tmp_path / "existing.zip"
    if destination == "existing":
        archive.write_bytes(b"existing")
    elif destination == "directory":
        archive = tmp_path
    else:
        archive = Path("-")
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json", "--archive", str(archive)],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 1
    assert transport.calls == 0
    if destination == "existing":
        assert archive.read_bytes() == b"existing"


@pytest.mark.skipif(os.name != "posix", reason="POSIX file modes")
def test_archive_is_private(
    tmp_path: Path,
    run_services: tuple[CliRunner, _NetworkTransport],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The staged files and published ZIP are private by POSIX file mode."""
    runner, _transport = run_services
    archive = tmp_path / "results.zip"
    temporary_file = archive_module.tempfile.TemporaryFile
    named_temporary_file = archive_module.tempfile.NamedTemporaryFile
    modes: list[int] = []

    def watch_temporary(*args: Any, **kwargs: Any) -> Any:
        stream = temporary_file(*args, **kwargs)
        modes.append(os.fstat(stream.fileno()).st_mode & 0o777)
        return stream

    def watch_named(*args: Any, **kwargs: Any) -> Any:
        stream = named_temporary_file(*args, **kwargs)
        modes.append(os.fstat(stream.fileno()).st_mode & 0o777)
        return stream

    monkeypatch.setattr(archive_module.tempfile, "TemporaryFile", watch_temporary)
    monkeypatch.setattr(archive_module.tempfile, "NamedTemporaryFile", watch_named)
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json", "--archive", str(archive)],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0, result.stderr
    assert modes == [0o600, 0o600]
    assert archive.stat().st_mode & 0o777 == 0o600


@pytest.mark.parametrize(
    "fail_archive", [False, True], ids=["publish", "archive-fails"]
)
def test_archive_publication_precedes_normal_file_and_isolated_on_failure(
    tmp_path: Path,
    run_services: tuple[CliRunner, _NetworkTransport],
    monkeypatch: pytest.MonkeyPatch,
    fail_archive: bool,
) -> None:
    """Publish the archive first and still publish normal output after failure."""
    runner, _transport = run_services
    archive = tmp_path / "results.zip"
    normal_output = tmp_path / "results.json"
    publications: list[Path] = []
    original_replace = os.replace
    original_link = os.link

    def observe_destination(
        source: str | os.PathLike[str],
        destination: str | os.PathLike[str],
        operation: Callable[[str | os.PathLike[str], str | os.PathLike[str]], None],
    ) -> None:
        destination_path = Path(destination)
        if destination_path in {archive, normal_output}:
            publications.append(destination_path)
            if fail_archive and destination_path == archive:
                raise OSError("archive publication failed")
        operation(source, destination)

    def tracked_replace(
        source: str | os.PathLike[str], destination: str | os.PathLike[str]
    ) -> None:
        observe_destination(source, destination, original_replace)

    def tracked_link(
        source: str | os.PathLike[str], destination: str | os.PathLike[str]
    ) -> None:
        observe_destination(source, destination, original_link)

    monkeypatch.setattr(os, "replace", tracked_replace)
    monkeypatch.setattr(os, "link", tracked_link)
    result = runner.invoke(
        app,
        [
            "--quiet",
            "--input-format",
            "json",
            "--to",
            str(normal_output),
            "--archive",
            str(archive),
            "--overwrite",
        ],
        input='{"operation_id":"GetStatus"}',
    )

    assert publications == [archive, normal_output]
    assert normal_output.exists()
    if fail_archive:
        assert result.exit_code == 1
        assert "archive publication failed" in result.stderr
        assert not archive.exists()
    else:
        assert result.exit_code == 0, result.stderr
        assert archive.exists()


@pytest.mark.skipif(os.name != "posix", reason="Uses POSIX SIGINT delivery")
def test_cancellation_publishes_partial_archive_with_available_results(
    tmp_path: Path,
) -> None:
    """Cancellation after work starts records the drained partial result set."""
    schema = tmp_path / "schema.json"
    schema.write_text(
        json.dumps(
            {
                "openapi": "3.1.0",
                "info": {"version": "2026-11-19"},
                "paths": {
                    "/status/": {
                        "get": {
                            "operationId": "GetStatus",
                            "responses": {"200": {"description": "ok"}},
                        }
                    }
                },
            }
        ),
        encoding="utf-8",
    )
    archive = tmp_path / "partial.zip"
    script = textwrap.dedent(
        """
        import asyncio
        import json
        import os
        import signal
        import sys
        from pathlib import Path

        from typer.testing import CliRunner
        from pfmsoft.eve_link.cli.request import run
        from pfmsoft.eve_link.protocols import HttpResponse
        from pfmsoft.eve_link.settings import SETTINGS_KEY, get_settings
        import pfmsoft.eve_link.factory as factory

        async def pause():
            asyncio.get_running_loop().call_later(
                0.1, os.kill, os.getpid(), signal.SIGINT
            )
            await asyncio.Event().wait()

        class Transport:
            def __init__(self, **kwargs):
                self.calls = 0

            async def send(self, request):
                self.calls += 1
                if self.calls == 2:
                    await pause()
                return HttpResponse(status=200, data={"ok": True})

            async def close(self):
                pass

        factory.HttpTransportAdapter = Transport
        settings = get_settings(Path(sys.argv[1]))
        result = CliRunner().invoke(
            run.app,
            ["--quiet", "--input-format", "jsonl", "--schema", sys.argv[2],
             "--archive", sys.argv[3]],
            input='{"operation_id":"GetStatus"}\\n{"operation_id":"GetStatus"}\\n',
            obj={SETTINGS_KEY: settings},
        )
        print(json.dumps({
            "exit_code": result.exit_code,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }))
        """
    )
    process = subprocess.run(
        [
            sys.executable,
            "-c",
            script,
            str(tmp_path / "app"),
            str(schema),
            str(archive),
        ],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )

    assert process.returncode == 0, process.stderr
    result = json.loads(process.stdout)
    assert result["exit_code"] == 130, result
    manifest, records = _read_archive(archive)
    assert manifest["status"] == "partial"
    assert manifest["result_count"] == len(records)
    assert manifest["result_count"] >= 1
    assert any(record["result"]["status"] == "success" for record in records)
    assert "cancelled" in result["stderr"].lower()
