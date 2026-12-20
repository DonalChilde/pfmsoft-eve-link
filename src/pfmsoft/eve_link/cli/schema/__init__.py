"""Schema CLI command group."""

from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Annotated

import typer

app = typer.Typer(
    no_args_is_help=True,
    name="schema",
    help="Commands for fetching and working with ESI schemas.",
)

from pfmsoft.eve_link.cli.helpers import get_eve_link_settings_from_context
from pfmsoft.eve_link.schema.cache.schema_cache_disk import SchemaCacheManager


@app.command("list")
def list_cache(
    ctx: typer.Context,
    plain: Annotated[
        bool,
        typer.Option("--plain", help="Print the cache table as plain Markdown."),
    ] = False,
) -> None:
    """List compatibility dates in the local schema cache."""
    del plain
    settings = get_eve_link_settings_from_context(ctx)
    manager = SchemaCacheManager(
        cache_directory=settings.application_directory / "schema_cache"
    )
    entries = manager.list_entries()
    typer.echo("| Compatibility Date | Fetched At |")
    typer.echo("|---|---|")
    for entry in entries:
        typer.echo(f"| {entry.compatibility_date} | {entry.timestamp or ''} |")


@app.command("check")
def check_cache(ctx: typer.Context) -> None:
    """Check whether the local schema cache has a usable entry set."""
    settings = get_eve_link_settings_from_context(ctx)
    manager = SchemaCacheManager(
        cache_directory=settings.application_directory / "schema_cache"
    )
    entries = manager.list_entries()
    if not entries:
        typer.echo("No cached ESI schemas are available.", err=True)
        raise typer.Exit(code=1)
    typer.echo(f"Cached ESI schemas: {len(entries)}")
    checked_at = manager.compatibility_dates_checked_at()
    if checked_at is None:
        typer.echo(
            "Compatibility-date check has not yet been performed; "
            "run `eve-link schema refresh`.",
            err=True,
        )
    elif datetime.now(UTC) - checked_at > timedelta(days=7):
        typer.echo(
            "Compatibility-date check is more than one week old; "
            "run `eve-link schema refresh`.",
            err=True,
        )


@app.command("refresh")
def refresh_cache(
    ctx: typer.Context,
    quiet: Annotated[
        bool,
        typer.Option("--quiet", help="Suppress status output."),
    ] = False,
) -> None:
    """Refresh all missing compatibility-date schemas."""
    from .cache.update import update_cache

    update_cache(ctx=ctx, plain=False, quiet=quiet)


@app.command("doc")
def document_cache(
    ctx: typer.Context,
    compatibility_date: Annotated[
        str,
        typer.Option("--date", metavar="YYYY-MM-DD"),
    ],
    file_out: Annotated[
        Path,
        typer.Option("--to", allow_dash=True),
    ] = Path("-"),
    overwrite: Annotated[
        bool,
        typer.Option("--overwrite"),
    ] = False,
    plain: Annotated[
        bool,
        typer.Option("--plain"),
    ] = False,
    quiet: Annotated[
        bool,
        typer.Option("--quiet"),
    ] = False,
) -> None:
    """Generate Markdown documentation from a cached schema."""
    from .cache.doc import doc_cache

    doc_cache(
        ctx=ctx,
        compatibility_date=compatibility_date,
        file_out=file_out,
        overwrite=overwrite,
        plain=plain,
        quiet=quiet,
    )


@app.command("changelog")
def fetch_changelog(
    file_out: Annotated[
        Path,
        typer.Option("--to", allow_dash=True),
    ] = Path("-"),
    indent: Annotated[
        int | None,
        typer.Option("--indent"),
    ] = 2,
    quiet: Annotated[
        bool,
        typer.Option("--quiet"),
    ] = False,
    plain: Annotated[
        bool,
        typer.Option("--plain"),
    ] = False,
    overwrite: Annotated[
        bool,
        typer.Option("--overwrite"),
    ] = False,
) -> None:
    """Fetch the ESI schema changelog."""
    from .util.fetch_changelog import fetch_schema_changelog

    fetch_schema_changelog(
        ctx=None,  # type: ignore[arg-type]
        file_out=file_out,
        indent=indent,
        quiet=quiet,
        plain=plain,
        overwrite=overwrite,
    )


@app.command("export")
def export_schema(
    compatibility_date: Annotated[
        str,
        typer.Option("--date", metavar="YYYY-MM-DD"),
    ],
    file_out: Annotated[
        Path,
        typer.Option("--to", allow_dash=True),
    ] = Path("-"),
    indent: Annotated[
        int | None,
        typer.Option("--indent"),
    ] = None,
    output_format: Annotated[
        str,
        typer.Option("--format"),
    ] = "esi_schema",
    quiet: Annotated[
        bool,
        typer.Option("--quiet"),
    ] = False,
    plain: Annotated[
        bool,
        typer.Option("--plain"),
    ] = False,
    overwrite: Annotated[
        bool,
        typer.Option("--overwrite"),
    ] = False,
) -> None:
    """Fetch and export one compatibility-date schema."""
    from pfmsoft.eve_link.schema.helpers.io_format import SchemaIOFormat

    from .util.fetch import fetch_esi_schema

    try:
        selected_format = SchemaIOFormat(output_format)
    except ValueError as error:
        typer.echo(f"Invalid schema export format: {output_format}", err=True)
        raise typer.Exit(code=1) from error
    fetch_esi_schema(
        ctx=None,  # type: ignore[arg-type]
        date=compatibility_date,
        file_out=file_out,
        indent=indent,
        format=selected_format,
        quiet=quiet,
        plain=plain,
        overwrite=overwrite,
    )
