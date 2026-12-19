"""Main entry point for the Eve ESI Link CLI application."""

import logging
from pathlib import Path
from typing import Annotated

import typer
from pfmsoft.eve_auth_manager.cli import app as auth_manager_app
from pfmsoft.eve_auth_manager.settings import SETTINGS_KEY as AUTH_MANAGER_SETTINGS_KEY
from rich.console import Console

from pfmsoft.eve_link import __app_name__, __version__
from pfmsoft.eve_link.cli import app as main_app
from pfmsoft.eve_link.cli.helpers import get_eve_link_settings_from_context
from pfmsoft.eve_link.configuration import (
    SETTINGS_KEY,
    initialize_nested_configuration,
)
from pfmsoft.eve_link.logging_config import (
    flush_deferred_handler,
    init_deferred_handler,
    setup_logging,
)

logger = logging.getLogger(__name__)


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
            help="Show the application version and exit",
            is_eager=True,
        ),
    ] = False,
) -> None:
    """Initialize settings and logging for standalone CLI execution.

    Notes:
        The resolved EveLinkSettings object is stored in ctx.obj under
        the eve-link-settings key.
    """
    if ctx.invoked_subcommand in {"config", "rewrite"}:
        ctx.obj = {}
        return

    init_deferred_handler()
    try:
        settings, eve_auth_settings = initialize_nested_configuration(
            application_directory
        )
    except Exception as error:
        typer.echo(f"Unable to initialize application settings: {error}", err=True)
        raise typer.Exit(code=1) from error

    setup_logging(
        log_dir=settings.application_directory / "logs",
        log_level=settings.logging.level,
    )
    flush_deferred_handler()
    ctx.obj = {
        SETTINGS_KEY: settings,
        AUTH_MANAGER_SETTINGS_KEY: eve_auth_settings,
    }
    logger.info("Starting %s v%s", __app_name__, __version__)


app = typer.Typer(
    name="eve-link",
    help="A command line interface for interacting with EVE Online's ESI API.",
    callback=default_options,
    no_args_is_help=True,
)


@app.command()
def version(ctx: typer.Context) -> None:
    """Display the application version and exit."""
    settings = get_eve_link_settings_from_context(ctx)
    console = Console(stderr=True)
    console.print(f"{__app_name__} v{__version__}")
    console.print(f"Settings:")
    console.print(settings)


app.add_typer(main_app)
app.add_typer(auth_manager_app, name="auth-manager")
