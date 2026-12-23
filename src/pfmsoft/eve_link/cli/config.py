"""Reusable eve-link configuration commands."""

from pathlib import Path
from typing import Annotated

import typer
from pfmsoft.eve_auth_manager.settings import (
    get_settings as get_eve_auth_settings,
)
from pfmsoft.eve_auth_manager.settings import (
    reset_config as reset_eve_auth_config,
)
from pfmsoft.eve_sd.settings import reset_settings_config as reset_eve_sd_config

from pfmsoft.eve_link import settings as settings_module
from pfmsoft.eve_link.settings import (
    get_settings,
    initialize_settings,
    reset_configuration,
)

app = typer.Typer(no_args_is_help=True, help="Manage eve-link configuration.")


def _selected_application_directory(ctx: typer.Context) -> Path:
    selected_directory = ctx.find_root().params.get("application_directory")
    if selected_directory is not None and not isinstance(
        selected_directory, (str, Path)
    ):
        raise ValueError("Invalid application directory in CLI context")
    return settings_module.resolve_application_directory(selected_directory)


@app.command("init")
def init(ctx: typer.Context) -> None:
    """Create missing configuration and logs for eve-link, eve-auth, and eve-sd.

    Existing configuration is preserved. Auth and static-data databases are not
    opened or initialized.
    """
    try:
        settings = initialize_settings(
            get_settings(_selected_application_directory(ctx))
        )
    except (OSError, ValueError) as error:
        typer.echo(f"Unable to initialize configuration: {error}", err=True)
        raise typer.Exit(code=1) from error

    typer.echo(f"Eve-link: {settings.application_directory / 'config.toml'}")
    typer.echo(
        f"Eve-auth: {settings.eve_auth_settings.application_directory / 'config.toml'}"
    )
    typer.echo(
        f"Eve-sd: {settings.eve_sd_settings.application_directory / 'config.toml'}"
    )


@app.command("reset")
def reset(
    ctx: typer.Context,
    force: Annotated[
        bool,
        typer.Option("--force", help="Skip confirmation; still back up configuration."),
    ] = False,
    eve_auth: Annotated[
        bool,
        typer.Option(
            "--eve-auth",
            help="Also reset eve-auth configuration through eve-auth.",
        ),
    ] = False,
    eve_sd: Annotated[
        bool,
        typer.Option(
            "--eve-sd",
            help="Also reset eve-sd configuration through eve-sd.",
        ),
    ] = False,
) -> None:
    """Back up and reset eve-link configuration; optionally reset child configs.

    Confirmation is required unless `--force` is supplied. Credentials, static
    data, and response caches are not reset.
    """
    try:
        directory = _selected_application_directory(ctx)
        if not force:
            targets = ["eve-link"]
            if eve_auth:
                targets.append("eve-auth")
            if eve_sd:
                targets.append("eve-sd")
            typer.confirm(
                f"Reset {', '.join(targets)} configuration under '{directory}'?",
                default=False,
                abort=True,
                err=True,
            )
        backup = reset_configuration(directory)
        eve_auth_settings = None
        eve_sd_backup = None
        if eve_auth:
            auth_directory = directory / "eve_auth_manager"
            reset_eve_auth_config(
                get_eve_auth_settings(auth_directory, load_config=False)
            )
            eve_auth_settings = get_eve_auth_settings(
                auth_directory,
                load_config=False,
            )
        if eve_sd:
            eve_sd_directory = directory / "eve_sd"
            eve_sd_backup = reset_eve_sd_config(eve_sd_directory)
    except (OSError, ValueError) as error:
        typer.echo(f"Unable to reset configuration: {error}", err=True)
        raise typer.Exit(code=1) from error

    typer.echo(f"Configuration: {directory / 'config.toml'}")
    if backup is not None:
        typer.echo(f"Backup: {backup}")
    if eve_auth_settings is not None:
        typer.echo(
            "Eve-auth configuration: "
            f"{eve_auth_settings.application_directory / 'config.toml'}"
        )
    if eve_sd:
        typer.echo(f"Eve-sd configuration: {directory / 'eve_sd' / 'config.toml'}")
        if eve_sd_backup is not None:
            typer.echo(f"Eve-sd backup: {eve_sd_backup}")
