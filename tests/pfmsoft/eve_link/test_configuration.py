"""Tests for side-effect-free rewrite settings resolution."""

import os
from pathlib import Path

import pytest

from pfmsoft.eve_link.configuration import (
    LoggingSettings,
    SchedulerSettings,
    get_settings,
)

ENV_NAME = "PFMSOFT_EVE_LINK_APPLICATION_DIRECTORY"


def test_missing_config_resolves_defaults_without_creating_files(
    tmp_path: Path,
) -> None:
    """Resolving settings does not create the application directory."""
    app_dir = tmp_path / "new-app"

    settings = get_settings(app_dir)

    assert settings.application_directory == app_dir
    assert settings.scheduler.max_in_flight == 10
    assert settings.scheduler.starts_per_minute == 600
    assert settings.logging.level == "INFO"
    assert not app_dir.exists()


def test_loads_typed_toml_with_normalized_logging_level(tmp_path: Path) -> None:
    """Values from config override defaults and logging is case-insensitive."""
    (tmp_path / "config.toml").write_text(
        "[scheduler]\nmax_in_flight = 3\nstarts_per_minute = 42\n"
        '[logging]\nlevel = "dEbUg"\n',
        encoding="utf-8",
    )

    settings = get_settings(tmp_path)

    assert settings.scheduler.max_in_flight == 3
    assert settings.scheduler.starts_per_minute == 42
    assert settings.logging.level == "DEBUG"


@pytest.mark.parametrize(
    "content",
    [
        "[scheduler]\nmax_in_flight = 0\n",
        "[scheduler]\nstarts_per_minute = true\n",
        '[logging]\nlevel = "TRACE"\n',
        "[scheduler]\nunknown = 1\n",
        "unknown = 1\n",
        "[scheduler\n",
    ],
)
def test_invalid_config_is_reported(tmp_path: Path, content: str) -> None:
    """Malformed, unknown, and invalid settings do not fall back to defaults."""
    (tmp_path / "config.toml").write_text(content, encoding="utf-8")

    with pytest.raises(ValueError):
        get_settings(tmp_path)


def test_directory_precedence_and_no_environment_mutation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Explicit, process, and dotenv values take precedence in that order."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv(ENV_NAME, raising=False)
    (tmp_path / ".env").write_text(f"{ENV_NAME}=from-env\n", encoding="utf-8")
    (tmp_path / ".env.dev").write_text(f"{ENV_NAME}=from-dev\n", encoding="utf-8")
    before = dict(os.environ)

    assert get_settings().application_directory == tmp_path / "from-dev"
    assert dict(os.environ) == before
    monkeypatch.setenv(ENV_NAME, "from-process")
    assert get_settings().application_directory == tmp_path / "from-process"
    assert get_settings("explicit").application_directory == tmp_path / "explicit"


def test_dotenv_does_not_interpolate_variables(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Directory values cannot interpolate unrelated environment variables."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv(ENV_NAME, raising=False)
    monkeypatch.setenv("EVE_LINK_TEST_HOME", "expanded")
    (tmp_path / ".env").write_text(
        f"{ENV_NAME}=${{EVE_LINK_TEST_HOME}}/app\n", encoding="utf-8"
    )

    assert (
        get_settings().application_directory == tmp_path / "${EVE_LINK_TEST_HOME}/app"
    )


@pytest.mark.parametrize("value", ["", "  "])
def test_explicit_empty_directory_does_not_fall_back(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    """Empty and whitespace-only explicit values are configuration errors."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv(ENV_NAME, "otherwise-valid")

    with pytest.raises(ValueError, match="directory"):
        get_settings(value)


def test_empty_environment_directory_does_not_fall_back(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An explicitly empty environment value is not replaced by a dotenv value."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv(ENV_NAME, "")
    (tmp_path / ".env").write_text(f"{ENV_NAME}=otherwise-valid\n", encoding="utf-8")

    with pytest.raises(ValueError, match="directory"):
        get_settings()


def test_empty_dotenv_directory_does_not_fall_back(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A declared but valueless higher-priority dotenv entry is invalid."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv(ENV_NAME, raising=False)
    (tmp_path / ".env.dev").write_text(f"{ENV_NAME}\n", encoding="utf-8")
    (tmp_path / ".env").write_text(f"{ENV_NAME}=otherwise-valid\n", encoding="utf-8")

    with pytest.raises(ValueError, match="directory"):
        get_settings()


def test_unreadable_config_does_not_fall_back(tmp_path: Path) -> None:
    """A config path that cannot be read is not treated as missing."""
    (tmp_path / "config.toml").mkdir()

    with pytest.raises(IsADirectoryError):
        get_settings(tmp_path)


def test_explicit_settings_validate_their_values() -> None:
    """Settings constructed by an embedder validate like decoded settings."""
    with pytest.raises(ValueError, match="max_in_flight"):
        SchedulerSettings(max_in_flight=0)
    with pytest.raises(ValueError, match="logging level"):
        LoggingSettings(level="trace")
    assert LoggingSettings(level="warning").level == "WARNING"


def test_existing_non_directory_is_rejected(tmp_path: Path) -> None:
    """An existing application path must be a directory."""
    app_path = tmp_path / "not-a-directory"
    app_path.write_text("file", encoding="utf-8")

    with pytest.raises(ValueError, match="directory"):
        get_settings(app_path)
