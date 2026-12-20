"""Tests for rewrite request-builder utility command."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from typer import Context
from typer.testing import CliRunner

from pfmsoft.eve_link.cli.schema.util import generate_request_builders as command

runner = CliRunner()


def _schema() -> dict[str, object]:
    return {
        "openapi": "3.1.0",
        "info": {"version": "2026-11-19", "title": "test"},
        "servers": [{"url": "https://esi.evetech.net"}],
        "components": {},
        "paths": {
            "/status/": {
                "get": {
                    "operationId": "GetStatus",
                    "responses": {"200": {"description": "ok"}},
                }
            }
        },
    }


def test_generate_request_builders_writes_package_from_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Generate a package when an input schema file is supplied."""
    input_path = tmp_path / "schema.json"
    input_path.write_text(json.dumps(_schema()), encoding="utf-8")
    output_dir = tmp_path / "generated"

    def settings(_ctx: Context) -> SimpleNamespace:
        return SimpleNamespace()

    monkeypatch.setattr(
        command,
        "get_eve_link_settings_from_context",
        settings,
    )

    result = runner.invoke(
        command.app,
        [
            "--from",
            str(input_path),
            "--to",
            str(output_dir),
            "--package-name",
            "generated_requests",
            "--quiet",
            "--overwrite",
        ],
    )

    assert result.exit_code == 0
    assert (output_dir / "__init__.py").is_file()


def test_generate_request_builders_rejects_stdout(tmp_path: Path) -> None:
    """Package output requires a real directory, not stdout."""
    input_path = tmp_path / "schema.json"
    input_path.write_text(json.dumps(_schema()), encoding="utf-8")

    result = runner.invoke(
        command.app,
        ["--from", str(input_path), "--to", "-", "--quiet"],
    )

    assert result.exit_code != 0
    assert "directory path" in result.stderr
