"""Fetch the available ESI schema compatibility dates."""

import asyncio
import json
import tempfile
from pathlib import Path
from typing import Annotated

import msgspec
import typer

from pfmsoft.eve_link import build_eve_link_user_agent
from pfmsoft.eve_link.http import HttpTransportAdapter, retry_after_detail
from pfmsoft.eve_link.protocols import HttpRequest, HttpResponse

app = typer.Typer(no_args_is_help=True)


@app.command(name="fetch-dates", help="Fetch available ESI schema compatibility dates.")
def fetch_esi_compatibility_dates(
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
            help="Number of spaces to use for indentation. Defaults to None for a "
            "compact representation.",
        ),
    ] = None,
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
    """Fetch the list of available ESI schema compatibility dates.

    Compatibility dates are YYYY-MM-DD formatted date strings representing the
    dates for which schemas are available. These dates correspond to ESI API
    compatibility versions, typically updated at downtime (11:00 UTC).

    Returns the list as a JSON array of date strings.
    """
    transport = HttpTransportAdapter(
        timeout_seconds=60,
        user_agent=build_eve_link_user_agent(),
    )

    async def fetch() -> HttpResponse:
        try:
            return await transport.send(
                HttpRequest(
                    method="GET",
                    url="https://esi.evetech.net/meta/compatibility-dates",
                )
            )
        finally:
            await transport.close()

    try:
        response = asyncio.run(fetch())
    except Exception as error:
        typer.echo(f"Failed to fetch compatibility dates - {error}", err=True)
        raise typer.Exit(code=1) from error
    if response.status != 200:
        typer.echo(
            f"Compatibility-date fetch returned HTTP {response.status}"
            + retry_after_detail(status=response.status, deadline=response.retry_after),
            err=True,
        )
        raise typer.Exit(code=1)
    try:
        response_data = msgspec.convert(
            response.data, type=dict[str, object], strict=True
        )
    except msgspec.ValidationError as error:
        typer.echo("Compatibility-date response is invalid JSON", err=True)
        raise typer.Exit(code=1) from error
    output_data = json.dumps(
        response_data,
        ensure_ascii=False,
        indent=indent,
    )
    if file_out == Path("-"):
        typer.echo(output_data)
        raise typer.Exit()
    # Save to file with default naming if directory is provided
    if file_out.suffix == ".json":
        file_path = file_out
    else:
        default_file_name = "compatibility_dates.json"
        file_path = file_out / default_file_name
    if file_path.exists() and not overwrite:
        typer.echo(f"Refusing to overwrite existing output: {file_path}", err=True)
        raise typer.Exit(code=1)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=file_path.parent,
            prefix=f".{file_path.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            temporary_file.write(output_data)
        temporary_path.replace(file_path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
    if not quiet:
        typer.echo(f"Compatibility dates saved to {file_path}", err=True)
