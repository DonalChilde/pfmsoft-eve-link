"""Tests for side-effect-free rewrite settings resolution."""

import os
from concurrent.futures import ThreadPoolExecutor
from importlib.resources import files
from pathlib import Path

import pytest

from pfmsoft.eve_link import configuration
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


def test_initialize_configuration_creates_valid_packaged_default(
    tmp_path: Path,
) -> None:
    """Initialization publishes the documented default without creating other state."""
    app_dir = tmp_path / "application"
    defaults = get_settings(app_dir)

    initialized = configuration.initialize_configuration(app_dir)

    content = (app_dir / "config.toml").read_text(encoding="utf-8")
    assert content == (
        files("pfmsoft.eve_link").joinpath("default_config.toml").read_text()
    )
    assert "#" in content
    assert initialized == defaults
    assert sorted(path.name for path in app_dir.iterdir()) == ["config.toml"]


def test_initialize_configuration_preserves_existing_config(tmp_path: Path) -> None:
    """An existing user configuration remains authoritative and unchanged."""
    path = tmp_path / "config.toml"
    content = '# existing\n[logging]\nlevel = "warning"\n'
    path.write_text(content, encoding="utf-8")

    settings = configuration.initialize_configuration(tmp_path)

    assert settings.logging.level == "WARNING"
    assert path.read_text(encoding="utf-8") == content


@pytest.mark.parametrize(
    ("winner", "expected_level"),
    [('[logging]\nlevel = "DEBUG"\n', "DEBUG"), ("[invalid", None)],
)
def test_initialize_configuration_preserves_and_validates_race_winner(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    winner: str,
    expected_level: str | None,
) -> None:
    """A competing file is never replaced, and its content must validate."""
    destination = tmp_path / "config.toml"

    def competing_link(source: str | Path, target: str | Path) -> None:
        assert Path(source).read_text(encoding="utf-8").startswith("#")
        assert Path(target) == destination
        destination.write_text(winner, encoding="utf-8")
        raise FileExistsError("another initializer won")

    monkeypatch.setattr(configuration.os, "link", competing_link)
    if expected_level is None:
        with pytest.raises(ValueError):
            configuration.initialize_configuration(tmp_path)
    else:
        assert (
            configuration.initialize_configuration(tmp_path).logging.level
            == expected_level
        )
    assert destination.read_text(encoding="utf-8") == winner
    assert sorted(path.name for path in tmp_path.iterdir()) == ["config.toml"]


def test_initialize_configuration_reports_publication_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Failure to publish the staged default is explicit and leaves no config."""

    def fail_link(_source: str | Path, _target: str | Path) -> None:
        raise OSError("publication failed")

    monkeypatch.setattr(configuration.os, "link", fail_link)
    with pytest.raises(OSError, match="publication failed"):
        configuration.initialize_configuration(tmp_path)

    assert list(tmp_path.iterdir()) == []


def test_initialize_configuration_requires_valid_matching_packaged_default(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A bad packaged default must not be published or create the app directory."""
    resources = tmp_path / "resources"
    resources.mkdir()
    (resources / "default_config.toml").write_text(
        '[logging]\nlevel = "DEBUG"\n', encoding="utf-8"
    )

    def resource_files(_package: str) -> Path:
        return resources

    monkeypatch.setattr(configuration, "files", resource_files)
    app_dir = tmp_path / "app"

    with pytest.raises(ValueError, match="default configuration"):
        configuration.initialize_configuration(app_dir)

    assert not app_dir.exists()


def test_initialize_configuration_reports_disappearing_race_winner(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A winner that disappears is not mistaken for in-memory default settings."""

    def vanished_winner(_source: str | Path, _target: str | Path) -> None:
        raise FileExistsError("another initializer won")

    monkeypatch.setattr(configuration.os, "link", vanished_winner)
    with pytest.raises(FileNotFoundError):
        configuration.initialize_configuration(tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_concurrent_initialization_publishes_one_complete_config(
    tmp_path: Path,
) -> None:
    """Concurrent initializers all observe the same complete configuration."""
    app_dir = tmp_path / "app"
    with ThreadPoolExecutor(max_workers=8) as executor:
        results = list(
            executor.map(configuration.initialize_configuration, [app_dir] * 8)
        )

    assert all(result == results[0] for result in results)
    assert results[0] == get_settings(app_dir)
    assert sorted(path.name for path in app_dir.iterdir()) == ["config.toml"]
