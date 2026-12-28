"""Fetch the ESI schema for a given date and save it to a file."""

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
from pfmsoft.eve_link.schema.helpers.io_format import SchemaIOFormat
from pfmsoft.eve_link.schema.models import EsiSchema
from pfmsoft.eve_link.snippets.eve_downtime import latest_schema_date

app = typer.Typer(no_args_is_help=True)


@app.command(name="fetch", help="Fetch the ESI schema for a given date.")
def fetch_esi_schema(
    ctx: typer.Context,
    date: Annotated[
        str,
        typer.Option(
            "--date",
            help="The date for which to fetch the ESI schema in YYYY-MM-DD format. "
            "Defaults to the previous downtime date, which will fetch the most recent schema.",
        ),
    ] = latest_schema_date(),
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
    format: Annotated[
        SchemaIOFormat,
        typer.Option(
            "--format",
            help="The output format for the schema. Options are: unaltered, timestamped,"
            " and esi_schema.",
        ),
    ] = SchemaIOFormat.ESI_SCHEMA,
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
    """Fetch the ESI schema for a given date.

    Schemas are versioned by compatibility dates, a YYYY-MM-DD date string.
    Requesting a schema for a date will return the most recent schema available on that date.

    If no date is provided, the previous downtime date will be used, which will fetch
    the most recent schema.

    If the date is in the future, an error will be raised.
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
                    url="https://esi.evetech.net/meta/openapi.json",
                    headers={"X-Compatibility-Date": date},
                )
            )
        finally:
            await transport.close()

    try:
        response = asyncio.run(fetch())
    except Exception as error:
        typer.echo(f"Failed to fetch schema - {error}", err=True)
        raise typer.Exit(code=1) from error
    if response.status != 200:
        typer.echo(
            f"Schema fetch returned HTTP {response.status}"
            + retry_after_detail(status=response.status, deadline=response.retry_after),
            err=True,
        )
        raise typer.Exit(code=1)
    try:
        raw_schema = msgspec.convert(response.data, type=dict[str, object], strict=True)
    except msgspec.ValidationError as error:
        typer.echo("Schema response is invalid JSON", err=True)
        raise typer.Exit(code=1) from error
    if format == SchemaIOFormat.UNALTERED:
        output_data = json.dumps(raw_schema, ensure_ascii=False, indent=indent)
    elif format == SchemaIOFormat.TIMESTAMPED:
        output_data = json.dumps(
            {"schema": raw_schema, "timestamp": None},
            ensure_ascii=False,
            indent=indent,
        )
    else:
        esi_schema = EsiSchema.from_raw_schema(raw_schema=raw_schema)
        output_data = esi_schema.serialize(indent=indent)
    if file_out == Path("-"):
        typer.echo(output_data)
        raise typer.Exit()
    # If file_out ends in .json, use file_out for file_path.
    # If file_out is a directory, use a default file name that includes the schema
    # date and SchemaIIOformat
    if file_out.suffix == ".json":
        file_path = file_out
    else:
        info = msgspec.convert(raw_schema["info"], type=dict[str, object], strict=True)
        schema_compat_date = info["version"]
        if not isinstance(schema_compat_date, str):
            typer.echo("Schema info version is invalid", err=True)
            raise typer.Exit(code=1)
        default_file_name = f"schema_{schema_compat_date}_{format.value}.json"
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
        typer.echo(f"Schema saved to {file_path}", err=True)
