# /// script
# requires-python = ">=3.15"
# dependencies = [
#   "pytest>=9.2.0",
#   "pytest-cov>=7.1.0",
#   "ruff>=0.17.6",
# ]
# [tool.uv]
# exclude-newer = "1 week"
# ///
"""Tests for reusable TOML configuration file operations."""

import sys
from dataclasses import dataclass
from datetime import UTC, datetime, tzinfo
from pathlib import Path
from typing import Self

import pytest

from pfmsoft.eve_link.snippets import toml_config


@dataclass
class AppConfig:
    """Minimal application configuration used by the loading tests."""

    name: str


def test_load_config_returns_validator_created_object(tmp_path: Path):
    """Load TOML data and return the object created by the validator."""
    config_path = tmp_path / "config.toml"
    config_path.write_text('name = "example"\n', encoding="utf-8")

    config = toml_config.load_config(
        config_path,
        lambda raw: AppConfig(name=raw["name"]),
    )

    assert config == AppConfig(name="example")


def test_load_config_missing_file_raises_file_not_found(tmp_path: Path):
    """Raise FileNotFoundError when the requested TOML file is absent."""
    with pytest.raises(FileNotFoundError):
        toml_config.load_config(
            tmp_path / "missing.toml", lambda raw: AppConfig(raw["name"])
        )


def test_filesystem_safe_iso_timestamp_accepts_timespec(
    monkeypatch: pytest.MonkeyPatch,
):
    """Format a fixed UTC time using the requested ISO timestamp timespec."""

    class FixedDateTime(datetime):
        @classmethod
        def now(cls, tz: tzinfo | None = None) -> Self:
            return cls(2026, 12, 15, 2, 50, 6, tzinfo=tz or UTC)

    monkeypatch.setattr(toml_config, "datetime", FixedDateTime)

    assert (
        toml_config.filesystem_safe_iso_timestamp("minutes") == "2026-12-15T02-50+00-00"
    )


def test_backup_config_copies_contents_and_uses_safe_timestamp(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
):
    """Copy configuration contents to a timestamped, filesystem-safe backup."""

    class FixedDateTime(datetime):
        @classmethod
        def now(cls, tz: tzinfo | None = None) -> Self:
            return cls(2026, 12, 15, 2, 50, 6, tzinfo=tz or UTC)

    config_path = tmp_path / "config.toml"
    config_path.write_bytes(b'name = "example"\n')
    monkeypatch.setattr(toml_config, "datetime", FixedDateTime)

    backup_path = toml_config.backup_config(config_path)

    assert backup_path.name == ("config.2026-12-15T02-50-06.000000+00-00.toml.bak")
    assert backup_path.read_bytes() == config_path.read_bytes()


def test_backup_config_does_not_overwrite_existing_backup(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
):
    """Reject an existing timestamped backup without modifying it."""

    class FixedDateTime(datetime):
        @classmethod
        def now(cls, tz: tzinfo | None = None) -> Self:
            return cls(2026, 12, 15, 2, 50, 6, tzinfo=tz or UTC)

    config_path = tmp_path / "config.toml"
    config_path.write_text('name = "new"\n', encoding="utf-8")
    backup_path = tmp_path / "config.2026-12-15T02-50-06.000000+00-00.toml.bak"
    backup_path.write_text("existing backup\n", encoding="utf-8")
    monkeypatch.setattr(toml_config, "datetime", FixedDateTime)

    with pytest.raises(FileExistsError):
        toml_config.backup_config(config_path)

    assert backup_path.read_text(encoding="utf-8") == "existing backup\n"


