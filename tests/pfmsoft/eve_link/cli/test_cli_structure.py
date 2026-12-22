"""Tests for the refactored CLI command structure."""

from pathlib import Path

import pytest
from pfmsoft.eve_auth_manager.settings import SETTINGS_KEY as AUTH_SETTINGS_KEY
from pfmsoft.eve_sd.settings import SETTINGS_KEY as SD_SETTINGS_KEY
from typer import Context
from typer.main import get_command
from typer.testing import CliRunner

from pfmsoft.eve_link.cli.main_typer import app
from tests.pfmsoft.eve_link.settings_helpers import make_settings

runner = CliRunner()


def test_root_help_exposes_refactored_commands() -> None:
    """The root surface omits duplicate and legacy execution commands."""
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "--version" in result.stdout
    for name in (
        "cache",
        "config",
        "run",
        "validate",
        "samples",
        "schema",
        "auth-manager",
        "eve-sd",
    ):
        assert name in result.stdout
    for name in ("rewrite", "run-group", "uuid"):
        assert f"│ {name:<12}" not in result.stdout


def test_version_option_reports_packages_without_settings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The root option prints package versions without initializing settings."""
    from pfmsoft.eve_link.cli import main_typer

    def unexpected_settings(*_args: object, **_kwargs: object) -> object:
        raise AssertionError("settings initialization ran for --version")

    monkeypatch.setattr(main_typer, "get_settings", unexpected_settings)
    monkeypatch.setattr(main_typer, "initialize_settings", unexpected_settings)
    result = runner.invoke(app, ["--version"])

    assert result.exit_code == 0
    assert "pfmsoft-eve-link " in result.stdout
    assert "pfmsoft-eve-auth-manager" in result.stdout
    assert "pfmsoft-eve-sd" in result.stdout


def test_root_context_shares_child_settings_from_composed_snapshot(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The child CLIs receive the exact settings objects in the root snapshot."""
    from pfmsoft.eve_link.cli import main_typer
    from pfmsoft.eve_link.settings import SETTINGS_KEY

    settings = make_settings(application_directory=tmp_path / "app")
    ctx = Context(get_command(app))
    ctx.invoked_subcommand = "eve-sd"
    monkeypatch.setattr(main_typer, "get_settings", lambda _directory: settings)
    monkeypatch.setattr(main_typer, "initialize_settings", lambda resolved: resolved)
    monkeypatch.setattr(main_typer, "init_deferred_handler", lambda: None)
    monkeypatch.setattr(main_typer, "setup_logging", lambda **_kwargs: None)
    monkeypatch.setattr(main_typer, "flush_deferred_handler", lambda: None)

    main_typer.default_options(
        ctx, application_directory=settings.application_directory
    )

    assert isinstance(ctx.obj, dict)
    assert ctx.obj[SETTINGS_KEY] is settings
    assert ctx.obj[AUTH_SETTINGS_KEY] is settings.eve_auth_settings
    assert ctx.obj[SD_SETTINGS_KEY] is settings.eve_sd_settings


def test_eve_sd_cli_is_mounted_and_uses_the_owned_database_path(
    tmp_path: Path,
) -> None:
    """The child CLI stays delegated and writes only when its db command is run."""
    app_dir = tmp_path / "app"

    help_result = runner.invoke(
        app,
        ["--application-directory", str(app_dir), "eve-sd", "db", "--help"],
    )

    assert help_result.exit_code == 0, help_result.output
    assert "init" in help_result.stdout
    assert not (app_dir / "eve_sd" / "sde_db.sqlite").exists()

    init_result = runner.invoke(
        app,
        ["--application-directory", str(app_dir), "eve-sd", "db", "init"],
    )

    assert init_result.exit_code == 0, init_result.output
    assert (app_dir / "eve_sd" / "sde_db.sqlite").is_file()
    assert str(app_dir / "eve_sd" / "sde_db.sqlite") in init_result.stdout


def test_schema_help_uses_plan_named_commands() -> None:
    """Schema operations use direct noun/verb command names."""
    result = runner.invoke(app, ["schema", "--help"])

    assert result.exit_code == 0
    for name in ("list", "check", "refresh", "doc", "export", "changelog"):
        assert name in result.stdout
    assert "│ util " not in result.stdout
    assert "│ cache " not in result.stdout
