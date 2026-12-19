"""Tests for rewrite schema cache documentation output."""

from pathlib import Path
from types import SimpleNamespace

from typer.testing import CliRunner

from pfmsoft.eve_link.cli.schema.cache import doc as doc_command

runner = CliRunner()


def test_cache_doc_writes_atomic_markdown_file(monkeypatch, tmp_path: Path) -> None:
    """Schema docs are staged beside the destination and published atomically."""

    class Manager:
        def list_entries(self) -> list[SimpleNamespace]:
            return [SimpleNamespace(compatibility_date="2026-11-19")]

        def load(self, *, compatibility_date: str) -> object:
            return object()

    monkeypatch.setattr(
        doc_command,
        "get_eve_link_settings_from_context",
        lambda _ctx: SimpleNamespace(schema_cache_directory=tmp_path),
    )
    monkeypatch.setattr(
        doc_command,
        "SchemaCacheManager",
        lambda **_kwargs: Manager(),
    )
    monkeypatch.setattr(
        doc_command,
        "generate_esi_schema_markdown_report",
        lambda *, schema: "# Cached Schema Doc\n",
    )
    destination = tmp_path / "docs"

    result = runner.invoke(
        doc_command.app,
        ["--date", "2026-11-19", "--to", str(destination), "--overwrite", "--quiet"],
    )

    assert result.exit_code == 0
    output = destination / "schema_docs_2026-11-19.md"
    assert output.read_text(encoding="utf-8") == "# Cached Schema Doc\n"
