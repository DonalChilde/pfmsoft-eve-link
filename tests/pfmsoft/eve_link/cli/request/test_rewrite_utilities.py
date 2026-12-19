"""Tests for rewrite UUID and sample utilities."""

import json
from pathlib import Path

from typer.testing import CliRunner

from pfmsoft.eve_link.cli.request.samples import app as samples_app

runner = CliRunner()


def test_samples_export_rewrite_payloads(tmp_path: Path) -> None:
    """Samples export rewrite request objects and support overwrite."""
    first = runner.invoke(
        samples_app,
        ["--to", str(tmp_path), "--indent", "2", "--overwrite"],
    )
    assert first.exit_code == 0
    get_status = tmp_path / "get-status.request.json"
    assert (
        json.loads(get_status.read_text(encoding="utf-8"))["operation_id"]
        == "GetStatus"
    )

    second = runner.invoke(
        samples_app,
        ["--to", str(tmp_path), "--indent", "2"],
    )
    assert second.exit_code != 0
