"""Tests for rewrite schema cache list and clear commands."""

import json
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from typing import Self

import pytest
from typer import Context
from typer.testing import CliRunner

from pfmsoft.eve_link.cli import schema as schema_command
from pfmsoft.eve_link.cli.schema.cache import clear as clear_command
from pfmsoft.eve_link.cli.schema.cache import list as list_command
from pfmsoft.eve_link.schema.cache.schema_cache_disk import SchemaCacheManager
from pfmsoft.eve_link.schema.models import EsiSchema
from pfmsoft.eve_link.schema_provider import SchemaProvider
from pfmsoft.eve_link.settings import EveLinkSettings
from tests.pfmsoft.eve_link.settings_helpers import make_settings

runner = CliRunner()


def _settings(directory: Path) -> EveLinkSettings:
    return make_settings(application_directory=directory)


def _settings_getter(directory: Path) -> Callable[[Context], EveLinkSettings]:
    def get_settings(_ctx: Context) -> EveLinkSettings:
        return _settings(directory)

    return get_settings


def test_cache_clear_requires_date_or_all(tmp_path: Path) -> None:
    """Clear rejects invocations without one unambiguous selector."""
    result = runner.invoke(clear_command.app, [])
    assert result.exit_code != 0
    assert "provide --date DATE or --all" in result.stderr


def test_cache_clear_all_reports_count(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Clear all returns the legacy cache manager count."""

    class Manager:
        def clear_all(self) -> int:
            return 3

    def manager(*, cache_directory: Path) -> Manager:
        return Manager()

    monkeypatch.setattr(
        clear_command,
        "get_eve_link_settings_from_context",
        _settings_getter(tmp_path),
    )
    monkeypatch.setattr(clear_command, "SchemaCacheManager", manager)

    result = runner.invoke(clear_command.app, ["--all"])
    assert result.exit_code == 0
    assert "Cleared 3 cached schema(s)." in result.stderr


def test_cache_list_outputs_markdown_table(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Cache list emits a plain markdown table to stdout."""

    class Manager:
        def list_entries(self) -> list[SimpleNamespace]:
            return [
                SimpleNamespace(
                    compatibility_date="2026-11-19",
                    timestamp="2026-11-19T12:00:00Z",
                )
            ]

    def manager(*, cache_directory: Path) -> Manager:
        return Manager()

    monkeypatch.setattr(
        list_command,
        "get_eve_link_settings_from_context",
        _settings_getter(tmp_path),
    )
    monkeypatch.setattr(list_command, "SchemaCacheManager", manager)

    result = runner.invoke(list_command.app, ["--plain"])
    assert result.exit_code == 0
    assert "# Cached ESI schema entries" in result.stdout
    assert "Compatibility Date" in result.stdout


def test_schema_list_displays_known_fetch_times(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The registered list command displays timestamps without inventing missing ones."""
    provider = SchemaProvider(cache_directory=tmp_path / "schema_cache")
    raw_schema: dict[str, object] = {
        "openapi": "3.1.0",
        "info": {"version": "2026-11-19"},
        "servers": [{"url": "https://example.test"}],
        "paths": {
            "/status/": {
                "get": {
                    "operationId": "GetStatus",
                    "responses": {"200": {"description": "ok"}},
                }
            }
        },
    }
    provider.manager.save(
        schema=EsiSchema.from_raw_schema(raw_schema, timestamp="2026-12-01T12:00:00Z")
    )
    provider.save_raw_schema(
        {
            "openapi": "3.1.0",
            "info": {"version": "2026-12-10"},
            "servers": [{"url": "https://example.test"}],
            "paths": raw_schema["paths"],
        }
    )
    monkeypatch.setattr(
        schema_command,
        "get_eve_link_settings_from_context",
        _settings_getter(tmp_path),
    )

    result = runner.invoke(schema_command.app, ["list"])

    assert result.exit_code == 0
    assert "2026-11-19" in result.stdout
    assert "2026-12-01T12:00:00Z" in result.stdout
    missing_row = next(
        line for line in result.stdout.splitlines() if "2026-12-10" in line
    )
    assert missing_row.split("|")[2].strip() == ""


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

    class Schema:
        async def list(self) -> tuple[str, ...]:
            return ("2026-11-19",)

    class Facade:
        schema = Schema()

        async def __aenter__(self) -> Self:
            return self

        async def __aexit__(self, *args: object) -> None:
            return None

    def manager(*, cache_directory: Path) -> Manager:
        return Manager()

    def facade(_ctx: Context) -> Facade:
        return Facade()

    monkeypatch.setattr(
        "pfmsoft.eve_link.cli.schema.get_eve_link_settings_from_context",
        _settings_getter(tmp_path),
    )
    monkeypatch.setattr(
        "pfmsoft.eve_link.cli.schema.SchemaCacheManager",
        manager,
    )
    monkeypatch.setattr(schema_command, "_facade", facade)

    result = runner.invoke(schema_command.app, ["check"])
    assert result.exit_code == 0
    assert expected in result.stderr


def test_schema_export_reads_cached_raw_document(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Direct export does not fetch a schema and preserves raw references."""
    provider = SchemaProvider(cache_directory=tmp_path / "schema_cache")
    provider.save_raw_schema(
        {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "servers": [{"url": "https://example.test"}],
            "paths": {
                "/status/": {
                    "get": {
                        "operationId": "GetStatus",
                        "responses": {"200": {"description": "ok"}},
                    }
                }
            },
        }
    )
    monkeypatch.setattr(
        schema_command,
        "get_eve_link_settings_from_context",
        _settings_getter(tmp_path),
    )

    result = runner.invoke(
        schema_command.app,
        ["export", "--date", "2026-11-19", "--format", "raw"],
    )

    assert result.exit_code == 0
    assert json.loads(result.stdout)["info"]["version"] == "2026-11-19"


def test_schema_export_all_requires_directory(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """All-date export writes one file per cached date, never to stdout."""
    provider = SchemaProvider(cache_directory=tmp_path / "schema_cache")
    for date in ("2026-10-21", "2026-11-19"):
        provider.save_raw_schema(
            {
                "openapi": "3.1.0",
                "info": {"version": date},
                "servers": [{"url": "https://example.test"}],
                "paths": {
                    "/status/": {
                        "get": {
                            "operationId": "GetStatus",
                            "responses": {"200": {"description": "ok"}},
                        }
                    }
                },
            }
        )
    monkeypatch.setattr(
        schema_command,
        "get_eve_link_settings_from_context",
        _settings_getter(tmp_path),
    )
    output = tmp_path / "exports"

    result = runner.invoke(schema_command.app, ["export", "--all", "--to", str(output)])

    assert result.exit_code == 0
    assert sorted(path.name for path in output.iterdir()) == [
        "schema_2026-10-21_raw.json",
        "schema_2026-11-19_raw.json",
    ]


def test_schema_changelog_reads_cached_publication(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Direct changelog output uses the cache set, not a live request."""
    provider = SchemaProvider(cache_directory=tmp_path / "schema_cache")
    manager = vars(provider)["_manager"]
    assert isinstance(manager, SchemaCacheManager)
    manager.save_changelog({"changes": ["updated"]})
    monkeypatch.setattr(
        schema_command,
        "get_eve_link_settings_from_context",
        _settings_getter(tmp_path),
    )

    result = runner.invoke(schema_command.app, ["changelog"])

    assert result.exit_code == 0
    assert json.loads(result.stdout) == {"changes": ["updated"]}
