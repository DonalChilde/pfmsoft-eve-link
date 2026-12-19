"""Tests for rewrite validate CLI adapter."""

import json
from pathlib import Path

from typer.testing import CliRunner

from pfmsoft.eve_link.cli.request.validate import app

runner = CliRunner()


def test_validate_accepts_valid_stdin_request(tmp_path: Path) -> None:
    """A valid rewrite request returns an EsiValid result."""
    result = runner.invoke(
        app,
        ["--quiet"],
        input='{"operation_id":"GetStatus"}',
    )

    assert result.exit_code == 0
    assert json.loads(result.stdout)["result"]["status"] == "valid"


def test_validate_reports_invalid_request(tmp_path: Path) -> None:
    """Unknown operations return invalid results and a nonzero exit."""
    result = runner.invoke(
        app,
        ["--quiet"],
        input='{"operation_id":"Unknown"}',
    )

    assert result.exit_code != 0
    assert json.loads(result.stdout)["result"]["status"] == "invalid"


def test_validate_accepts_jsonl_and_rejects_mutual_selectors(tmp_path: Path) -> None:
    """JSONL input yields one result per line and schema/date are exclusive."""
    valid = runner.invoke(
        app,
        ["--quiet", "--output-format", "jsonl"],
        input='{"operation_id":"GetStatus"}\n{"operation_id":"Unknown"}\n',
    )
    assert valid.exit_code != 0
    records = [json.loads(line) for line in valid.stdout.splitlines()]
    assert [record["result"]["status"] for record in records] == ["valid", "invalid"]

    schema = tmp_path / "schema.json"
    schema.write_text("{}", encoding="utf-8")
    conflict = runner.invoke(
        app,
        ["--schema", str(schema), "--date", "2026-11-19"],
    )
    assert conflict.exit_code != 0
    assert "--schema and --date" in conflict.stderr
