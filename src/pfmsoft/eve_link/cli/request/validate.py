"""eve-link request validation command."""

import asyncio
from contextlib import AsyncExitStack, aclosing
from pathlib import Path
from typing import Annotated, Literal, TextIO

import typer

from pfmsoft.eve_link.cli.helpers import (
    check_output_destination,
    get_eve_link_settings_from_context,
    output_stream,
)
from pfmsoft.eve_link.cli.request.input import (
    open_json_requests,
    select_input_format,
    stream_json_document,
    stream_jsonl_requests,
)
from pfmsoft.eve_link.cli.request.output import (
    ResultSummary,
    ResultWriter,
    consume_results,
    select_output_format,
)
from pfmsoft.eve_link.cli.request.services import select_cli_schemas
from pfmsoft.eve_link.factory import _create_eve_link
from pfmsoft.eve_link.protocols import HttpTransport
from pfmsoft.eve_link.schema_provider import SchemaProvider
from pfmsoft.eve_link.schema_selection import SchemaSelection

app = typer.Typer(no_args_is_help=True)


@app.command(name="validate")
def validate_requests(
    ctx: typer.Context,
    compatibility_date: Annotated[
        str | None,
        typer.Option(
            "--date",
            help="Restrict schema selection to this date (YYYY-MM-DD or latest).",
        ),
    ] = None,
    schema_file: Annotated[
        Path | None,
        typer.Option(
            "--schema",
            exists=True,
            file_okay=True,
            dir_okay=False,
            help="Use this local ESI OpenAPI schema; mutually exclusive with --date.",
        ),
    ] = None,
    file_in: Annotated[
        Path,
        typer.Option(
            "--from",
            allow_dash=True,
            help="Read requests from this file, or '-' for stdin.",
        ),
    ] = Path("-"),
    file_out: Annotated[
        Path,
        typer.Option(
            "--to",
            allow_dash=True,
            help="Write results to this file, or '-' for stdout.",
        ),
    ] = Path("-"),
    quiet: Annotated[
        bool,
        typer.Option(
            "--quiet", help="Suppress the validation summary; errors remain visible."
        ),
    ] = False,
    indent: Annotated[
        int | None,
        typer.Option("--indent", help="JSON indentation; ignored for JSONL output."),
    ] = None,
    overwrite: Annotated[
        bool,
        typer.Option("--overwrite", help="Replace an existing output file."),
    ] = False,
    output_format: Annotated[
        Literal["json", "jsonl"] | None,
        typer.Option(
            "--output-format",
            case_sensitive=False,
            help="Result format: json or jsonl. Defaults to JSON for stdout.",
        ),
    ] = None,
    input_format: Annotated[
        Literal["json", "jsonl"] | None,
        typer.Option(
            "--input-format",
            case_sensitive=False,
            help="Input format: json or jsonl. Required for stdin or unknown extensions.",
        ),
    ] = None,
) -> None:
    """Validate a request object, JSON array, or JSONL stream without sending ESI requests.

    Emit correlated valid or invalid result envelopes. An empty schema cache may
    trigger schema downloads; validation does not refresh access tokens or read
    the response cache. Exit with 1 on failures or 130 on cancellation.
    """
    if schema_file is not None and compatibility_date is not None:
        typer.echo("--schema and --date are mutually exclusive.", err=True)
        raise typer.Exit(code=1)
    try:
        check_output_destination(
            source=file_in, destination=file_out, overwrite=overwrite
        )
        selected_output_format = select_output_format(
            destination=file_out, output_format=output_format
        )
    except (OSError, ValueError) as error:
        typer.echo(f"Unable to prepare output: {error}", err=True)
        raise typer.Exit(code=1) from error
    try:
        selected_input_format = select_input_format(
            source=file_in, input_format=input_format
        )
    except ValueError as error:
        typer.echo(f"Unable to prepare input: {error}", err=True)
        raise typer.Exit(code=1) from error

    async def execute(stream: TextIO) -> ResultSummary:
        async with AsyncExitStack() as stack:
            if selected_input_format == "json":
                batch, source = await stack.enter_async_context(
                    open_json_requests(stream_json_document(file_in))
                )
            else:
                batch = True
                source = stream_jsonl_requests(file_in)
                await stack.enter_async_context(aclosing(source))
            writer = ResultWriter(
                stream=stream,
                output_format=selected_output_format,
                is_batch=batch,
                indent=indent,
            )
            settings = get_eve_link_settings_from_context(ctx)

            async def select_schemas(
                transport: HttpTransport,
                schema_provider: SchemaProvider,
            ) -> SchemaSelection:
                return await select_cli_schemas(
                    transport=transport,
                    schema_provider=schema_provider,
                    schema_file=schema_file,
                    compatibility_date=compatibility_date,
                )

            eve_link = await _create_eve_link(
                settings,
                schema_selection_factory=select_schemas,
            )
            async with eve_link:
                job = eve_link.validate(source)
                async with job:
                    summary = await consume_results(job, writer=writer)
            if summary.cancelled and summary.error is not None:
                typer.echo(f"Unable to validate requests: {summary.error}", err=True)
            if (
                summary.cancelled
                and not summary.count
                and not batch
                and selected_output_format == "json"
            ):
                raise KeyboardInterrupt
            writer.finish()
            return summary

    try:
        with output_stream(
            source=file_in, destination=file_out, overwrite=overwrite
        ) as stream:
            summary = asyncio.run(execute(stream))
    except KeyboardInterrupt:
        typer.echo("Validation cancelled.", err=True)
        raise typer.Exit(code=130) from None
    except Exception as error:
        typer.echo(f"Unable to validate requests: {error}", err=True)
        raise typer.Exit(code=1) from error
    if summary.cancelled:
        typer.echo("Validation cancelled.", err=True)
        raise typer.Exit(code=130)
    if summary.error is not None:
        typer.echo(f"Unable to validate requests: {summary.error}", err=True)
        raise typer.Exit(code=1)

    if not quiet:
        typer.echo(
            f"Validated {summary.valid_count} request(s) successfully.",
            err=True,
        )
    if summary.failed:
        noun = "validation" if summary.failed == 1 else "validations"
        typer.echo(f"{summary.failed} request {noun} failed.", err=True)
        raise typer.Exit(code=1)
