"""Rewrite validate command adapter."""

import asyncio
from collections.abc import AsyncGenerator
from contextlib import AsyncExitStack, aclosing
from pathlib import Path
from typing import Annotated, Literal, TextIO

import typer

from pfmsoft.eve_link import __version__
from pfmsoft.eve_link.api import EveLink
from pfmsoft.eve_link.cli.helpers import (
    check_output_destination,
    get_eve_link_settings_from_context,
    output_stream,
)
from pfmsoft.eve_link.cli.request.input import (
    open_json_requests,
    stream_json_document,
    stream_jsonl_requests,
)
from pfmsoft.eve_link.cli.request.input import parse_requests as _parse_requests
from pfmsoft.eve_link.cli.request.input import read_input as _read_input
from pfmsoft.eve_link.cli.request.output import (
    ResultWriter,
    report_warnings,
    select_output_format,
)
from pfmsoft.eve_link.cli.request.services import select_cli_schemas
from pfmsoft.eve_link.errors import EveLinkJobError
from pfmsoft.eve_link.http import HttpTransportAdapter
from pfmsoft.eve_link.models import EsiFailure, EsiInvalid

app = typer.Typer(no_args_is_help=True)


@app.command(name="validate")
def validate_requests(
    ctx: typer.Context,
    compatibility_date: Annotated[
        str | None,
        typer.Option("--date"),
    ] = None,
    schema_file: Annotated[
        Path | None,
        typer.Option("--schema", exists=True, file_okay=True, dir_okay=False),
    ] = None,
    file_in: Annotated[
        Path,
        typer.Option("--from", allow_dash=True),
    ] = Path("-"),
    file_out: Annotated[
        Path,
        typer.Option("--to", allow_dash=True),
    ] = Path("-"),
    quiet: Annotated[
        bool,
        typer.Option("--quiet"),
    ] = False,
    indent: Annotated[int | None, typer.Option("--indent")] = None,
    overwrite: Annotated[
        bool,
        typer.Option("--overwrite"),
    ] = False,
    output_format: Annotated[
        Literal["json", "jsonl"] | None,
        typer.Option("--output-format", case_sensitive=False),
    ] = None,
    input_format: Annotated[
        Literal["json", "jsonl"] | None,
        typer.Option("--input-format", case_sensitive=False),
    ] = None,
) -> None:
    """Validate one or more rewrite requests without executing them."""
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
    stream_jsonl = input_format == "jsonl" or (
        input_format is None and file_in.suffix.lower() == ".jsonl"
    )
    stream_json = input_format == "json" or (
        input_format is None and file_in.suffix.lower() == ".json"
    )
    if stream_jsonl:
        requests = stream_jsonl_requests(file_in)
        is_batch = True
    elif stream_json:
        requests = None
        is_batch = False
    else:
        try:
            requests, is_batch = _parse_requests(
                _read_input(file_in),
                input_format=input_format,
                file_in=file_in,
            )
        except (OSError, ValueError) as error:
            typer.echo(f"Unable to read request input: {error}", err=True)
            raise typer.Exit(code=1) from error

    async def execute(
        stream: TextIO,
    ) -> tuple[int, bool, EveLinkJobError | None]:
        async with AsyncExitStack() as stack:
            if requests is None:
                batch, source = await stack.enter_async_context(
                    open_json_requests(stream_json_document(file_in))
                )
            else:
                batch, source = is_batch, requests
                if isinstance(source, AsyncGenerator):
                    await stack.enter_async_context(aclosing(source))
            writer = ResultWriter(
                stream=stream,
                output_format=selected_output_format,
                is_batch=batch,
                indent=indent,
            )
            settings = get_eve_link_settings_from_context(ctx)
            transport = HttpTransportAdapter(
                user_agent=f"eve-link/{__version__} (https://github.com/DonalChilde/pfmsoft-eve-link)"
            )
            try:
                selection = await select_cli_schemas(
                    settings=settings,
                    transport=transport,
                    schema_file=schema_file,
                    compatibility_date=compatibility_date,
                )
                async with EveLink(
                    settings=settings,
                    transport=transport,
                    schema_selection=selection,
                ) as eve_link:
                    job = eve_link.validate(source)
                    valid_count = 0
                    result_count = 0
                    has_failure = False
                    job_error: EveLinkJobError | None = None
                    async with job:
                        try:
                            async for result in job.results():
                                writer.write(result)
                                report_warnings(result)
                                result_count += 1
                                failed = isinstance(
                                    result.result, (EsiFailure, EsiInvalid)
                                )
                                has_failure |= failed
                                valid_count += not failed
                        except EveLinkJobError as error:
                            if not result_count:
                                raise
                            has_failure = True
                            job_error = error
            finally:
                await transport.close()
            writer.finish()
            return valid_count, has_failure, job_error

    try:
        with output_stream(
            source=file_in, destination=file_out, overwrite=overwrite
        ) as stream:
            valid_count, has_failure, job_error = asyncio.run(execute(stream))
    except Exception as error:
        typer.echo(f"Unable to validate requests: {error}", err=True)
        raise typer.Exit(code=1) from error
    if job_error is not None:
        typer.echo(f"Unable to validate requests: {job_error}", err=True)
        raise typer.Exit(code=1)

    if not quiet:
        typer.echo(
            f"Validated {valid_count} request(s) successfully.",
            err=True,
        )
    if has_failure:
        typer.echo("One or more request validations failed.", err=True)
        raise typer.Exit(code=1)
