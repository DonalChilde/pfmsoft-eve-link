"""Settings resolution and configuration lifecycle for eve-link."""

import os
import tempfile
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path

import msgspec
import msgspec.toml
from dotenv import dotenv_values
from pfmsoft.eve_auth_manager.settings import EveAuthManagerSettings
from pfmsoft.eve_auth_manager.settings import get_settings as get_eve_auth_settings
from pfmsoft.eve_auth_manager.settings import initialize_app as initialize_eve_auth_app
from pfmsoft.eve_sd.settings import EveSDSettings
from pfmsoft.eve_sd.settings import get_settings as get_eve_sd_settings
from pfmsoft.eve_sd.settings import initialize_settings as initialize_eve_sd_settings
from typer import get_app_dir

from pfmsoft.eve_link import __app_name__
from pfmsoft.eve_link.snippets import toml_config

_APPLICATION_DIRECTORY_ENV = "PFMSOFT_EVE_LINK_APPLICATION_DIRECTORY"
_LOG_LEVELS = frozenset({"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"})
SETTINGS_KEY = "pfmsoft-eve-link-settings"


def _normalize_logging_level(value: object) -> str:
    if not isinstance(value, str) or value.upper() not in _LOG_LEVELS:
        raise ValueError(
            "logging level must be DEBUG, INFO, WARNING, ERROR or CRITICAL"
        )
    return value.upper()


class _SchedulerConfig(msgspec.Struct, kw_only=True, forbid_unknown_fields=True):
    """Request scheduling values from the eve-link TOML file."""

    max_in_flight: int = 10
    starts_per_minute: int = 600

    def __post_init__(self) -> None:
        """Reject invalid limits for decoded and explicitly constructed settings."""
        for name in ("max_in_flight", "starts_per_minute"):
            value = getattr(self, name)
            if type(value) is not int or value <= 0:
                raise ValueError(f"{name} must be a positive integer")


class _LoggingConfig(msgspec.Struct, kw_only=True, forbid_unknown_fields=True):
    """Logging values from the eve-link TOML file."""

    level: str = "INFO"

    def __post_init__(self) -> None:
        """Validate and normalize the logging level."""
        self.level = _normalize_logging_level(self.level)


class ApplicationConfig(msgspec.Struct, kw_only=True, forbid_unknown_fields=True):
    """Typed representation of the user-editable eve-link TOML file."""

    scheduler: _SchedulerConfig = msgspec.field(default_factory=_SchedulerConfig)
    logging: _LoggingConfig = msgspec.field(default_factory=_LoggingConfig)


@dataclass(slots=True, frozen=True, kw_only=True)
class EveLinkSettings:
    """Resolved eve-link runtime settings and owned child settings snapshots.

    `max_in_flight` bounds concurrent transport sends; `starts_per_minute` spaces
    their starts. Both also apply to scheduled schema and page sends. Child
    settings configure eve-auth authorization and the delegated eve-sd CLI, not
    an eagerly opened auth or static-data database.
    """

    application_directory: Path
    logging_directory: Path
    max_in_flight: int
    starts_per_minute: int
    log_level: str
    eve_auth_settings: EveAuthManagerSettings
    eve_sd_settings: EveSDSettings

    def __post_init__(self) -> None:
        """Validate settings constructed directly by embedding applications."""
        for name in ("max_in_flight", "starts_per_minute"):
            value = getattr(self, name)
            if type(value) is not int or value <= 0:
                raise ValueError(f"{name} must be a positive integer")
        object.__setattr__(self, "log_level", _normalize_logging_level(self.log_level))


def _read_env_file(path: Path) -> dict[str, str | None]:
    try:
        with path.open(encoding="utf-8") as file:
            return dotenv_values(stream=file, interpolate=False)
    except FileNotFoundError:
        return {}


