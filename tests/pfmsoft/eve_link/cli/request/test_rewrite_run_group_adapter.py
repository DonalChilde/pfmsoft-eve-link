"""Tests for rewrite run-group CLI adapter."""

import json
from pathlib import Path

from typer.testing import CliRunner

from pfmsoft.eve_link.cli.request.run_group import app

runner = CliRunner()


def test_run_group_accepts_rewrite_collection(tmp_path: Path) -> None:
    """A collection emits correlated result records."""
    result = runner.invoke(
        app,
        ["--quiet", "--to", "-"],
        input='[{"operation_id":"GetStatus"},{"operation_id":"Unknown"}]',
    )

    assert result.exit_code != 0
    records = json.loads(result.stdout)
    assert [record["input_index"] for record in records] == [0, 1]
    assert records[0]["result"]["status"] == "success"
    assert records[1]["result"]["status"] == "invalid"


def test_run_group_accepts_legacy_requests_map(tmp_path: Path) -> None:
    """Legacy requests-map input is normalized without preserving opaque wrappers."""
    result = runner.invoke(
        app,
        ["--quiet", "--to", "-"],
        input='{"requests":{"one":{"operation_id":"GetStatus"}}}',
    )

    assert result.exit_code == 0
    assert json.loads(result.stdout)[0]["request"]["operation_id"] == "GetStatus"


def test_run_group_atomic_file_output(tmp_path: Path) -> None:
    """Collection output uses a temporary sibling and refuses clobber by default."""
    output = tmp_path / "results.json"
    first = runner.invoke(
        app,
        ["--quiet", "--to", str(output), "--overwrite"],
        input='[{"operation_id":"GetStatus"}]',
    )
    assert first.exit_code == 0
    assert (
        json.loads(output.read_text(encoding="utf-8"))[0]["result"]["status"]
        == "success"
    )

    second = runner.invoke(
        app,
        ["--quiet", "--to", str(output)],
        input='[{"operation_id":"GetStatus"}]',
    )
    assert second.exit_code != 0
