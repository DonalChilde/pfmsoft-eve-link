"""Side-effect-free settings resolution for the eve-link rewrite."""

import os
import tempfile
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path

import msgspec
import msgspec.toml
from dotenv import dotenv_values
from typer import get_app_dir

from pfmsoft.eve_link import __app_name__

_APPLICATION_DIRECTORY_ENV = "PFMSOFT_EVE_LINK_APPLICATION_DIRECTORY"
_LOG_LEVELS = frozenset({"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"})


def _normalize_logging_level(value: object) -> str:
    if not isinstance(value, str) or value.upper() not in _LOG_LEVELS:
        raise ValueError(
            "logging level must be DEBUG, INFO, WARNING, ERROR or CRITICAL"
        )
    return value.upper()


class SchedulerSettings(msgspec.Struct, kw_only=True, forbid_unknown_fields=True):
    """Local request scheduling limits."""

    max_in_flight: int = 10
    starts_per_minute: int = 600

    def __post_init__(self) -> None:
        """Reject invalid limits for decoded and explicitly constructed settings."""
        for name in ("max_in_flight", "starts_per_minute"):
            value = getattr(self, name)
            if type(value) is not int or value <= 0:
                raise ValueError(f"{name} must be a positive integer")


class LoggingSettings(msgspec.Struct, kw_only=True, forbid_unknown_fields=True):
    """Standalone file logging settings."""

    level: str = "INFO"

    def __post_init__(self) -> None:
        """Validate and normalize the logging level."""
        self.level = _normalize_logging_level(self.level)


class _Config(msgspec.Struct, kw_only=True, forbid_unknown_fields=True):
    scheduler: SchedulerSettings = msgspec.field(default_factory=SchedulerSettings)
    logging: LoggingSettings = msgspec.field(default_factory=LoggingSettings)


@dataclass(slots=True, kw_only=True)
class EveLinkSettings:
    """Resolved application directory and typed configuration."""

    application_directory: Path
    scheduler: SchedulerSettings
    logging: LoggingSettings


def _read_env_file(path: Path) -> dict[str, str | None]:
    try:
        with path.open(encoding="utf-8") as file:
            return dotenv_values(stream=file, interpolate=False)
    except FileNotFoundError:
        return {}


def _resolve_application_directory(application_directory: str | Path | None) -> Path:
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
    """Resolve and validate rewrite settings without creating files or directories.

    Args:
        application_directory: Explicit directory, overriding environment and dotenv.

    Returns:
        Settings containing the resolved absolute directory and TOML values.

    Raises:
        ValueError: If the directory or TOML settings are invalid.
        OSError: If an environment file or configuration file cannot be read.
    """
    directory = _resolve_application_directory(application_directory)
    config_path = directory / "config.toml"
    try:
        content = config_path.read_bytes()
    except FileNotFoundError:
        if config_path.is_symlink():
            raise
        config = _Config()
    else:
        config = msgspec.toml.decode(content, type=_Config)

    return _settings_from_config(directory, config)


def _settings_from_config(directory: Path, config: _Config) -> EveLinkSettings:
    return EveLinkSettings(
        application_directory=directory,
        scheduler=config.scheduler,
        logging=config.logging,
    )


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
    directory = _resolve_application_directory(application_directory)
    config_path = directory / "config.toml"
    try:
        config_path.lstat()
    except FileNotFoundError:
        pass
    else:
        config = msgspec.toml.decode(config_path.read_bytes(), type=_Config)
        return _settings_from_config(directory, config)

    content = files("pfmsoft.eve_link").joinpath("default_config.toml").read_bytes()
    if msgspec.toml.decode(content, type=_Config) != _Config():
        raise ValueError("default configuration does not match settings defaults")
    try:
        directory.mkdir(parents=True, exist_ok=True)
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
                pass
        finally:
            if temporary_path is not None:
                temporary_path.unlink()
    except OSError as error:
        raise OSError(
            f"Unable to initialize configuration '{config_path}': {error}"
        ) from error

    config = msgspec.toml.decode(config_path.read_bytes(), type=_Config)
    return _settings_from_config(directory, config)
