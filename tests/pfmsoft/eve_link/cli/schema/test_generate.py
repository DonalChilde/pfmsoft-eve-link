"""Tests for the registered schema generation command."""

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from pfmsoft.eve_link.cli.schema import app
from pfmsoft.eve_link.schema.cache.schema_cache_disk import SchemaCacheManager
from pfmsoft.eve_link.settings import SETTINGS_KEY
from tests.pfmsoft.eve_link.codegen.test_access_codegen import _schema
from tests.pfmsoft.eve_link.settings_helpers import make_settings

runner = CliRunner()


@pytest.mark.parametrize("kind", ["file", "stdin", "envelope"])
def test_generate_from_input_without_cache(tmp_path: Path, kind: str) -> None:
    """Generate from a file, stdin, or timestamped envelope without a cache."""
    original = _schema()
    value = (
        {"schema": original.raw_schema, "timestamp": original.timestamp}
        if kind == "envelope"
        else original.raw_schema
    )
    arguments = ["generate", "--to", str(tmp_path), "--quiet"]
    content = json.dumps(value)
    if kind == "stdin":
        arguments.extend(["--from", "-"])
    else:
        path = tmp_path / "input.json"
        path.write_text(content, encoding="utf-8")
        arguments.extend(["--from", str(path)])
    if kind != "envelope":
        arguments.extend(["--schema-received-at", "2026-11-20T00:00:00Z"])
    result = runner.invoke(app, arguments, input=content if kind == "stdin" else None)
    assert result.exit_code == 0, result.exception
    assert result.stdout == ""
    assert result.stderr == ""
    assert (tmp_path / "esi_schema_2026_11_19" / "request_factory").is_dir()
    assert not (tmp_path / "schema_cache").exists()


def test_generate_creates_missing_output_directories(tmp_path: Path) -> None:
    """Create a nested output parent when generating from stdin."""
    parent = tmp_path / "nested" / "output"
    original = _schema()
    value = {"schema": original.raw_schema, "timestamp": original.timestamp}
    result = runner.invoke(
        app,
        ["generate", "--to", str(parent), "--from", "-", "--quiet"],
        input=json.dumps(value),
    )
    assert result.exit_code == 0, result.stderr
    assert (parent / "esi_schema_2026_11_19" / "__init__.py").is_file()


def test_generate_reports_output_parent_failure(tmp_path: Path) -> None:
    """Report an inaccessible parent on stderr even in quiet mode."""
    blocking_file = tmp_path / "file"
    blocking_file.write_text("unchanged")
    original = _schema()
    value = {"schema": original.raw_schema, "timestamp": original.timestamp}
    result = runner.invoke(
        app,
        ["generate", "--to", str(blocking_file / "output"), "--from", "-", "--quiet"],
        input=json.dumps(value),
    )
    assert result.exit_code != 0
    assert "output parent" in result.stderr.lower()
    assert blocking_file.read_text() == "unchanged"


@pytest.mark.parametrize("date", [None, "2026-11-19"])
def test_generate_from_cache(tmp_path: Path, date: str | None) -> None:
    """Use the latest or a selected cached schema and its receipt timestamp."""
    settings = make_settings(application_directory=tmp_path)
    manager = SchemaCacheManager(cache_directory=tmp_path / "schema_cache")
    manager.save(schema=_schema())
    arguments = ["generate", "--to", str(tmp_path), "--package-name", "custom"]
    if date:
        arguments.extend(["--date", date])
    result = runner.invoke(app, arguments, obj={SETTINGS_KEY: settings})
    assert result.exit_code == 0, result.exception
    assert "custom" in result.stderr
    assert (tmp_path / "custom" / "validation" / "__init__.py").is_file()


def test_generate_rejects_conflicting_timestamp(tmp_path: Path) -> None:
    """Report a timestamp disagreement even under quiet mode."""
    value = {"schema": _schema().raw_schema, "timestamp": "2026-11-20T00:00:00Z"}
    result = runner.invoke(
        app,
        [
            "generate",
            "--to",
            str(tmp_path),
            "--from",
            "-",
            "--schema-received-at",
            "2026-11-21T00:00:00Z",
            "--quiet",
        ],
        input=json.dumps(value),
    )
    assert result.exit_code != 0
    assert "Conflicting" in result.stderr
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("not json", "Unable to load schema"),
        (json.dumps(_schema().raw_schema), "Missing schema receipt timestamp"),
    ],
)
def test_generate_rejects_invalid_input(
    tmp_path: Path, content: str, message: str
) -> None:
    """Report input errors without writing a package."""
    result = runner.invoke(
        app,
        ["generate", "--to", str(tmp_path), "--from", "-", "--quiet"],
        input=content,
    )
    assert result.exit_code != 0
    assert message in result.stderr
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize(
    "options",
    [
        ["--from", "-", "--date", "2026-11-19"],
        ["--schema-received-at", "2026-11-20T00:00:00Z"],
    ],
)
def test_generate_rejects_incompatible_input_options(
    tmp_path: Path, options: list[str]
) -> None:
    """Reject options that apply to a different source."""
    result = runner.invoke(app, ["generate", "--to", str(tmp_path), *options])
    assert result.exit_code != 0
    assert "only" in result.stderr or "cannot" in result.stderr


def test_generate_overwrite_is_explicit(tmp_path: Path) -> None:
    """Refuse an existing package until overwrite is requested."""
    destination = tmp_path / "esi_schema_2026_11_19"
    destination.mkdir()
    (destination / "old.txt").write_text("old")
    value = {"schema": _schema().raw_schema, "timestamp": _schema().timestamp}
    arguments = ["generate", "--to", str(tmp_path), "--from", "-", "--quiet"]
    refused = runner.invoke(app, arguments, input=json.dumps(value))
    assert refused.exit_code != 0
    assert "exist" in refused.stderr
    assert (destination / "old.txt").read_text() == "old"
    replaced = runner.invoke(app, [*arguments, "--overwrite"], input=json.dumps(value))
    assert replaced.exit_code == 0, replaced.exception
    assert not (destination / "old.txt").exists()
    assert (destination / "__init__.py").is_file()


def test_generate_help_describes_publication() -> None:
    """Expose the input, overwrite, and output contracts in command help."""
    result = runner.invoke(app, ["generate", "--help"])
    assert result.exit_code == 0
    for text in ("--from", "--date", "--schema-received-at", "--to", "--overwrite"):
        assert text in result.stdout
    assert "backup" in result.stdout.lower()
    assert "created if missing" in " ".join(result.stdout.lower().split())
