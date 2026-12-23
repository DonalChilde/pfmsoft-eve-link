"""Tests for CLI helper utilities."""

from pathlib import Path

import pytest
from typer import Context, Typer
from typer.main import get_command

from pfmsoft.eve_link.cli import helpers
from pfmsoft.eve_link.settings import (
    SETTINGS_KEY,
    EveLinkSettings,
)
from tests.pfmsoft.eve_link.settings_helpers import make_settings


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


@pytest.fixture
def settings(tmp_path: Path) -> EveLinkSettings:
    """Build EveLink settings rooted in the pytest temp directory."""
    return make_settings(
        application_directory=tmp_path / "app",
        max_in_flight=10,
        starts_per_minute=600,
        log_level="INFO",
    )


def _context(obj: object) -> Context:
    app = Typer()

    @app.command()
    def command() -> None:
        pass

    return Context(get_command(app), obj=obj)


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
    ctx = _context({SETTINGS_KEY: settings})

    assert helpers.get_eve_link_settings_from_context(ctx) is settings


@pytest.mark.parametrize("obj", [None, {}, {SETTINGS_KEY: "invalid"}])
def test_get_eve_link_settings_from_context_rejects_invalid_settings(
    obj: object,
) -> None:
    """Embedded commands report missing or invalid settings explicitly."""
    ctx = _context(obj)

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
