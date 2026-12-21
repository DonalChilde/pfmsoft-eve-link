"""Tests for the refactored CLI command structure."""

from pathlib import Path

import pytest
from typer.testing import CliRunner

from pfmsoft.eve_link.cli.main_typer import app

runner = CliRunner()


def test_root_help_exposes_refactored_commands() -> None:
    """The root surface omits duplicate and legacy execution commands."""
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    for name in (
        "cache",
        "config",
        "run",
        "validate",
        "samples",
        "schema",
        "auth-manager",
    ):
        assert name in result.stdout
    for name in ("rewrite", "run-group", "uuid"):
        assert f"│ {name:<12}" not in result.stdout


def test_version_reports_apps_without_settings() -> None:
    """Version output contains app names, not settings."""
    result = runner.invoke(app, ["version"])

    assert result.exit_code == 0
    assert "eve-link v" in result.stdout
    assert "eve-auth v" in result.stdout
    assert "Settings:" not in result.stdout


def test_root_version_option_reports_versions_without_settings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The eager root option prints versions without initializing settings."""
    from pfmsoft.eve_link.cli import main_typer

    def unexpected_settings(
        _application_directory: str | Path | None = None,
    ) -> object:
        raise AssertionError("settings initialization ran for --version")

    monkeypatch.setattr(
        main_typer,
        "initialize_nested_configuration",
        unexpected_settings,
    )
    result = runner.invoke(app, ["--version"])

    assert result.exit_code == 0
    assert "eve-link v" in result.stdout
    assert "eve-auth v" in result.stdout


def test_schema_help_uses_plan_named_commands() -> None:
    """Schema operations use direct noun/verb command names."""
    result = runner.invoke(app, ["schema", "--help"])

    assert result.exit_code == 0
    for name in ("list", "check", "refresh", "doc", "export", "changelog"):
        assert name in result.stdout
    assert "│ util " not in result.stdout
    assert "│ cache " not in result.stdout
