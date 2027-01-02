"""Schema CLI command group."""

import asyncio
from pathlib import Path
from typing import Annotated

import typer
from whenever import Instant

app = typer.Typer(
    no_args_is_help=True,
    name="schema",
    help="Commands for fetching and working with ESI schemas.",
)

from pfmsoft.eve_link.api import EveLink
from pfmsoft.eve_link.cli.helpers import get_eve_link_settings_from_context
from pfmsoft.eve_link.cli.schema.generate import generate_command
from pfmsoft.eve_link.http import HttpTransportAdapter
from pfmsoft.eve_link.schema.cache.schema_cache_disk import SchemaCacheManager
from pfmsoft.eve_link.schema_provider import SchemaProvider
from pfmsoft.eve_link.snippets.markdown_tables import MarkdownTable
from pfmsoft.eve_link.user_agent import build_eve_link_user_agent

app.command("generate")(generate_command)


def _facade(ctx: typer.Context) -> EveLink:
    settings = get_eve_link_settings_from_context(ctx)
    transport = HttpTransportAdapter(user_agent=build_eve_link_user_agent())
    return EveLink(
        settings=settings,
        transport=transport,
        schema_provider=SchemaProvider(
            cache_directory=settings.application_directory / "schema_cache"
        ),
        transport_owned=True,
    )


@app.command("list")
def list_cache(
    ctx: typer.Context,
    plain: Annotated[
        bool,
        typer.Option(
            "--plain",
            help="Accepted for compatibility; the listing is already plain Markdown.",
        ),
    ] = False,
) -> None:
    """List compatibility dates in the local schema cache."""
    del plain
    settings = get_eve_link_settings_from_context(ctx)
    manager = SchemaCacheManager(
        cache_directory=settings.application_directory / "schema_cache"
    )
    table = MarkdownTable(headers=["Compatibility Date", "Fetched At"])
    for entry in manager.list_entries():
        table.add_row([entry.compatibility_date, entry.timestamp or ""])
    typer.echo(table.render())


@app.command("check")
def check_cache(ctx: typer.Context) -> None:
    """Check whether the local schema cache has a usable entry set."""
    settings = get_eve_link_settings_from_context(ctx)
    manager = SchemaCacheManager(
        cache_directory=settings.application_directory / "schema_cache"
    )
    facade = _facade(ctx)

    async def dates_check() -> tuple[str, ...]:
        async with facade:
            return await facade.schema.list()

    dates = asyncio.run(dates_check())
    if not dates:
        typer.echo("No cached ESI schemas are available.", err=True)
        raise typer.Exit(code=1)
    typer.echo(f"Cached ESI schemas: {len(dates)}")
    settings = get_eve_link_settings_from_context(ctx)
    manager = SchemaCacheManager(
        cache_directory=settings.application_directory / "schema_cache"
    )
    checked_at = manager.compatibility_dates_checked_at()
    if checked_at is None:
        typer.echo(
            "Compatibility-date check has not yet been performed; "
            "run `eve-link schema refresh`.",
            err=True,
        )
    elif checked_at < Instant.now().subtract(hours=168):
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
    """Refresh the complete compatible schema and changelog set."""
    facade = _facade(ctx)

    async def refresh() -> tuple[str, ...]:
        async with facade:
            selection = await facade.schema.refresh()
            return selection.available_dates

    try:
        dates = asyncio.run(refresh())
    except Exception as error:
        typer.echo(f"Unable to refresh schema cache: {error}", err=True)
        raise typer.Exit(code=1) from error
    if not quiet:
        typer.echo(f"Refreshed cached schemas: {', '.join(dates)}", err=True)


