"""Rewrite run command adapted from legacy CLI options."""

import asyncio
from collections.abc import AsyncGenerator, AsyncIterable, Callable
from contextlib import AsyncExitStack, aclosing
from pathlib import Path
from typing import Annotated, Literal, TextIO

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
from pfmsoft.eve_link.models import (
    EsiAuthorization,
    EsiFailure,
    EsiInvalid,
)
from pfmsoft.eve_link.pagination import XPagesCollector
from pfmsoft.eve_link.protocols import AuthBackend
from pfmsoft.eve_link.rate_limit import PersistentRateLimitState
from pfmsoft.eve_link.request_decoding import DecodedRequest, InvalidRequestRecord

app = typer.Typer(no_args_is_help=True)


class _LazyCliAuth:
    """Initialize the authentication adapter only when a request requires it."""

    def __init__(self, ctx: typer.Context) -> None:
        self._ctx = ctx
        self._adapter: AuthBackend | None = None

    def prepare(self) -> None:
        if self._adapter is not None:
            return
        context_data: dict[str, object] = self._ctx.obj
        nested_settings = context_data.get(AUTH_MANAGER_SETTINGS_KEY)
        if not isinstance(nested_settings, EveAuthManagerSettings):
            raise ValueError("Authentication manager settings are missing or invalid")
        try:
            self._adapter = EveAuthManagerAdapter(
                database_path=nested_settings.authorization_database_path
            )
        except Exception as error:
            raise RuntimeError("Unable to initialize authentication backend") from error

    async def lookup_token(
        self, *, credential_name: str, character_id: int
    ) -> str | None:
        if self._adapter is None:
            raise RuntimeError("Authentication backend was not initialized")
        return await self._adapter.lookup_token(
            credential_name=credential_name, character_id=character_id
        )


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
        requests = None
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
        update_progress: Callable[[int], None] | None = None,
    ) -> tuple[int, bool, EveLinkJobError | None]:
        async with AsyncExitStack() as stack:
            if stream_json:
                batch, source = await stack.enter_async_context(
                    open_json_requests(stream_json_document(file_in))
                )
            elif requests is None:
                batch = True
                source = stream_jsonl_requests(file_in)
                await stack.enter_async_context(aclosing(source))
            else:
                batch, source = is_batch, requests
            writer = ResultWriter(
                stream=stream,
                output_format=selected_output_format,
                is_batch=batch,
                indent=indent,
            )
            settings = get_eve_link_settings_from_context(ctx)
            auth = _LazyCliAuth(ctx)

            def prepare_auth(record: DecodedRequest | InvalidRequestRecord) -> None:
                if isinstance(record, DecodedRequest) and isinstance(
                    record.request.authorization, EsiAuthorization
                ):
                    auth.prepare()

            async def streamed_requests(
                records: AsyncIterable[DecodedRequest | InvalidRequestRecord],
            ) -> AsyncGenerator[DecodedRequest | InvalidRequestRecord]:
                async for record in records:
                    prepare_auth(record)
                    yield record

            if isinstance(source, AsyncGenerator):
                prepared = streamed_requests(source)
                await stack.enter_async_context(aclosing(prepared))
                job_source = prepared
            else:
                for record in source:
                    prepare_auth(record)
                job_source = source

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
                    job = eve_link.run(job_source)
                    count = 0
                    has_failure = False
                    job_error: EveLinkJobError | None = None
                    async with job:
                        try:
                            async for result in job.results():
                                writer.write(result)
                                report_warnings(result)
                                count += 1
                                if update_progress is not None:
                                    update_progress(count)
                                has_failure |= isinstance(
                                    result.result, (EsiFailure, EsiInvalid)
                                )
                        except EveLinkJobError as error:
                            if not count:
                                raise
                            has_failure = True
                            job_error = error
            finally:
                try:
                    if rate_limit is not None:
                        await rate_limit.close()
                finally:
                    await transport.close()
            writer.finish()
            return count, has_failure, job_error

    stderr_console = Console(stderr=True)
    try:
        with output_stream(
            source=file_in, destination=file_out, overwrite=overwrite
        ) as stream:
            if quiet:
                _, has_failure, job_error = asyncio.run(execute(stream))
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
                        total=len(requests) if requests is not None else None,
                    )
                    count, has_failure, job_error = asyncio.run(
                        execute(
                            stream,
                            update_progress=lambda count: progress.update(
                                task, completed=count
                            ),
                        )
                    )
                    if requests is None and job_error is None:
                        progress.update(task, total=count)
        if file_out != Path("-") and not quiet:
            typer.echo(f"EveLink result written to {file_out}", err=True)
    except KeyboardInterrupt:
        typer.echo("Request cancelled.", err=True)
        raise typer.Exit(code=130) from None
    except Exception as error:
        typer.echo(f"Unable to execute request: {error}", err=True)
        raise typer.Exit(code=1) from error

    if job_error is not None:
        typer.echo(f"Unable to execute request: {job_error}", err=True)
        raise typer.Exit(code=1)
    if has_failure:
        typer.echo("One or more rewrite requests failed.", err=True)
        raise typer.Exit(code=1)
