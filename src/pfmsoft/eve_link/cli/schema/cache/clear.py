"""Clear cached ESI schema files."""

from typing import Annotated

import typer

from pfmsoft.eve_link.cli.helpers import get_eve_link_settings_from_context
from pfmsoft.eve_link.schema.cache.schema_cache_disk import SchemaCacheManager

app = typer.Typer(no_args_is_help=True)


@app.command(name="clear", help="Clear cached ESI schema files.")
def clear_cache(
    ctx: typer.Context,
    date: Annotated[
        str | None,
        typer.Option(
            "--date",
            help="Compatibility date (YYYY-MM-DD) of the schema to remove.",
        ),
    ] = None,
    all_dates: Annotated[
        bool,
        typer.Option(
            "--all",
            help="Clear all cached schemas.",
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
    """Clear one or all cached ESI schema files.

    Exactly one of --date or --all must be provided.

    Examples:
        Clear schema for a specific date:
            eve-link schema cache clear --date 2026-06-09

        Clear all cached schemas:
            eve-link schema cache clear --all
    """
    # ctx is an invisible typer context parameter — not documented in help.
    if date is None and not all_dates:
        typer.echo("Error: provide --date DATE or --all.", err=True)
        raise typer.Exit(code=1)
    if date is not None and all_dates:
        typer.echo("Error: --date and --all are mutually exclusive.", err=True)
        raise typer.Exit(code=1)

    settings = get_eve_link_settings_from_context(ctx)
    manager = SchemaCacheManager(
        cache_directory=settings.application_directory / "schema_cache"
    )

    if all_dates:
        deleted = manager.clear_all()
        if not quiet:
            typer.echo(f"Cleared {deleted} cached schema(s).", err=True)
    else:
        deleted = manager.clear_date(compatibility_date=date)  # type: ignore[arg-type]
        if deleted == 0:
            if not quiet:
                typer.echo(f"No cached schema found for {date}.", err=True)
        elif not quiet:
            typer.echo(
                f"Cleared {deleted} cached schema(s) for {date}.",
                err=True,
            )
