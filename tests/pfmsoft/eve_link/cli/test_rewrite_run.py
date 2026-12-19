"""Tests for the rewrite run CLI adapter."""

import json
from pathlib import Path

from typer.testing import CliRunner

from pfmsoft.eve_link.cli.rewrite import app

runner = CliRunner()


def test_rewrite_run_writes_json_record_to_stdout(tmp_path: Path) -> None:
    """A successful rewrite job emits one JSON object and no data on stderr."""
    result = runner.invoke(
        app,
        ["--quiet"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0
    assert json.loads(result.stdout)["result"]["status"] == "success"
    assert result.stderr == ""


def test_rewrite_run_writes_jsonl_records_to_stdout(tmp_path: Path) -> None:
    """JSONL output remains one compact result per line."""
    result = runner.invoke(
        app,
        ["--output-format", "jsonl", "--quiet"],
        input='{"operation_id":"GetStatus"}\n{"operation_id":"GetMarketsRegionIdHistory"}\n',
    )

    assert result.exit_code == 0
    records = [json.loads(line) for line in result.stdout.splitlines()]
    assert len(records) == 2
    assert all(record["result"]["status"] == "success" for record in records)


def test_rewrite_run_progress_goes_to_stderr() -> None:
    """Progress is hidden from structured stdout and omitted with --quiet."""
    result = runner.invoke(
        app,
        [],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0
    assert json.loads(result.stdout)["result"]["status"] == "success"
    assert "accepted" in result.stderr


def test_rewrite_run_reports_partial_failure_on_stderr(tmp_path: Path) -> None:
    """Individual failures return nonzero while preserving serialized result data."""
    result = runner.invoke(
        app,
        ["--quiet"],
        input='{"operation_id":"Unknown"}',
    )

    assert result.exit_code != 0
    assert json.loads(result.stdout)["result"]["status"] == "invalid"
    assert "Unknown" not in result.stderr
