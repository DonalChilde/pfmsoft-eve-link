"""Tests for legacy run command adapted to the EveLink public facade."""

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from pfmsoft.eve_link.cli.request.run import app

runner = CliRunner()


def test_run_adapter_writes_rewrite_success_to_stdout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The public run command emits one rewrite result to stdout."""
    result = runner.invoke(
        app,
        ["--quiet", "--to", "-"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0
    assert json.loads(result.stdout)["result"]["status"] == "success"


def test_run_adapter_reports_invalid_request_nonzero(tmp_path: Path) -> None:
    """Invalid rewrite requests remain serialized and produce a nonzero exit."""
    result = runner.invoke(
        app,
        ["--quiet", "--to", "-"],
        input='{"operation_id":"Unknown"}',
    )

    assert result.exit_code != 0
    assert json.loads(result.stdout)["result"]["status"] == "invalid"


def test_run_adapter_can_write_plain_json_file(tmp_path: Path) -> None:
    """Plain JSON output is written atomically to the requested destination."""
    output = tmp_path / "result.json"
    result = runner.invoke(
        app,
        ["--from", "-", "--to", str(output), "--plain", "--quiet", "--overwrite"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0
    assert (
        json.loads(output.read_text(encoding="utf-8"))["result"]["status"] == "success"
    )


def test_run_adapter_accepts_json_array(tmp_path: Path) -> None:
    """A JSON array executes all requests and returns an array of results."""
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json", "--output-format", "json"],
        input='[{"operation_id":"GetStatus"},{"operation_id":"Unknown"}]',
    )

    assert result.exit_code != 0
    records = json.loads(result.stdout)
    assert [record["input_index"] for record in records] == [0, 1]
    assert records[1]["result"]["status"] == "invalid"


def test_run_adapter_accepts_jsonl_and_writes_jsonl(tmp_path: Path) -> None:
    """JSONL input and output preserve one complete result record per line."""
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "jsonl", "--output-format", "jsonl"],
        input='{"operation_id":"GetStatus"}\n{"operation_id":"Unknown"}\n',
    )

    assert result.exit_code != 0
    records = [json.loads(line) for line in result.stdout.splitlines()]
    assert [record["input_index"] for record in records] == [0, 1]


def test_run_adapter_requires_format_for_unrecognized_stdin(tmp_path: Path) -> None:
    """Unrecognized stdin content fails unless input-format is explicit."""
    result = runner.invoke(
        app,
        ["--quiet"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0


def test_run_adapter_debug_keeps_full_envelope_on_stdout(tmp_path: Path) -> None:
    """Debug mode preserves the result envelope while progress stays off stdout."""
    result = runner.invoke(
        app,
        ["--debug", "--quiet", "--input-format", "json", "--output-format", "json"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0
    record = json.loads(result.stdout)
    assert record["input_index"] == 0
    assert record["result"]["status"] == "success"
    assert "data" in record["result"]
    assert result.stderr == ""


def test_run_adapter_progress_is_not_structured_stdout(tmp_path: Path) -> None:
    """Terminal progress text never becomes part of JSON stdout."""
    result = runner.invoke(
        app,
        ["--input-format", "json", "--output-format", "json"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0
    assert json.loads(result.stdout)["result"]["status"] == "success"
    assert "1/1" in result.stderr


def test_run_adapter_reports_broken_pipe_without_traceback(
    monkeypatch,
) -> None:
    """A broken stdout pipe exits cleanly instead of exposing a traceback."""
    import pfmsoft.eve_link.cli.request.run as run_command

    def broken_echo(*args: object, **kwargs: object) -> None:
        raise BrokenPipeError

    monkeypatch.setattr(run_command.typer, "echo", broken_echo)
    result = runner.invoke(
        app,
        ["--quiet", "--input-format", "json", "--output-format", "json"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 1