def resolve_application_directory(
    application_directory: str | Path | None = None,
) -> Path:
    """Resolve the application directory without reading config or creating files.

    Args:
        application_directory: Explicit directory, overriding environment and dotenv.

    Returns:
        The resolved absolute directory.

    Raises:
        ValueError: If the selected directory is empty or not a directory.
        OSError: If an environment file cannot be read.
    """
    value: str | Path | None = application_directory
    if value is None:
        if _APPLICATION_DIRECTORY_ENV in os.environ:
            value = os.environ[_APPLICATION_DIRECTORY_ENV]
        else:
            for path in (Path(".env.dev"), Path(".env")):
                values = _read_env_file(path)
                if _APPLICATION_DIRECTORY_ENV in values:
                    value = values[_APPLICATION_DIRECTORY_ENV]
                    if value is None:
                        raise ValueError("application directory must not be empty")
                    break
            else:
                value = get_app_dir(__app_name__)

    if isinstance(value, str) and not value.strip():
        raise ValueError("application directory must not be empty")
    directory = Path(value).expanduser().resolve()
    if directory.exists() and not directory.is_dir():
        raise ValueError(f"application directory is not a directory: {directory}")
    return directory


def get_settings(application_directory: str | Path | None = None) -> EveLinkSettings:
    """Resolve and validate eve-link settings without creating files or directories.

    Args:
        application_directory: Explicit directory, overriding environment and dotenv.

    Returns:
        Settings containing the resolved absolute directory, eve-link TOML values
        (or defaults), and child settings under `eve_auth_manager/` and `eve_sd/`.

    Raises:
        ValueError: If the directory or TOML settings are invalid.
        OSError: If an environment file or configuration file cannot be read.
    """
    directory = resolve_application_directory(application_directory)
    config_path = directory / "config.toml"
    try:
        config = toml_config.load_config(
            config_path,
            lambda value: msgspec.convert(value, type=ApplicationConfig, strict=True),
        )
    except FileNotFoundError:
        if config_path.is_symlink():
            raise
        config = ApplicationConfig()

    return _settings_from_config(directory, config)


def _settings_from_config(
    directory: Path, config: ApplicationConfig
) -> EveLinkSettings:
    eve_auth_settings = get_eve_auth_settings(directory / "eve_auth_manager")
    eve_sd_settings = get_eve_sd_settings(directory / "eve_sd")
    return EveLinkSettings(
        application_directory=directory,
        logging_directory=directory / "logs",
        max_in_flight=config.scheduler.max_in_flight,
        starts_per_minute=config.scheduler.starts_per_minute,
        log_level=config.logging.level,
        eve_auth_settings=eve_auth_settings,
        eve_sd_settings=eve_sd_settings,
    )


def _default_config_content() -> bytes:
    content = files("pfmsoft.eve_link").joinpath("default_config.toml").read_bytes()
    if msgspec.toml.decode(content, type=ApplicationConfig) != ApplicationConfig():
        raise ValueError("default configuration does not match settings defaults")
    return content


def _publish_default_config(directory: Path, content: bytes) -> bool:
    config_path = directory / "config.toml"
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb", dir=directory, prefix=".config.toml.", delete=False
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            temporary_file.write(content)
        try:
            os.link(temporary_path, config_path)
        except FileExistsError:
            return False
        return True
    finally:
        if temporary_path is not None:
            temporary_path.unlink()


def initialize_configuration(
    application_directory: str | Path | None = None,
) -> EveLinkSettings:
    """Create missing configuration atomically and return validated settings.

    An existing or concurrently created configuration is never replaced. This
    initializes only configuration, not logs, databases, or other services.

    Args:
        application_directory: Explicit directory, overriding environment and dotenv.

    Returns:
        Settings read from the existing or newly published configuration.

    Raises:
        ValueError: If the directory, template, or user configuration is invalid.
        OSError: If configuration cannot be read, staged, or published.
    """
    directory = resolve_application_directory(application_directory)
    config_path = directory / "config.toml"
    try:
        config_path.lstat()
    except FileNotFoundError:
        pass
    else:
        config = msgspec.toml.decode(config_path.read_bytes(), type=ApplicationConfig)
        return _settings_from_config(directory, config)

    content = _default_config_content()
    try:
        directory.mkdir(parents=True, exist_ok=True)
        _publish_default_config(directory, content)
    except OSError as error:
        raise OSError(
            f"Unable to initialize configuration '{config_path}': {error}"
        ) from error

    config = msgspec.toml.decode(config_path.read_bytes(), type=ApplicationConfig)
    return _settings_from_config(directory, config)


