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
