"""Reusable configuration commands for the in-progress rewrite."""

from pathlib import Path
from typing import Annotated

import typer

from pfmsoft.eve_link import configuration

app = typer.Typer(no_args_is_help=True, help="Manage eve-link configuration.")


def _selected_application_directory(ctx: typer.Context) -> Path:
    selected_directory = ctx.find_root().params.get("application_directory")
    if selected_directory is not None and not isinstance(
        selected_directory, (str, Path)
    ):
        raise ValueError("Invalid application directory in CLI context")
    return configuration.resolve_application_directory(selected_directory)


@app.command("init")
def init(ctx: typer.Context) -> None:
    """Create eve-link and nested eve-auth configuration."""
    try:
        eve_link_settings, eve_auth_settings = (
            configuration.initialize_nested_configuration(
                _selected_application_directory(ctx)
            )
        )
    except (OSError, ValueError) as error:
        typer.echo(f"Unable to initialize configuration: {error}", err=True)
        raise typer.Exit(code=1) from error

    typer.echo(f"Eve-link: {eve_link_settings.application_directory / 'config.toml'}")
    typer.echo(f"Eve-auth: {eve_auth_settings.application_directory / 'config.toml'}")


@app.command("reset")
def reset(
    ctx: typer.Context,
    force: Annotated[
        bool,
        typer.Option("--force", help="Skip confirmation; still back up configuration."),
    ] = False,
) -> None:
    """Restore eve-link configuration defaults after saving a backup."""
    try:
        directory = _selected_application_directory(ctx)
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
