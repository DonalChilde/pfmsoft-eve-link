"""Fetch the ESI schema for a given date and save it to a file."""

import asyncio
import json
import tempfile
from pathlib import Path
from typing import Annotated

import typer

from pfmsoft.eve_link import build_eve_link_user_agent
from pfmsoft.eve_link.http import HttpTransportAdapter, retry_after_detail
from pfmsoft.eve_link.protocols import HttpRequest, HttpResponse

app = typer.Typer(no_args_is_help=True)


@app.command(name="fetch-changelog", help="Fetch the ESI schema changelog.")
def fetch_schema_changelog(
    ctx: typer.Context,
    file_out: Annotated[
        Path,
        typer.Option(
            "--to",
            help="Path to output JSON file. Use - for stdout.",
            allow_dash=True,
        ),
    ] = Path("-"),
    indent: Annotated[
        int | None,
        typer.Option(
            "--indent",
            help="Number of spaces to use for indentation. Use -1 for a compact representation.",
            show_default=True,
        ),
    ] = 2,
    quiet: Annotated[
        bool,
        typer.Option(
            "--quiet",
            help="Suppress status output.",
        ),
    ] = False,
    plain: Annotated[
        bool,
        typer.Option(
            "--plain",
            help="Display JSON as plain text instead of Rich JSON.",
        ),
    ] = False,
    overwrite: Annotated[
        bool,
        typer.Option(
            "--overwrite",
            help="Whether to overwrite the output file if it already exists.",
        ),
    ] = False,
):
    """Fetch the ESI schema changelog."""
    if indent == -1:
        indent = None
    transport = HttpTransportAdapter(
        timeout_seconds=60,
        user_agent=build_eve_link_user_agent(),
    )

    async def fetch() -> HttpResponse:
        try:
            return await transport.send(
                HttpRequest(
                    method="GET",
                    url="https://esi.evetech.net/meta/changelog",
                )
            )
        finally:
            await transport.close()

    try:
        response = asyncio.run(fetch())
    except Exception as error:
        typer.echo(f"Failed to fetch schema changelog - {error}", err=True)
        raise typer.Exit(code=1) from error
    if response.status != 200:
        typer.echo(
            f"Schema changelog fetch returned HTTP {response.status}"
            + retry_after_detail(status=response.status, deadline=response.retry_after),
            err=True,
        )
        raise typer.Exit(code=1)
    output_data = json.dumps(
        response.data,
        ensure_ascii=False,
        indent=indent,
    )

    if file_out == Path("-"):
        typer.echo(output_data)
        raise typer.Exit()
    if file_out.exists() and not overwrite:
        typer.echo(f"Refusing to overwrite existing output: {file_out}", err=True)
        raise typer.Exit(code=1)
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
            temporary_file.write(output_data)
        temporary_path.replace(file_out)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
    if not quiet:
        typer.echo(f"Schema changelog saved to {file_out}", err=True)
