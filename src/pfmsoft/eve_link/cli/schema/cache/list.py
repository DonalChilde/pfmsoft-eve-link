"""List cached ESI schema entries."""

from typing import Annotated

import typer

from pfmsoft.eve_link.cli.helpers import get_eve_link_settings_from_context
from pfmsoft.eve_link.schema.cache.schema_cache_disk import SchemaCacheManager
from pfmsoft.eve_link.snippets.markdown_tables import MarkdownTable

app = typer.Typer(no_args_is_help=True)


@app.command(name="list", help="List cached ESI schema entries.")
def list_cache(
    ctx: typer.Context,
    plain: Annotated[
        bool,
        typer.Option(
            "--plain",
            help="Display output as plain-text markdown instead of rendered markdown.",
        ),
    ] = False,
):
    """List all cached ESI schema entries as a markdown table.

    Columns:
        Compatibility Date: Schema version date in YYYY-MM-DD format.
        Fetched At: UTC timestamp of when the schema was fetched, or empty.
    """
    # ctx is an invisible typer context parameter — not documented in help.
    settings = get_eve_link_settings_from_context(ctx)
    manager = SchemaCacheManager(
        cache_directory=settings.application_directory / "schema_cache"
    )
    entries = manager.list_entries()
    table = MarkdownTable(headers=["Compatibility Date", "Fetched At"])
    for entry in entries:
        fetched_at = entry.timestamp if entry.timestamp is not None else ""
        table.add_row([entry.compatibility_date, fetched_at])
    report = f"# Cached ESI schema entries\n\n{table.render()}"
    typer.echo(report)
