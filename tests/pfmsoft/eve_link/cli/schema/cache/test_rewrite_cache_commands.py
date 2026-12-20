"""Tests for rewrite schema cache list and clear commands."""

from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from pfmsoft.eve_link.cli import schema as schema_command
from pfmsoft.eve_link.cli.schema.cache import clear as clear_command
from pfmsoft.eve_link.cli.schema.cache import list as list_command

runner = CliRunner()


def test_cache_clear_requires_date_or_all(tmp_path: Path) -> None:
    """Clear rejects invocations without one unambiguous selector."""
    result = runner.invoke(clear_command.app, [])
    assert result.exit_code != 0
    assert "provide --date DATE or --all" in result.stderr


def test_cache_clear_all_reports_count(monkeypatch, tmp_path: Path) -> None:
    """Clear all returns the legacy cache manager count."""

    class Manager:
        def clear_all(self) -> int:
            return 3

    monkeypatch.setattr(
        clear_command,
        "get_eve_link_settings_from_context",
        lambda _ctx: SimpleNamespace(application_directory=tmp_path),
    )
    monkeypatch.setattr(
        clear_command, "SchemaCacheManager", lambda **_kwargs: Manager()
    )

    result = runner.invoke(clear_command.app, ["--all"])
    assert result.exit_code == 0
    assert "Cleared 3 cached schema(s)." in result.stderr


def test_cache_list_outputs_markdown_table(monkeypatch, tmp_path: Path) -> None:
    """Cache list emits a plain markdown table to stdout."""

    class Manager:
        def list_entries(self) -> list[SimpleNamespace]:
            return [
                SimpleNamespace(
                    compatibility_date="2026-11-19",
                    timestamp="2026-11-19T12:00:00Z",
                )
            ]

    monkeypatch.setattr(
        list_command,
        "get_eve_link_settings_from_context",
        lambda _ctx: SimpleNamespace(application_directory=tmp_path),
    )
    monkeypatch.setattr(list_command, "SchemaCacheManager", lambda **_kwargs: Manager())

    result = runner.invoke(list_command.app, ["--plain"])
    assert result.exit_code == 0
    assert "# Cached ESI schema entries" in result.stdout
    assert "Compatibility Date" in result.stdout


@pytest.mark.parametrize(
    ("checked_at", "expected"),
    [
        (None, "not yet been performed"),
        (datetime.now(UTC) - timedelta(days=8), "more than one week old"),
    ],
)
def test_schema_check_reports_stale_date_metadata(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    checked_at: object,
    expected: str,
) -> None:
    """Schema check warns without performing a network refresh."""

    class Manager:
        def list_entries(self) -> list[SimpleNamespace]:
            return [SimpleNamespace()]

        def compatibility_dates_checked_at(self) -> object:
            return checked_at

    monkeypatch.setattr(
        "pfmsoft.eve_link.cli.schema.get_eve_link_settings_from_context",
        lambda _ctx: SimpleNamespace(application_directory=tmp_path),
    )
    monkeypatch.setattr(
        "pfmsoft.eve_link.cli.schema.SchemaCacheManager",
        lambda **_kwargs: Manager(),
    )

    result = runner.invoke(schema_command.app, ["check"])
    assert result.exit_code == 0
    assert expected in result.stderr
