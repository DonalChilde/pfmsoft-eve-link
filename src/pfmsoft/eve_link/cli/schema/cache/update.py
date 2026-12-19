"""Fetch and save ESI schemas to the local cache."""

from typing import Annotated

import typer

from pfmsoft.eve_link.cli.helpers import get_eve_link_settings_from_context
from pfmsoft.eve_link.http import HttpTransportAdapter
from pfmsoft.eve_link.schema.cache.schema_cache_disk import (
    SchemaCacheEntry,
    SchemaCacheManager,
)
from pfmsoft.eve_link.schema_provider import SchemaProvider

app = typer.Typer(no_args_is_help=True)


@app.command(name="update", help="Fetch and save ESI schemas to the local cache.")
def update_cache(
    ctx: typer.Context,
    plain: Annotated[
        bool,
        typer.Option(
            "--plain",
            help="Display the output in plain text instead of Rich Markdown.",
        ),
    ] = False,
    quiet: Annotated[
        bool,
        typer.Option(
            "--quiet",
            help="Suppress status output.",
        ),
    ] = False,
):
    """Fetch and save ESI schemas to the local cache.

    Exactly one of --date or --all must be provided.

    With --all, fetches schemas for every available compatibility date from ESI.
    Existing entries for a date are replaced.

    Examples:
        Cache schema for a specific date:
            eve-link schema cache update --date 2026-06-09

        Cache all available schemas:
            eve-link schema cache update --all
    """
    # ctx is an invisible typer context parameter — not documented in help.
    settings = get_eve_link_settings_from_context(ctx)
    cache_directory = settings.application_directory / "schema_cache"
    manager = SchemaCacheManager(cache_directory=cache_directory)
    current_entries = manager.list_entries()
    provider = SchemaProvider(cache_directory=cache_directory)

    import asyncio

    transport = HttpTransportAdapter(
        timeout_seconds=60,
        user_agent="eve-link",
    )

    async def refresh() -> tuple[str, ...]:
        try:
            return await provider.refresh(transport)
        finally:
            await transport.close()

    try:
        asyncio.run(refresh())
    except Exception as error:
        typer.echo(f"Unable to refresh schema cache: {error}", err=True)
        raise typer.Exit(code=1) from error

    updated_entries = manager.list_entries()
    report = _build_update_report(current_entries, updated_entries)
    if not quiet:
        typer.echo(report)


def _build_update_report(
    current_entries: list[SchemaCacheEntry], updated_entries: list[SchemaCacheEntry]
) -> str:
    """Build a report of the cache update operation as markdown."""
    output = ["# ESI Schema Cache Update Report", ""]
    output.append("## Before Update")
    output.append(_build_cache_entries(current_entries))
    output.append("")
    output.append("## After Update")
    output.append(_build_cache_entries(updated_entries))
    return "\n".join(output)


def _build_cache_entries(entries: list[SchemaCacheEntry]) -> str:
    """Build a markdown table of cache entries."""
    lines = [
        "| Compatibility Date | Fetched At |",
        "|---|---|",
    ]
    lines.extend(
        f"| {entry.compatibility_date} | {entry.timestamp or 'None'} |"
        for entry in entries
    )
    return "\n".join(lines)
