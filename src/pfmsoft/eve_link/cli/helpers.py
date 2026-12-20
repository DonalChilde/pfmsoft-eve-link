"""Helpers for the CLI."""

import os
import sys
import tempfile
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from typing import TextIO, cast

import typer

from pfmsoft.eve_link.configuration import SETTINGS_KEY, EveLinkSettings


def check_output_destination(
    *, source: Path, destination: Path, overwrite: bool
) -> None:
    """Reject output that already exists or aliases the input file."""
    if destination == Path("-"):
        return
    if source != Path("-"):
        if source.resolve() == destination.resolve():
            raise ValueError("Output must not be the input file")
        try:
            source_stat = source.stat()
            destination_stat = destination.stat()
        except FileNotFoundError:
            pass
        else:
            if os.path.samestat(source_stat, destination_stat):
                raise ValueError("Output must not be the input file")
    try:
        destination.lstat()
    except FileNotFoundError:
        return
    if not overwrite:
        raise FileExistsError(f"Refusing to overwrite existing output: {destination}")


@contextmanager
def staged_output_file(
    *, source: Path, destination: Path, overwrite: bool
) -> Generator[TextIO]:
    """Write private staged output, publishing it atomically on successful exit."""
    check_output_destination(
        source=source, destination=destination, overwrite=overwrite
    )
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
            if os.name == "posix":
                os.fchmod(temporary_file.fileno(), 0o600)
            yield cast(TextIO, temporary_file)
        check_output_destination(
            source=source, destination=destination, overwrite=overwrite
        )
        if overwrite:
            os.replace(temporary_path, destination)
        else:
            os.link(temporary_path, destination)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def write_output_file(
    *, source: Path, destination: Path, content: str, overwrite: bool
) -> None:
    """Stage private output and publish it without replacing input or racing clobbers."""
    with staged_output_file(
        source=source, destination=destination, overwrite=overwrite
    ) as stream:
        stream.write(content)


@contextmanager
def output_stream(
    *, source: Path, destination: Path, overwrite: bool
) -> Generator[TextIO]:
    """Open stdout or an atomically published file for incremental output."""
    if destination == Path("-"):
        yield sys.stdout
    else:
        with staged_output_file(
            source=source, destination=destination, overwrite=overwrite
        ) as stream:
            yield stream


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
    context_object: object = ctx.obj
    if not isinstance(context_object, dict):
        raise TypeError("EveLink settings are missing from the CLI context")
    context_data = cast(dict[object, object], context_object)
    settings = context_data.get(SETTINGS_KEY)
    if not isinstance(settings, EveLinkSettings):
        raise TypeError("EveLink settings are missing or invalid in the CLI context")
    return settings
