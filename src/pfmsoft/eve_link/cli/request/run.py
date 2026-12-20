"""Rewrite run command adapted from legacy CLI options."""

import asyncio
from pathlib import Path
from typing import Annotated, Literal

import typer
from pfmsoft.eve_auth_manager.settings import (
    SETTINGS_KEY as AUTH_MANAGER_SETTINGS_KEY,
)
from pfmsoft.eve_auth_manager.settings import EveAuthManagerSettings
from rich.console import Console
from rich.progress import BarColumn, Progress, TextColumn

from pfmsoft.eve_link import __version__
from pfmsoft.eve_link.api import EveLink
from pfmsoft.eve_link.auth import EveAuthManagerAdapter
from pfmsoft.eve_link.cli.helpers import (
    check_output_destination,
    get_eve_link_settings_from_context,
    output_stream,
)
from pfmsoft.eve_link.cli.request.input import parse_requests as _parse_requests
from pfmsoft.eve_link.cli.request.input import read_input as _read_input
from pfmsoft.eve_link.cli.request.output import ResultWriter
from pfmsoft.eve_link.cli.request.services import select_cli_schemas
from pfmsoft.eve_link.http import HttpTransportAdapter
from pfmsoft.eve_link.models import (
    EsiAuthorization,
    EsiFailure,
    EsiInvalid,
)
from pfmsoft.eve_link.pagination import XPagesCollector
from pfmsoft.eve_link.protocols import AuthBackend
from pfmsoft.eve_link.rate_limit import PersistentRateLimitState
from pfmsoft.eve_link.request_decoding import DecodedRequest

app = typer.Typer(no_args_is_help=True)


@app.command(name="run")
def make_requests(
    ctx: typer.Context,
    compatibility_date: Annotated[
        str | None,
        typer.Option("--date", help="Compatibility date (YYYY-MM-DD)."),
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
    debug: Annotated[bool, typer.Option("--debug")] = False,
    plain: Annotated[bool, typer.Option("--plain")] = False,
    indent: Annotated[int | None, typer.Option("--indent")] = None,
    overwrite: Annotated[bool, typer.Option("--overwrite")] = False,
    quiet: Annotated[bool, typer.Option("--quiet")] = False,
    input_format: Annotated[
        Literal["json", "jsonl"] | None,
        typer.Option("--input-format", case_sensitive=False),
    ] = None,
    output_format: Annotated[
        Literal["json", "jsonl"] | None,
        typer.Option("--output-format", case_sensitive=False),
    ] = None,
) -> None:
    """Execute one rewrite request through EveLink.run()."""
    if schema_file is not None and compatibility_date is not None:
        typer.echo(
            "Cannot specify both --schema and --date options.",
            err=True,
        )
        raise typer.Exit(code=1)
    try:
        check_output_destination(
            source=file_in, destination=file_out, overwrite=overwrite
        )
    except (OSError, ValueError) as error:
        typer.echo(f"Unable to prepare output: {error}", err=True)
        raise typer.Exit(code=1) from error
    try:
        requests, is_batch = _parse_requests(
            _read_input(file_in),
            input_format=input_format,
            file_in=file_in,
        )
    except (OSError, ValueError) as error:
        typer.echo(f"Unable to read request input: {error}", err=True)
        raise typer.Exit(code=1) from error

    selected_output_format = output_format
    if selected_output_format is None:
        selected_output_format = (
            "jsonl" if file_out.suffix.lower() == ".jsonl" else "json"
        )

    async def execute(writer: ResultWriter) -> tuple[int, bool]:
        settings = get_eve_link_settings_from_context(ctx)
        auth: AuthBackend | None = None
        if any(
            isinstance(record, DecodedRequest)
            and isinstance(record.request.authorization, EsiAuthorization)
            for record in requests
        ):
            context_data: dict[str, object] = ctx.obj
            nested_settings = context_data.get(AUTH_MANAGER_SETTINGS_KEY)
            if not isinstance(nested_settings, EveAuthManagerSettings):
                raise ValueError(
                    "Authentication manager settings are missing or invalid"
                )
            try:
                auth = EveAuthManagerAdapter(
                    database_path=nested_settings.authorization_database_path
                )
            except Exception as error:
                raise RuntimeError(
                    "Unable to initialize authentication backend"
                ) from error
        transport = HttpTransportAdapter(
            user_agent=f"eve-link/{__version__} (https://github.com/DonalChilde/pfmsoft-eve-link)"
        )
        rate_limit: PersistentRateLimitState | None = None
        try:
            rate_limit = PersistentRateLimitState(
                directory=settings.application_directory / "rate_limit"
            )
            selection = await select_cli_schemas(
                settings=settings,
                transport=transport,
                schema_file=schema_file,
                compatibility_date=compatibility_date,
            )
            async with EveLink(
                settings=settings,
                transport=transport,
                auth=auth,
                rate_limit=rate_limit,
                schema_selection=selection,
                paginator=XPagesCollector(
                    transport=transport,
                    max_in_flight=settings.scheduler.max_in_flight,
                ),
            ) as eve_link:
                job = eve_link.run(requests)
                count = 0
                has_failure = False
                async with job:
                    async for result in job.results():
                        writer.write(result)
                        count += 1
                        has_failure |= isinstance(
                            result.result, (EsiFailure, EsiInvalid)
                        )
                return count, has_failure
        finally:
            try:
                if rate_limit is not None:
                    await rate_limit.close()
            finally:
                await transport.close()

    stderr_console = Console(stderr=True)
    try:
        with output_stream(
            source=file_in, destination=file_out, overwrite=overwrite
        ) as stream:
            writer = ResultWriter(
                stream=stream,
                output_format=selected_output_format,
                is_batch=is_batch,
                indent=indent,
            )
            if quiet:
                _, has_failure = asyncio.run(execute(writer))
            else:
                with Progress(
                    TextColumn("{task.description}"),
                    BarColumn(),
                    TextColumn("{task.completed}/{task.total}"),
                    console=stderr_console,
                    redirect_stdout=False,
                    redirect_stderr=False,
                ) as progress:
                    task = progress.add_task(
                        "Executing",
                        total=len(requests),
                    )
                    count, has_failure = asyncio.run(execute(writer))
                    progress.update(task, completed=count)
            writer.finish()
        if file_out != Path("-") and not quiet:
            typer.echo(f"EveLink result written to {file_out}", err=True)
    except KeyboardInterrupt:
        typer.echo("Request cancelled.", err=True)
        raise typer.Exit(code=130) from None
    except Exception as error:
        typer.echo(f"Unable to execute request: {error}", err=True)
        raise typer.Exit(code=1) from error

    if has_failure:
        if not quiet:
            typer.echo("One or more rewrite requests failed.", err=True)
        raise typer.Exit(code=1)
