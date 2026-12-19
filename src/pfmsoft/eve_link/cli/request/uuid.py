"""Rewrite UUID generation command."""

from pathlib import Path
from typing import Annotated
from uuid import uuid4

import typer

app = typer.Typer(no_args_is_help=True)


@app.command(
    name="uuid",
    help="Generate UUIDs.",
)
def generate_uuids(
    ctx: typer.Context,
    quantity: Annotated[
        int,
        typer.Option(
            "--qty",
            help="Number of uuids to generate. Defaults to 1.",
            show_default=True,
        ),
    ] = 1,
    file_out: Annotated[
        Path,
        typer.Option(
            "--to",
            file_okay=True,
            dir_okay=False,
            writable=True,
            allow_dash=True,
            show_default=True,
            help="Path to write uuids as JSON. Use - for stdout.",
        ),
    ] = Path("-"),
    plain: Annotated[
        bool,
        typer.Option(
            "--plain",
            help="Output plain JSON to the terminal without rich formatting.",
            show_default=True,
        ),
    ] = False,
    indent: Annotated[
        int | None,
        typer.Option(
            "--indent",
            help="Number of spaces to use for JSON indentation.",
            show_default=True,
        ),
    ] = None,
    overwrite: Annotated[
        bool,
        typer.Option(
            "--overwrite",
            help="Overwrite the output file if it already exists.",
            show_default=True,
        ),
    ] = False,
    quiet: Annotated[
        bool,
        typer.Option(
            "--quiet",
            help="Suppress messages.",
            show_default=True,
        ),
    ] = False,
) -> None:
    """Generate UUIDs."""
    if quantity < 1:
        typer.echo("Quantity must be a positive integer.", err=True)
        raise typer.Exit(code=1)
    uuids = [str(uuid4()) for _ in range(quantity)]
    if file_out == Path("-"):
        import json

        typer.echo(json.dumps(uuids, indent=indent))
        raise typer.Exit()
    if file_out.exists() and not overwrite:
        typer.echo(f"Refusing to overwrite existing output: {file_out}", err=True)
        raise typer.Exit(code=1)
    import json
    import tempfile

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
            temporary_file.write(json.dumps(uuids, indent=indent))
        temporary_path.replace(file_out)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
    if not quiet:
        typer.echo(f"UUIDs written to {file_out}", err=True)
