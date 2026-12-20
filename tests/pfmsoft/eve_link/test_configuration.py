"""Tests for rewrite settings and configuration lifecycle."""

import multiprocessing
import os
import re
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from importlib.resources import files
from multiprocessing.synchronize import Event
from pathlib import Path
from threading import Event as ThreadEvent

import pytest
from pfmsoft.eve_auth_manager.service import EveAuthManager

from pfmsoft.eve_link import configuration
from pfmsoft.eve_link.configuration import (
    LoggingSettings,
    SchedulerSettings,
    get_settings,
)
from pfmsoft.eve_link.snippets import toml_config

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


def test_reset_backs_up_invalid_config_without_touching_other_state(
    tmp_path: Path,
) -> None:
    """Malformed configuration can be backed up and reset independently."""
    config_path = tmp_path / "config.toml"
    config_path.write_bytes(b"invalid = [")
    nested = tmp_path / "nested"
    nested.mkdir()
    (nested / "config.toml").write_text("keep", encoding="utf-8")

    backup = configuration.reset_configuration(tmp_path)

    assert backup is not None
    assert re.fullmatch(
        r"config\.\d{4}-\d\d-\d\dT\d\d-\d\d-\d\d\.\d{6}\+00-00\.toml\.bak",
        backup.name,
    )
    assert backup.read_bytes() == b"invalid = ["
    assert get_settings(tmp_path).logging.level == "INFO"
    assert (nested / "config.toml").read_text(encoding="utf-8") == "keep"


def test_reset_missing_configuration_initializes_without_backup(tmp_path: Path) -> None:
    """An absent configuration is created without a fabricated backup."""
    app_dir = tmp_path / "app"

    assert configuration.reset_configuration(app_dir) is None

    assert get_settings(app_dir).scheduler.max_in_flight == 10
    assert not list(app_dir.glob("*.bak"))