@contextmanager
def _configuration_lock(directory: Path) -> Generator[None]:
    # Keep the lock file: removing it could let a waiter lock a different inode.
    with (directory / ".config.toml.lock").open("a+b") as lock_file:
        if os.name == "posix":
            import fcntl

            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)
        elif os.name == "nt":
            import msvcrt

            lock_file.seek(0)
            msvcrt.locking(lock_file.fileno(), msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                lock_file.seek(0)
                msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            raise OSError("configuration reset locking is unsupported on this platform")


def _file_version(path: Path) -> tuple[int, int, int, int, int]:
    stat = path.stat()
    return (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns)


def reset_configuration(application_directory: str | Path | None = None) -> Path | None:
    """Back up and reset only this application's configuration.

    Cooperating resets are serialized. A non-cooperating editor can still change
    the file between the final conflict check and atomic replacement. Callers
    presenting a user interface are responsible for obtaining confirmation.

    Args:
        application_directory: Explicit directory, overriding environment and dotenv.

    Returns:
        The backup path, or None if no configuration existed.

    Raises:
        ValueError: If the directory or default template is invalid.
        OSError: If locking, backup, conflict checking, or publication fails.
    """
    directory = resolve_application_directory(application_directory)
    content = _default_config_content()
    config_path = directory / "config.toml"
    directory.mkdir(parents=True, exist_ok=True)
    with _configuration_lock(directory):
        try:
            version = _file_version(config_path)
        except FileNotFoundError:
            if config_path.is_symlink() or not _publish_default_config(
                directory, content
            ):
                raise FileExistsError(
                    f"Configuration appeared or is inaccessible: '{config_path}'"
                ) from None
            return None

        backup = toml_config.backup_config(config_path)
        temporary_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="wb", dir=directory, prefix=".config.toml.", delete=False
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)
                temporary_file.write(content)
            backup_content = backup.read_bytes()
            try:
                changed = (
                    _file_version(config_path) != version
                    or config_path.read_bytes() != backup_content
                )
            except FileNotFoundError as error:
                raise OSError(
                    f"Configuration was removed; backup retained at '{backup}'"
                ) from error
            if changed:
                raise OSError(f"Configuration changed; backup retained at '{backup}'")
            os.replace(temporary_path, config_path)
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)
        return backup


def initialize_settings(settings: EveLinkSettings) -> EveLinkSettings:
    """Initialize owned settings and return one coherent resolved snapshot.

    Eve-link initializes its configuration first, followed by eve-auth and
    eve-sd through their respective settings APIs. No child database is opened.

    Args:
        settings: Resolved settings identifying the parent application directory.

    Returns:
        A fresh snapshot containing eve-link and both child settings.

    Raises:
        ValueError: If any application configuration is invalid.
        OSError: If configuration or logging resources cannot be initialized.
    """
    initialize_configuration(settings.application_directory)
    settings.logging_directory.mkdir(parents=True, exist_ok=True)
    eve_auth_directory = settings.application_directory / "eve_auth_manager"
    initialize_eve_auth_app(get_eve_auth_settings(eve_auth_directory))
    eve_sd_directory = settings.application_directory / "eve_sd"
    initialize_eve_sd_settings(get_eve_sd_settings(eve_sd_directory))
    return get_settings(settings.application_directory)
