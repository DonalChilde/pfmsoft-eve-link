"""Tests for the rewrite's configuration reset command."""

from pathlib import Path
from typing import Annotated

import pytest
import typer
from typer.testing import CliRunner

from pfmsoft.eve_link.cli.config import app as config_app
from pfmsoft.eve_link.cli.main_typer import app as standalone_app

runner = CliRunner()
app = typer.Typer()


@app.callback()
def main(
    application_directory: Annotated[
        str | None, typer.Option("--application-directory")
    ] = None,
) -> None:
    """Provide the application directory as the rewrite's root option."""


app.add_typer(config_app, name="config")


def test_reset_force_backs_up_malformed_config(tmp_path: Path) -> None:
    """Forced reset backs up malformed config without initializing other services."""
    app_dir = tmp_path / "app"
    app_dir.mkdir()
    config = app_dir / "config.toml"
    config.write_text("invalid = [", encoding="utf-8")

    result = runner.invoke(
        app, ["--application-directory", str(app_dir), "config", "reset", "--force"]
    )

    assert result.exit_code == 0, result.output
    backups = list(app_dir.glob("*.bak"))
    assert len(backups) == 1
    assert backups[0].read_text(encoding="utf-8") == "invalid = ["
    assert str(backups[0]) in result.stdout
    assert str(config) in result.stdout
    assert {path.name for path in app_dir.iterdir()} == {
        "config.toml",
        ".config.toml.lock",
        backups[0].name,
    }


@pytest.mark.parametrize(("answer", "expected_code"), [("n\n", 1), ("y\n", 0)])
def test_reset_requires_confirmation(
    tmp_path: Path, answer: str, expected_code: int
) -> None:
    """A declined confirmation leaves the config untouched."""
    config = tmp_path / "config.toml"
    config.write_text("original", encoding="utf-8")
    result = runner.invoke(
        app,
        ["--application-directory", str(tmp_path), "config", "reset"],
        input=answer,
    )

    assert result.exit_code == expected_code
    if expected_code:
        assert config.read_text(encoding="utf-8") == "original"
        assert not list(tmp_path.glob("*.bak"))
    else:
        assert len(list(tmp_path.glob("*.bak"))) == 1


def test_reset_reports_failure_on_stderr(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A backup or reset failure is an error, not a success-shaped response."""
    from pfmsoft.eve_link import configuration

    def fail_reset(_directory: str | Path | None = None) -> Path | None:
        raise OSError("backup failed")

    monkeypatch.setattr(configuration, "reset_configuration", fail_reset)
    result = runner.invoke(
        app, ["--application-directory", str(tmp_path), "config", "reset", "--force"]
    )

    assert result.exit_code != 0
    assert "backup failed" in result.stderr
    assert result.stdout == ""


def test_reset_explicit_directory_overrides_environment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The root option selects the reset target instead of the environment."""
    app_dir = tmp_path / "explicit"
    other_dir = tmp_path / "environment"
    monkeypatch.setenv("PFMSOFT_EVE_LINK_APPLICATION_DIRECTORY", str(other_dir))

    result = runner.invoke(
        app, ["--application-directory", str(app_dir), "config", "reset", "--force"]
    )

    assert result.exit_code == 0, result.output
    assert (app_dir / "config.toml").is_file()
    assert not other_dir.exists()


def test_reset_rejects_empty_directory_without_fallback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An empty root option cannot reset the fallback or current directory."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PFMSOFT_EVE_LINK_APPLICATION_DIRECTORY", "fallback")

    result = runner.invoke(
        app, ["--application-directory", "", "config", "reset", "--force"]
    )

    assert result.exit_code != 0
    assert "directory" in result.stderr
    assert not (tmp_path / "fallback").exists()
    assert not (tmp_path / "config.toml").exists()


def test_init_creates_eve_link_and_nested_eve_auth_config(tmp_path: Path) -> None:
    """Config init initializes both owned configuration locations."""
    app_dir = tmp_path / "app"

    result = runner.invoke(
        app, ["--application-directory", str(app_dir), "config", "init"]
    )

    assert result.exit_code == 0, result.output
    assert (app_dir / "config.toml").is_file()
    eve_auth_dir = app_dir / "eve_auth_manager"
    assert (eve_auth_dir / "config.toml").is_file()
    assert str(app_dir / "config.toml") in result.stdout
    assert str(eve_auth_dir / "config.toml") in result.stdout


def test_standalone_reset_bypasses_legacy_initialization(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The installed CLI can reset malformed config without legacy setup."""
    from pfmsoft.eve_link.cli import main_typer

    app_dir = tmp_path / "app"
    app_dir.mkdir()
    config = app_dir / "config.toml"
    config.write_text("invalid = [", encoding="utf-8")

    def unexpected_settings(_application_directory: str | Path | None = None) -> object:
        raise AssertionError("legacy settings initialization ran")

    monkeypatch.setattr(
        main_typer,
        "initialize_nested_configuration",
        unexpected_settings,
    )
    result = runner.invoke(
        standalone_app,
        ["--application-directory", str(app_dir), "config", "reset", "--force"],
    )

    assert result.exit_code == 0, result.output
    assert config.is_file()
    assert len(list(app_dir.glob("*.bak"))) == 1
    assert not (app_dir / "logs").exists()
    assert not (app_dir / "schema_cache").exists()


def test_standalone_init_reports_both_config_paths(tmp_path: Path) -> None:
    """The installed CLI exposes config init through the planned command."""
    app_dir = tmp_path / "app"

    result = runner.invoke(
        standalone_app,
        ["--application-directory", str(app_dir), "config", "init"],
    )

    assert result.exit_code == 0, result.output
    assert str(app_dir / "config.toml") in result.stdout
    assert str(app_dir / "eve_auth_manager" / "config.toml") in result.stdout
