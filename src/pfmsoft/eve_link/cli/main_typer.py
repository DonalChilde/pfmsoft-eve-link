"""Main entry point for the Eve ESI Link CLI application."""

import logging
from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as package_version
from pathlib import Path
from typing import Annotated

import typer
from pfmsoft.eve_auth_manager.cli import app as auth_manager_app
from pfmsoft.eve_auth_manager.settings import SETTINGS_KEY as AUTH_MANAGER_SETTINGS_KEY
from pfmsoft.eve_sd.cli import app as eve_sd_app
from pfmsoft.eve_sd.settings import SETTINGS_KEY as EVE_SD_SETTINGS_KEY

from pfmsoft.eve_link import __app_name__, __version__
from pfmsoft.eve_link.cli import app as main_app
from pfmsoft.eve_link.settings import (
    SETTINGS_KEY,
    get_settings,
    initialize_settings,
)
from pfmsoft.eve_link.snippets.log_config import (
    flush_deferred_handler,
    init_deferred_handler,
    setup_logging,
)

logger = logging.getLogger(__name__)


def _show_version(value: bool) -> None:
    """Print the installed version and exit before application initialization."""
    if value:
        typer.echo(f"{__app_name__} {__version__}")
        try:
            eve_auth_version = package_version("pfmsoft-eve-auth-manager")
            eve_auth_version_string = f"pfmsoft-eve-auth-manager v{eve_auth_version}"
        except PackageNotFoundError:
            eve_auth_version_string = "pfmsoft-eve-auth-manager not-installed"
        typer.echo(f"\t{eve_auth_version_string}")
        try:
            eve_sd_version = package_version("pfmsoft-eve-sd")
            eve_sd_version_string = f"pfmsoft-eve-sd v{eve_sd_version}"
        except PackageNotFoundError:
            eve_sd_version_string = "pfmsoft-eve-sd not-installed"
        typer.echo(f"\t{eve_sd_version_string}")
        raise typer.Exit()


def default_options(
    ctx: typer.Context,
    application_directory: Annotated[
        Path | None,
        typer.Option(
            "--application-directory",
            file_okay=False,
            help="Application data and configuration directory.",
        ),
    ] = None,
    version: Annotated[
        bool,
        typer.Option(
            "--version",
            help="Show eve-link and dependency versions without initialization.",
            is_eager=True,
            callback=_show_version,
        ),
    ] = False,
) -> None:
    """Initialize settings and logging for standalone CLI execution.

    Notes:
        The resolved `EveLinkSettings` object is stored in `ctx.obj` under
        `SETTINGS_KEY`, alongside both child settings. Configuration commands
        handle initialization themselves; help and version bypass initialization.
    """
    if ctx.invoked_subcommand in {"config", "version"}:
        ctx.obj = {}
        return

    init_deferred_handler()
    try:
        settings = initialize_settings(get_settings(application_directory))
    except Exception as error:
        typer.echo(f"Unable to initialize application settings: {error}", err=True)
        raise typer.Exit(code=1) from error

    setup_logging(
        log_dir=settings.logging_directory,
        log_level=settings.log_level,
    )
    flush_deferred_handler()
    ctx.obj = {
        SETTINGS_KEY: settings,
        AUTH_MANAGER_SETTINGS_KEY: settings.eve_auth_settings,
        EVE_SD_SETTINGS_KEY: settings.eve_sd_settings,
    }
    logger.info("Starting %s v%s", __app_name__, __version__)


app = typer.Typer(
    name="eve-link",
    help="A command line interface for interacting with EVE Online's ESI API.",
    callback=default_options,
    no_args_is_help=True,
)


app.add_typer(main_app)
app.add_typer(
    auth_manager_app,
    name="auth-manager",
    help="Manage authorization with eve-auth, also available as a standalone app.",
)
app.add_typer(
    eve_sd_app,
    name="eve-sd",
    help="Manage static data with eve-sd, also available as a standalone app.",
)