def test_reset_backup_failure_preserves_original(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A failed backup never replaces the existing config."""
    path = tmp_path / "config.toml"
    path.write_text("original", encoding="utf-8")

    def fail_backup(_path: str | Path) -> Path:
        raise OSError("backup failed")

    monkeypatch.setattr(toml_config, "backup_config", fail_backup)
    with pytest.raises(OSError, match="backup failed"):
        configuration.reset_configuration(tmp_path)
    assert path.read_text(encoding="utf-8") == "original"


@pytest.mark.parametrize("remove", [False, True])
def test_reset_detects_external_edit_or_removal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, remove: bool
) -> None:
    """A changed source aborts reset and retains the backup."""
    path = tmp_path / "config.toml"
    path.write_text("original", encoding="utf-8")
    original_backup = toml_config.backup_config

    def backup_then_edit(config_path: str | Path) -> Path:
        backup = original_backup(config_path)
        if remove:
            path.unlink()
        else:
            path.write_text("external edit", encoding="utf-8")
        return backup

    monkeypatch.setattr(toml_config, "backup_config", backup_then_edit)
    with pytest.raises(OSError, match="changed|removed"):
        configuration.reset_configuration(tmp_path)

    backups = list(tmp_path.glob("*.bak"))
    assert len(backups) == 1
    assert backups[0].read_text(encoding="utf-8") == "original"
    if remove:
        assert not path.exists()
    else:
        assert path.read_text(encoding="utf-8") == "external edit"


def test_reset_rejects_replacement_with_identical_bytes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A new file is a conflict even when it contains identical bytes."""
    path = tmp_path / "config.toml"
    path.write_text("original", encoding="utf-8")
    original_backup = toml_config.backup_config

    def replace_after_backup(config_path: str | Path) -> Path:
        backup = original_backup(config_path)
        replacement = tmp_path / "editor-file"
        replacement.write_text("original", encoding="utf-8")
        replacement.replace(path)
        return backup

    monkeypatch.setattr(toml_config, "backup_config", replace_after_backup)
    with pytest.raises(OSError, match="changed"):
        configuration.reset_configuration(tmp_path)
    assert path.read_text(encoding="utf-8") == "original"
    assert len(list(tmp_path.glob("*.bak"))) == 1


def test_reset_backup_collision_does_not_overwrite(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A timestamp collision preserves both the configuration and existing backup."""
    path = tmp_path / "config.toml"
    path.write_text("original", encoding="utf-8")
    backup = tmp_path / "config.fixed.toml.bak"
    backup.write_text("earlier backup", encoding="utf-8")
    monkeypatch.setattr(toml_config, "filesystem_safe_iso_timestamp", lambda: "fixed")

    with pytest.raises(FileExistsError):
        configuration.reset_configuration(tmp_path)

    assert path.read_text(encoding="utf-8") == "original"
    assert backup.read_text(encoding="utf-8") == "earlier backup"


def test_reset_replace_failure_preserves_config_and_backup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A failed replacement leaves both original configuration and backup intact."""
    path = tmp_path / "config.toml"
    path.write_text("original", encoding="utf-8")

    def fail_replace(_source: str | Path, _target: str | Path) -> None:
        raise OSError("replacement failed")

    monkeypatch.setattr(configuration.os, "replace", fail_replace)
    with pytest.raises(OSError, match="replacement failed"):
        configuration.reset_configuration(tmp_path)

    assert path.read_text(encoding="utf-8") == "original"
    backups = list(tmp_path.glob("*.bak"))
    assert len(backups) == 1
    assert backups[0].read_text(encoding="utf-8") == "original"
    assert {item.name for item in tmp_path.iterdir()} == {
        "config.toml",
        ".config.toml.lock",
        backups[0].name,
    }


def test_reset_reports_missing_backup_without_replacing_config(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A backup removed before conflict checking is reported as missing."""
    path = tmp_path / "config.toml"
    path.write_text("original", encoding="utf-8")
    original_backup = toml_config.backup_config

    def remove_backup(config_path: str | Path) -> Path:
        backup = original_backup(config_path)
        backup.unlink()
        return backup

    monkeypatch.setattr(toml_config, "backup_config", remove_backup)
    with pytest.raises(FileNotFoundError, match=r"\.bak"):
        configuration.reset_configuration(tmp_path)
    assert path.read_text(encoding="utf-8") == "original"


def test_reset_missing_config_refuses_competing_creation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A config created during a reset is not silently left unreset."""
    path = tmp_path / "config.toml"

    def publish_after_competitor(_directory: Path, _content: bytes) -> bool:
        path.write_text("competing config", encoding="utf-8")
        return False

    monkeypatch.setattr(
        configuration, "_publish_default_config", publish_after_competitor
    )
    with pytest.raises(FileExistsError, match="appeared"):
        configuration.reset_configuration(tmp_path)
    assert path.read_text(encoding="utf-8") == "competing config"


def test_initialize_nested_configuration_uses_eve_auth_own_api(
    tmp_path: Path,
) -> None:
    """Nested eve-auth config and logging directories are initialized by eve-auth."""
    app_dir = tmp_path / "app"

    eve_link_settings, eve_auth_settings = (
        configuration.initialize_nested_configuration(app_dir)
    )

    assert eve_link_settings.application_directory == app_dir
    assert (app_dir / "config.toml").is_file()
    assert eve_auth_settings.application_directory == app_dir / "eve_auth_manager"
    assert (eve_auth_settings.application_directory / "config.toml").is_file()
    assert eve_auth_settings.logging_directory.is_dir()


def test_initialize_nested_configuration_resets_legacy_eve_auth_database(
    tmp_path: Path,
) -> None:
    """Legacy eve-auth databases are erased so eve-auth recreates its schema."""
    app_dir = tmp_path / "app"
    auth_dir = app_dir / "eve_auth_manager"
    auth_dir.mkdir(parents=True)
    database = auth_dir / "eve_auth_manager.sqlite"
    with sqlite3.connect(database) as connection:
        connection.executescript(
            """
            CREATE TABLE credentials (
                row_id INTEGER PRIMARY KEY AUTOINCREMENT,
                cred_id TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL UNIQUE,
                description TEXT,
                client_id TEXT NOT NULL,
                client_secret TEXT NOT NULL,
                callback_url TEXT NOT NULL,
                scopes TEXT NOT NULL,
                created_at INTEGER NOT NULL
            );
            CREATE TABLE authorized_characters (
                row_id INTEGER PRIMARY KEY AUTOINCREMENT,
                cred_id TEXT NOT NULL,
                character_id INTEGER NOT NULL,
                character_name TEXT NOT NULL,
                expires_at INTEGER NOT NULL,
                oauth_token TEXT NOT NULL,
                FOREIGN KEY (cred_id) REFERENCES credentials (cred_id)
                    ON DELETE CASCADE,
                UNIQUE (cred_id, character_id)
            );
            INSERT INTO credentials (
                cred_id, name, client_id, client_secret, callback_url, scopes,
                created_at
            ) VALUES (
                'credential-id', 'Legacy App', 'client', 'secret',
                'http://localhost/callback', '[]', 1
            );
            INSERT INTO authorized_characters (
                cred_id, character_id, character_name, expires_at, oauth_token
            ) VALUES (
                'credential-id', 90000001, 'Legacy Pilot', 1, '{}'
            );
            """
        )

    _, auth_settings = configuration.initialize_nested_configuration(app_dir)

    assert not auth_settings.authorization_database_path.exists()
    with EveAuthManager(auth_settings.authorization_database_path) as manager:
        assert manager.list_credentials() == []
    with sqlite3.connect(auth_settings.authorization_database_path) as connection:
        credential_columns = {
            row[1] for row in connection.execute("PRAGMA table_info(credentials)")
        }
        character_columns = {
            row[1]
            for row in connection.execute("PRAGMA table_info(authorized_characters)")
        }
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
        assert connection.execute("SELECT COUNT(*) FROM credentials").fetchone() == (0,)
    assert "credential_id" in credential_columns
    assert "credential_id" in character_columns


def test_initialize_nested_configuration_preserves_current_eve_auth_database(
    tmp_path: Path,
) -> None:
    """A current eve-auth schema and its rows survive normal initialization."""
    app_dir = tmp_path / "app"
    _, auth_settings = configuration.initialize_nested_configuration(app_dir)
    with sqlite3.connect(auth_settings.authorization_database_path) as connection:
        connection.execute("CREATE TABLE IF NOT EXISTS unrelated (value INTEGER)")
    with EveAuthManager(auth_settings.authorization_database_path):
        pass

    database_before = auth_settings.authorization_database_path.read_bytes()
    configuration.initialize_nested_configuration(app_dir)
    database_after = auth_settings.authorization_database_path.read_bytes()

    assert database_after == database_before
    with sqlite3.connect(auth_settings.authorization_database_path) as connection:
        assert connection.execute(
            "SELECT name FROM sqlite_master WHERE name = 'unrelated'"
        ).fetchone() == ("unrelated",)


def _reset_in_process(directory: Path, started: Event) -> None:
    started.set()
    configuration.reset_configuration(directory)


def test_reset_serializes_across_processes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A reset waits while another process owns the configuration lock."""
    (tmp_path / "config.toml").write_text("original", encoding="utf-8")
    ctx = multiprocessing.get_context("spawn")
    started = ctx.Event()
    process = ctx.Process(target=_reset_in_process, args=(tmp_path, started))
    backup_started = ThreadEvent()
    release_backup = ThreadEvent()
    original_backup = toml_config.backup_config

    def wait_before_backup(config_path: str | Path) -> Path:
        backup_started.set()
        if not release_backup.wait(timeout=10):
            raise TimeoutError("test failed to release backup")
        return original_backup(config_path)

    monkeypatch.setattr(toml_config, "backup_config", wait_before_backup)
    try:
        with ThreadPoolExecutor(max_workers=1) as executor:
            first_reset = executor.submit(configuration.reset_configuration, tmp_path)
            try:
                assert backup_started.wait(timeout=10)
                process.start()
                assert started.wait(timeout=10)
                process.join(timeout=0.3)
                assert process.is_alive()
                assert not list(tmp_path.glob("*.bak"))
            finally:
                release_backup.set()
            assert first_reset.result(timeout=10) is not None
        process.join(timeout=10)
        assert process.exitcode == 0
    finally:
        release_backup.set()
        if process.is_alive():
            process.terminate()
            process.join()
    backups = list(tmp_path.glob("*.bak"))
    assert len(backups) == 2
    assert b"original" in [backup.read_bytes() for backup in backups]
