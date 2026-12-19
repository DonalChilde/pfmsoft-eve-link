"""Reusable configuration commands for the in-progress rewrite."""

from pathlib import Path
from typing import Annotated

import typer

from pfmsoft.eve_link import configuration

app = typer.Typer(no_args_is_help=True, help="Manage eve-link configuration.")


@app.command("reset")
def reset(
    ctx: typer.Context,
    force: Annotated[
        bool,
        typer.Option("--force", help="Skip confirmation; still back up configuration."),
    ] = False,
) -> None:
    """Restore eve-link configuration defaults after saving a backup."""
    selected_directory = ctx.find_root().params.get("application_directory")
    if selected_directory is not None and not isinstance(
        selected_directory, (str, Path)
    ):
        typer.echo("Invalid application directory in CLI context.", err=True)
        raise typer.Exit(code=1)
    try:
        directory = configuration.resolve_application_directory(selected_directory)
        if not force:
            typer.confirm(
                f"Reset configuration in '{directory}'?",
                default=False,
                abort=True,
                err=True,
            )
        backup = configuration.reset_configuration(directory)
    except (OSError, ValueError) as error:
        typer.echo(f"Unable to reset configuration: {error}", err=True)
        raise typer.Exit(code=1) from error

    typer.echo(f"Configuration: {directory / 'config.toml'}")
    if backup is not None:
        typer.echo(f"Backup: {backup}")
