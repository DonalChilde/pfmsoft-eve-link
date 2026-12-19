"""Helpers for the CLI."""

import sys
from typing import cast

import typer

from pfmsoft.eve_link.configuration import SETTINGS_KEY, EveLinkSettings


def get_stdin() -> str:
    """Read piped or redirected stdin content until EOF.

    Returns:
        Full stdin content as a string.

    Raises:
        ValueError: If stdin is attached to an interactive terminal instead
            of a pipe or redirected input source.
    """
    if sys.stdin.isatty():
        raise ValueError("Error: provide a file path or pipe data via stdin.")
    return sys.stdin.read()


def get_eve_link_settings_from_context(ctx: typer.Context) -> EveLinkSettings:
    """Retrieve the Eve ESI Link settings from the Typer context.

    Args:
        ctx: The Typer context object.

    Returns:
        The Eve ESI Link settings.
    """
    settings = cast(EveLinkSettings, ctx.obj.get(SETTINGS_KEY))
    return settings