def test_backup_config_removes_partial_file_after_copy_failure(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A failed copy leaves neither a complete nor partial backup."""
    config_path = tmp_path / "config.toml"
    config_path.write_text('name = "original"\n', encoding="utf-8")

    def fail_copy(source: object, destination: object) -> None:
        raise OSError("copy failed")

    monkeypatch.setattr(toml_config.shutil, "copyfileobj", fail_copy)

    with pytest.raises(OSError, match="copy failed"):
        toml_config.backup_config(config_path)

    assert not list(tmp_path.glob("config.*.toml.bak"))


def test_initialize_config_creates_file_without_replacing_existing(
    tmp_path: Path,
) -> None:
    """Initialization is exclusive and reports whether it created the file."""
    config_path = tmp_path / "config.toml"

    assert toml_config.initialize_config(config_path, "# default\n") is True
    assert config_path.read_text(encoding="utf-8") == "# default\n"
    assert toml_config.initialize_config(config_path, "# replacement\n") is False
    assert config_path.read_text(encoding="utf-8") == "# default\n"


def test_replace_config_replaces_content_atomically(tmp_path: Path) -> None:
    """Replacement writes the requested content and removes its temporary file."""
    config_path = tmp_path / "config.toml"
    config_path.write_text("old = true\n", encoding="utf-8")

    toml_config.replace_config(config_path, "# new default\n")

    assert config_path.read_text(encoding="utf-8") == "# new default\n"
    assert not list(tmp_path.glob(".config.toml.*.tmp"))


def test_replace_config_failure_preserves_original(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A failed replacement leaves the destination and no temporary file."""
    config_path = tmp_path / "config.toml"
    config_path.write_text("old = true\n", encoding="utf-8")

    def fail_replace(source: object, destination: object) -> None:
        raise OSError("replace failed")

    monkeypatch.setattr(toml_config.os, "replace", fail_replace)

    with pytest.raises(OSError, match="replace failed"):
        toml_config.replace_config(config_path, "# new default\n")

    assert config_path.read_text(encoding="utf-8") == "old = true\n"
    assert not list(tmp_path.glob(".config.toml.*.tmp"))


def test_reset_config_backs_up_and_replaces_existing_file(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Reset preserves original bytes in a backup before replacing the file."""

    class FixedDateTime(datetime):
        @classmethod
        def now(cls, tz: tzinfo | None = None) -> Self:
            return cls(2026, 12, 15, 2, 50, 6, tzinfo=tz or UTC)

    config_path = tmp_path / "config.toml"
    config_path.write_bytes(b"invalid = [")
    monkeypatch.setattr(toml_config, "datetime", FixedDateTime)

    backup_path = toml_config.reset_config(config_path, "# default\n")

    assert backup_path is not None
    assert backup_path.read_bytes() == b"invalid = ["
    assert config_path.read_text(encoding="utf-8") == "# default\n"


def test_reset_config_creates_missing_file_without_backup(tmp_path: Path) -> None:
    """Reset creates an absent config without manufacturing a backup."""
    config_path = tmp_path / "config.toml"

    assert toml_config.reset_config(config_path, "# default\n") is None
    assert config_path.read_text(encoding="utf-8") == "# default\n"


def test_reset_config_replacement_failure_preserves_original(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A replacement failure after backup leaves the original config intact."""
    config_path = tmp_path / "config.toml"
    config_path.write_text("old = true\n", encoding="utf-8")

    def fail_replace(source: object, destination: object) -> None:
        raise OSError("replace failed")

    monkeypatch.setattr(toml_config.os, "replace", fail_replace)

    with pytest.raises(OSError, match="replace failed"):
        toml_config.reset_config(config_path, "# default\n")

    assert config_path.read_text(encoding="utf-8") == "old = true\n"
    backups = list(tmp_path.glob("config.*.toml.bak"))
    assert len(backups) == 1
    assert backups[0].read_text(encoding="utf-8") == "old = true\n"
    assert not list(tmp_path.glob(".config.toml.*.tmp"))


if __name__ == "__main__":
    # Pass any extra CLI args (e.g., -v, -k) straight to pytest
    sys.exit(pytest.main([__file__, *sys.argv[1:]]))
