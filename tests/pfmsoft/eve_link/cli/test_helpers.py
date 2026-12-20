"""Tests for CLI helper utilities."""

from pathlib import Path
from types import SimpleNamespace

import pytest

from pfmsoft.eve_link.cli import helpers
from pfmsoft.eve_link.configuration import (
    SETTINGS_KEY,
    EveLinkSettings,
    LoggingSettings,
    SchedulerSettings,
)


class _FakeStdin:
    """Simple stdin stub with controllable TTY behavior."""

    def __init__(self, text: str, *, is_tty: bool) -> None:
        self._text = text
        self._is_tty = is_tty

    def isatty(self) -> bool:
        """Report whether stdin is interactive."""
        return self._is_tty

    def read(self) -> str:
        """Return the prepared stdin payload."""
        return self._text


class _FakeConsole:
    """Collect console messages for assertions."""

    def __init__(self) -> None:
        self.messages: list[str] = []

    def print(self, message: str) -> None:
        """Store printed messages."""
        self.messages.append(message)


class _FakeSchemaManager:
    """Minimal schema cache manager stub for get_schema tests."""

    def __init__(
        self,
        *,
        entries: list[SimpleNamespace] | None = None,
        loaded: dict[str, object] | None = None,
        load_error: Exception | None = None,
    ) -> None:
        self._entries = entries or []
        self._loaded = loaded or {}
        self._load_error = load_error
        self.load_calls: list[str] = []

    def list_entries(self) -> list[SimpleNamespace]:
        """Return configured cache entries."""
        return self._entries

    def load(self, *, compatibility_date: str) -> object:
        """Load a schema or raise the configured error."""
        self.load_calls.append(compatibility_date)
        if self._load_error is not None:
            raise self._load_error
        return self._loaded[compatibility_date]


@pytest.fixture
def settings(tmp_path: Path) -> EveLinkSettings:
    """Build EveLink settings rooted in the pytest temp directory."""
    return EveLinkSettings(
        application_directory=tmp_path / "app",
        scheduler=SchedulerSettings(),
        logging=LoggingSettings(),
    )


def test_get_stdin_reads_non_interactive_input(monkeypatch: pytest.MonkeyPatch) -> None:
    """Return piped stdin content when stdin is not a TTY."""
    monkeypatch.setattr(helpers.sys, "stdin", _FakeStdin("payload", is_tty=False))

    assert helpers.get_stdin() == "payload"


def test_get_stdin_rejects_interactive_terminal(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Require a file or pipe instead of interactive stdin."""
    monkeypatch.setattr(helpers.sys, "stdin", _FakeStdin("", is_tty=True))

    with pytest.raises(ValueError, match="pipe data via stdin"):
        helpers.get_stdin()


def test_get_eve_link_settings_from_context_returns_stored_settings(
    settings: EveLinkSettings,
) -> None:
    """Read the app settings from the Typer context object."""
    ctx = SimpleNamespace(obj={SETTINGS_KEY: settings})

    assert helpers.get_eve_link_settings_from_context(ctx) is settings


@pytest.mark.parametrize("obj", [None, {}, {SETTINGS_KEY: "invalid"}])
def test_get_eve_link_settings_from_context_rejects_invalid_settings(
    obj: object,
) -> None:
    """Embedded commands report missing or invalid settings explicitly."""
    ctx = SimpleNamespace(obj=obj)

    with pytest.raises(TypeError, match="settings"):
        helpers.get_eve_link_settings_from_context(ctx)


def test_staged_output_file_publishes_only_after_success(tmp_path: Path) -> None:
    """Multiple writes remain private until the completed file is published."""
    destination = tmp_path / "output.json"
    destination.write_text("original", encoding="utf-8")

    with helpers.staged_output_file(
        source=Path("-"), destination=destination, overwrite=True
    ) as stream:
        stream.write("[")
        stream.write("1]")
        assert destination.read_text(encoding="utf-8") == "original"

    assert destination.read_text(encoding="utf-8") == "[1]"


def test_staged_output_file_preserves_destination_on_failure(tmp_path: Path) -> None:
    """Failed output does not replace a previously published file."""
    destination = tmp_path / "output.json"
    destination.write_text("original", encoding="utf-8")

    with (
        pytest.raises(OSError, match="write failed"),
        helpers.staged_output_file(
            source=Path("-"), destination=destination, overwrite=True
        ) as stream,
    ):
        stream.write("partial")
        raise OSError("write failed")

    assert destination.read_text(encoding="utf-8") == "original"
    assert list(tmp_path.iterdir()) == [destination]
