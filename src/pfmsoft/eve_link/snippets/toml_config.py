# /// script
# requires-python = ">=3.15"
# [tool.uv]
# exclude-newer = "1 week"
# ///
"""Load, initialize, back up, and reset TOML configuration files.

Version: 1.1.0
Source Url: https://gist.github.com/768678221a4deeccd6ad0a45a726b0c6
Release Date: 2026-12-16

This snippet offers reusable file lifecycle operations for TOML configuration.
Applications own schema validation and default content. Backups use the name
`config.<filesystem-safe-iso-timestamp>.toml.bak`.

"""

import os
import shutil
import tempfile
import tomllib
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal


def filesystem_safe_iso_timestamp(
    timespec: Literal[
        "auto", "hours", "minutes", "seconds", "milliseconds", "microseconds"
    ] = "microseconds",
) -> str:
    """Format the current UTC time as a filesystem-safe ISO 8601 timestamp.

    Args:
        timespec: Precision of the timestamp, as accepted by ``datetime.isoformat``.

    Returns:
        A UTC ISO 8601 timestamp with colons replaced by hyphens.

    Raises:
        ValueError: If ``timespec`` is not supported by ``datetime.isoformat``.
    """
    return datetime.now(UTC).isoformat(timespec=timespec).replace(":", "-")


def load_config[ConfigT](
    path: str | Path,
    validator: Callable[[dict[str, Any]], ConfigT],
) -> ConfigT:
    """Load TOML and return the validated config object.

    Args:
        path: Path to the TOML configuration file.
        validator: Callable that validates the parsed data and creates a config
            object.

    Returns:
        The config object returned by ``validator``.

    Raises:
        OSError: If the file cannot be opened or read.
        tomllib.TOMLDecodeError: If the file does not contain valid TOML.
    """
    with Path(path).open("rb") as config_file:
        raw_config = tomllib.load(config_file)
    return validator(raw_config)


def backup_config(path: str | Path) -> Path:
    """Create a timestamped sibling backup without overwriting an existing file.

    Args:
        path: Path to the configuration file to back up.

    Returns:
        Path to the created backup file.

    Raises:
        FileNotFoundError: If the configuration file does not exist.
        FileExistsError: If the timestamped backup path already exists.
        OSError: If the file or its metadata cannot be copied.
    """
    config_path = Path(path)
    timestamp = filesystem_safe_iso_timestamp()
    backup_path = config_path.with_name(
        f"{config_path.stem}.{timestamp}{config_path.suffix}.bak"
    )

    backup_created = False
    try:
        with config_path.open("rb") as source, backup_path.open("xb") as destination:
            backup_created = True
            shutil.copyfileobj(source, destination)
        shutil.copystat(config_path, backup_path)
    except OSError:
        if backup_created:
            backup_path.unlink(missing_ok=True)
        raise

    return backup_path


def initialize_config(path: str | Path, content: str) -> bool:
    """Create a configuration file without replacing an existing file.

    Args:
        path: Path to the configuration file.
        content: UTF-8 content for a newly created file.

    Returns:
        ``True`` when the file was created, otherwise ``False``.

    Raises:
        OSError: If the file cannot be created.
    """
    config_path = Path(path)
    try:
        with config_path.open("x", encoding="utf-8") as config_file:
            config_file.write(content)
    except FileExistsError:
        return False
    return True


def replace_config(path: str | Path, content: str) -> None:
    """Atomically replace a configuration file with UTF-8 content.

    Args:
        path: Path to the configuration file.
        content: New file content.

    Raises:
        OSError: If the temporary file cannot be written or replaced.
    """
    config_path = Path(path)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=config_path.parent,
            prefix=f".{config_path.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            temporary_file.write(content)
        os.replace(temporary_path, config_path)
    except OSError:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        raise


def reset_config(path: str | Path, content: str) -> Path | None:
    """Reset a configuration file, backing up existing content first.

    Args:
        path: Path to the configuration file.
        content: New UTF-8 content.

    Returns:
        The backup path when an existing file was reset, otherwise ``None``.

    Raises:
        OSError: If initialization, backup, or replacement fails.
    """
    config_path = Path(path)
    if config_path.exists():
        backup_path = backup_config(config_path)
        replace_config(config_path, content)
        return backup_path

    if not initialize_config(config_path, content):
        raise FileExistsError(
            f"Configuration file appeared during reset: {config_path}"
        )
    return None
