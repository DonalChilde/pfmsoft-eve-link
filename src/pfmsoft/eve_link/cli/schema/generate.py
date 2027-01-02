"""CLI adapter for schema-pinned access-code generation."""

import json
from pathlib import Path
from typing import Annotated

import typer

from pfmsoft.eve_link.cli.helpers import get_eve_link_settings_from_context, get_stdin
from pfmsoft.eve_link.codegen.generator import generate_package
from pfmsoft.eve_link.codegen.input import GenerationInput, resolve_generation_input
from pfmsoft.eve_link.codegen.publication import PublicationError, publish_package
from pfmsoft.eve_link.schema.cache.schema_cache_disk import SchemaCacheManager


def _read_input(*, source: Path, received_at: str | None) -> GenerationInput:
    content = get_stdin() if source == Path("-") else source.read_text(encoding="utf-8")
    return resolve_generation_input(json.loads(content), received_at=received_at)


def _read_cache(ctx: typer.Context, *, date: str | None) -> GenerationInput:
    settings = get_eve_link_settings_from_context(ctx)
    manager = SchemaCacheManager(
        cache_directory=settings.application_directory / "schema_cache"
    )
    selected_date = (
        date if date is not None else manager.latest_entry().compatibility_date
    )
    schema = manager.load(compatibility_date=selected_date)
    resolved = resolve_generation_input(
        {
            "raw_schema": schema.raw_schema,
            "dereferenced_schema": schema.dereferenced_schema,
            "timestamp": schema.timestamp,
        }
    )
    if (
        resolved.compatibility_date != selected_date
        or schema.compatibility_date != selected_date
    ):
        raise ValueError("Cached schema compatibility date does not match its entry")
    return resolved


def generate_command(
    ctx: typer.Context,
    destination: Annotated[
        Path,
        typer.Option(
            "--to",
            help="Parent directory for the package; created if missing.",
        ),
    ],
    source: Annotated[
        Path | None,
        typer.Option(
            "--from",
            allow_dash=True,
            help="Schema JSON file, or '-' for stdin; defaults to the schema cache.",
        ),
    ] = None,
    date: Annotated[
        str | None,
        typer.Option("--date", help="Cached compatibility date; defaults to latest."),
    ] = None,
    received_at: Annotated[
        str | None,
        typer.Option(
            "--schema-received-at",
            help="Offset ISO receipt timestamp for file or stdin input.",
        ),
    ] = None,
    package_name: Annotated[
        str | None,
        typer.Option("--package-name", help="Override the date-derived package name."),
    ] = None,
    overwrite: Annotated[
        bool,
        typer.Option(
            "--overwrite",
            help="Replace the whole existing package, including caller-added files.",
        ),
    ] = False,
    quiet: Annotated[
        bool, typer.Option("--quiet", "-q", help="Suppress status output, not errors.")
    ] = False,
) -> None:
    """Generate a schema-pinned package, creating missing parent directories.

    Replacement uses a backup and is not atomic. A failed replacement or
    interruption can leave a backup requiring manual recovery.
    Publication requires a supported no-replace directory rename. Created
    parent directories remain if publication fails.
    """
    if source is not None and date is not None:
        typer.echo("--date can only be used with cached schema input.", err=True)
        raise typer.Exit(code=1)
    if source is None and received_at is not None:
        typer.echo("--schema-received-at can only be used with --from.", err=True)
        raise typer.Exit(code=1)
    try:
        schema = (
            _read_input(source=source, received_at=received_at)
            if source is not None
            else _read_cache(ctx, date=date)
        )
    except (OSError, ValueError, TypeError) as error:
        typer.echo(f"Unable to load schema: {error}", err=True)
        raise typer.Exit(code=1) from error
    try:
        package = generate_package(schema=schema, package_name=package_name)
        path = publish_package(package=package, parent=destination, overwrite=overwrite)
    except (ValueError, PublicationError) as error:
        typer.echo(f"Unable to generate package: {error}", err=True)
        raise typer.Exit(code=1) from error
    if not quiet:
        typer.echo(f"Generated package saved to {path}", err=True)
