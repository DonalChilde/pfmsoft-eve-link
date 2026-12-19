"""Tests for rewrite UUID and sample utilities."""

import json
from pathlib import Path
from uuid import UUID

from typer.testing import CliRunner

from pfmsoft.eve_link.cli.request.samples import app as samples_app
from pfmsoft.eve_link.cli.request.uuid import app as uuid_app

runner = CliRunner()


def test_uuid_generates_requested_quantity_on_stdout() -> None:
    """UUID stdout is valid JSON and contains the requested count."""
    result = runner.invoke(uuid_app, ["--qty", "3", "--plain", "--quiet"])

    assert result.exit_code == 0
    values = json.loads(result.stdout)
    assert len(values) == 3
    assert all(isinstance(UUID(value), UUID) for value in values)


def test_uuid_rejects_non_positive_quantity() -> None:
    """Quantity zero and negative values fail explicitly."""
    assert runner.invoke(uuid_app, ["--qty", "0"]).exit_code != 0
    assert runner.invoke(uuid_app, ["--qty", "-1"]).exit_code != 0


def test_uuid_atomic_file_and_clobber_policy(tmp_path: Path) -> None:
    """UUID files are staged atomically and require overwrite permission."""
    output = tmp_path / "uuids.json"
    first = runner.invoke(
        uuid_app,
        ["--qty", "2", "--to", str(output), "--quiet"],
    )
    assert first.exit_code == 0
    assert len(json.loads(output.read_text(encoding="utf-8"))) == 2

    second = runner.invoke(
        uuid_app,
        ["--qty", "1", "--to", str(output), "--quiet"],
    )
    assert second.exit_code != 0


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
