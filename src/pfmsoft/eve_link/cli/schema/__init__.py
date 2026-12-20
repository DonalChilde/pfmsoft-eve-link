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
    ctx: typer.Context,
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
    """Read the changelog from the current cached schema publication."""
    del plain
    settings = get_eve_link_settings_from_context(ctx)
    manager = SchemaCacheManager(
        cache_directory=settings.application_directory / "schema_cache"
    )
    try:
        changelog = manager.load_changelog()
    except Exception as error:
        typer.echo(f"Unable to load cached schema changelog: {error}", err=True)
        raise typer.Exit(code=1) from error
    content = json.dumps(changelog, ensure_ascii=False, indent=indent)
    if file_out == Path("-"):
        typer.echo(content)
        return
    if file_out.exists() and not overwrite:
        typer.echo(f"Refusing to overwrite existing output: {file_out}", err=True)
        raise typer.Exit(code=1)
    file_out.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=file_out.parent,
            prefix=f".{file_out.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            temporary_file.write(content)
        temporary_path.replace(file_out)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
    if not quiet:
        typer.echo(f"Schema changelog saved to {file_out}", err=True)


@app.command("export")
def export_schema(
    ctx: typer.Context,
    compatibility_date: Annotated[
        str | None,
        typer.Option("--date", metavar="YYYY-MM-DD"),
    ] = None,
    all_dates: Annotated[
        bool,
        typer.Option("--all", help="Export every cached compatibility date."),
    ] = False,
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
    """Export cached raw, dereferenced, or combined schema documents."""
    del plain
    selected_format = "raw" if output_format == "esi_schema" else output_format
    if selected_format not in {"raw", "dereferenced", "both"}:
        typer.echo(f"Invalid schema export format: {output_format}", err=True)
        raise typer.Exit(code=1)
    if all_dates == (compatibility_date is not None):
        typer.echo("Provide exactly one of --date or --all.", err=True)
        raise typer.Exit(code=1)
    settings = get_eve_link_settings_from_context(ctx)
    manager = SchemaCacheManager(
        cache_directory=settings.application_directory / "schema_cache"
    )
    entries = manager.list_entries()
    if all_dates:
        if file_out == Path("-") or file_out.suffix == ".json":
            typer.echo("--all requires --to as a destination directory.", err=True)
            raise typer.Exit(code=1)
        dates = [entry.compatibility_date for entry in entries]
    else:
        assert compatibility_date is not None
        if compatibility_date == "latest":
            if not entries:
                typer.echo("No cached ESI schemas are available.", err=True)
                raise typer.Exit(code=1)
            compatibility_date = entries[-1].compatibility_date
        dates = [compatibility_date]

    for date in dates:
        try:
            schema = manager.load(compatibility_date=date)
        except Exception as error:
            typer.echo(f"Unable to load schema {date}: {error}", err=True)
            raise typer.Exit(code=1) from error
        if selected_format in {"raw", "both"} and schema.raw_schema is None:
            typer.echo(
                f"Schema {date} has no preserved raw document; refresh it first.",
                err=True,
            )
            raise typer.Exit(code=1)
        payload: object
        if selected_format == "raw":
            payload = schema.raw_schema
        elif selected_format == "dereferenced":
            payload = schema.dereferenced_schema
        else:
            payload = {
                "raw": schema.raw_schema,
                "dereferenced": schema.dereferenced_schema,
            }
        content = json.dumps(payload, ensure_ascii=False, indent=indent)
        if file_out == Path("-"):
            typer.echo(content)
            continue
        if file_out.suffix == ".json" and not all_dates:
            destination = file_out
        else:
            destination = file_out / f"schema_{date}_{selected_format}.json"
        if destination.exists() and not overwrite:
            typer.echo(
                f"Refusing to overwrite existing output: {destination}", err=True
            )
            raise typer.Exit(code=1)
        destination.parent.mkdir(parents=True, exist_ok=True)
        temporary_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=destination.parent,
                prefix=f".{destination.name}.",
                suffix=".tmp",
                delete=False,
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)
                temporary_file.write(content)
            temporary_path.replace(destination)
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)
        if not quiet:
            typer.echo(f"Schema {date} exported to {destination}", err=True)


import json
import tempfile
