"""Tests for composed eve-link and child application settings."""

from pathlib import Path

import pytest

from pfmsoft.eve_link.settings import get_settings, initialize_settings


def test_get_settings_resolves_child_defaults_without_filesystem_changes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Child settings use parent-owned directories and remain read-only."""
    app_dir = tmp_path / "eve-link"
    monkeypatch.setenv(
        "PFMSOFT_EVE_AUTH_MANAGER_APPLICATION_DIRECTORY",
        str(tmp_path / "unowned-auth"),
    )
    monkeypatch.setenv(
        "PFMSOFT_EVE_SD_APPLICATION_DIRECTORY",
        str(tmp_path / "unowned-sd"),
    )

    settings = get_settings(app_dir)

    assert settings.application_directory == app_dir
    assert settings.logging_directory == app_dir / "logs"
    assert settings.eve_auth_settings.application_directory == (
        app_dir / "eve_auth_manager"
    )
    assert settings.eve_sd_settings.application_directory == app_dir / "eve_sd"
    assert not app_dir.exists()
    assert not (tmp_path / "unowned-auth").exists()
    assert not (tmp_path / "unowned-sd").exists()


@pytest.mark.parametrize(
    ("child_directory", "config_content"),
    [
        ("eve_auth_manager", "log_level = 4\n"),
        ("eve_sd", "default_tenant = 4\n"),
    ],
)
def test_get_settings_reports_malformed_child_config(
    tmp_path: Path, child_directory: str, config_content: str
) -> None:
    """Malformed child-owned configuration is not replaced by defaults."""
    child_app_dir = tmp_path / child_directory
    child_app_dir.mkdir()
    (child_app_dir / "config.toml").write_text(config_content, encoding="utf-8")

    with pytest.raises(ValueError):
        get_settings(tmp_path)


def test_initialize_settings_initializes_children_without_opening_databases(
    tmp_path: Path,
) -> None:
    """Initialization delegates config and log setup but leaves stores unopened."""
    app_dir = tmp_path / "eve-link"
    unresolved = get_settings(app_dir)

    settings = initialize_settings(unresolved)

    assert settings is not unresolved
    assert settings.application_directory == app_dir
    assert (app_dir / "config.toml").is_file()
    assert settings.logging_directory.is_dir()
    assert (app_dir / "eve_auth_manager" / "config.toml").is_file()
    assert (app_dir / "eve_sd" / "config.toml").is_file()
    assert settings.eve_auth_settings.logging_directory.is_dir()
    assert settings.eve_sd_settings.logging_directory.is_dir()
    assert not settings.eve_auth_settings.authorization_database_path.exists()
    assert not settings.eve_sd_settings.sde_database_file.exists()
    assert not (app_dir / "http_cache").exists()
    assert not (app_dir / "rate_limit").exists()
    assert not (app_dir / "schema_cache").exists()