@app.command("doc")
def document_cache(
    ctx: typer.Context,
    compatibility_date: Annotated[
        str,
        typer.Option(
            "--date",
            metavar="YYYY-MM-DD",
            help="Compatibility date of the cached schema to document.",
        ),
    ],
    file_out: Annotated[
        Path,
        typer.Option(
            "--to",
            allow_dash=True,
            help="Write Markdown to this file, or '-' for stdout.",
        ),
    ] = Path("-"),
    overwrite: Annotated[
        bool,
        typer.Option("--overwrite", help="Replace an existing output file."),
    ] = False,
    plain: Annotated[
        bool,
        typer.Option(
            "--plain", help="Accepted for compatibility; generated output is Markdown."
        ),
    ] = False,
    quiet: Annotated[
        bool,
        typer.Option("--quiet", help="Suppress the saved-file status message."),
    ] = False,
) -> None:
    """Generate Markdown documentation from a cached schema."""
    del plain
    facade = _facade(ctx)

    async def document() -> str:
        async with facade:
            return await facade.schema.doc(compatibility_date=compatibility_date)

    try:
        content = asyncio.run(document())
    except Exception as error:
        typer.echo(f"Unable to generate schema documentation: {error}", err=True)
        raise typer.Exit(code=1) from error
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
        typer.echo(f"Schema documentation saved to {file_out}", err=True)


@app.command("changelog")
def fetch_changelog(
    ctx: typer.Context,
    file_out: Annotated[
        Path,
        typer.Option(
            "--to", allow_dash=True, help="Write JSON to this file, or '-' for stdout."
        ),
    ] = Path("-"),
    indent: Annotated[
        int | None,
        typer.Option("--indent", help="Indent JSON output with this many spaces."),
    ] = 2,
    quiet: Annotated[
        bool,
        typer.Option("--quiet", help="Suppress the saved-file status message."),
    ] = False,
    plain: Annotated[
        bool,
        typer.Option(
            "--plain", help="Accepted for compatibility; output remains JSON."
        ),
    ] = False,
    overwrite: Annotated[
        bool,
        typer.Option("--overwrite", help="Replace an existing output file."),
    ] = False,
) -> None:
    """Read the changelog from the current cached schema publication."""
    del plain
    facade = _facade(ctx)

    async def read_changelog() -> object:
        async with facade:
            return await facade.schema.changelog()

    try:
        changelog = asyncio.run(read_changelog())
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
        typer.Option(
            "--date",
            metavar="YYYY-MM-DD",
            help="Export this cached compatibility date.",
        ),
    ] = None,
    all_dates: Annotated[
        bool,
        typer.Option("--all", help="Export every cached compatibility date."),
    ] = False,
    file_out: Annotated[
        Path,
        typer.Option(
            "--to",
            allow_dash=True,
            help="Write to a file, or '-' for stdout; --all requires a directory.",
        ),
    ] = Path("-"),
    indent: Annotated[
        int | None,
        typer.Option("--indent", help="Indent JSON output with this many spaces."),
    ] = None,
    output_format: Annotated[
        str,
        typer.Option(
            "--format",
            help="Representation: raw, dereferenced, or both; esi_schema aliases raw.",
        ),
    ] = "esi_schema",
    quiet: Annotated[
        bool,
        typer.Option("--quiet", help="Suppress saved-file status messages."),
    ] = False,
    plain: Annotated[
        bool,
        typer.Option(
            "--plain", help="Accepted for compatibility; output remains JSON."
        ),
    ] = False,
    overwrite: Annotated[
        bool,
        typer.Option("--overwrite", help="Replace existing export files."),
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
    if all_dates:
        if file_out == Path("-") or file_out.suffix == ".json":
            typer.echo("--all requires --to as a destination directory.", err=True)
            raise typer.Exit(code=1)
    else:
        assert compatibility_date is not None
    facade = _facade(ctx)

    async def exports() -> list[tuple[str, object]]:
        async with facade:
            dates = (
                list(await facade.schema.list()) if all_dates else [compatibility_date]
            )
            output: list[tuple[str, object]] = []
            for date in dates:
                result = await facade.schema.export(
                    compatibility_date=date,
                    output_format=selected_format,
                )
                resolved_date = str(result["compatibility_date"])
                if selected_format == "raw":
                    payload = result["raw"]
                elif selected_format == "dereferenced":
                    payload = result["dereferenced"]
                else:
                    payload = {
                        "raw": result["raw"],
                        "dereferenced": result["dereferenced"],
                    }
                output.append((resolved_date, payload))
            return output

    try:
        exported = asyncio.run(exports())
    except Exception as error:
        typer.echo(f"Unable to export cached schema: {error}", err=True)
        raise typer.Exit(code=1) from error
    for date, payload in exported:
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
