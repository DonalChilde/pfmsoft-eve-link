"""Rewrite run command adapted from legacy CLI options."""

import asyncio
from collections.abc import AsyncGenerator, AsyncIterable, Callable, Sized
from contextlib import AsyncExitStack, aclosing
from pathlib import Path
from typing import Annotated, Literal, TextIO, cast

import typer
from pfmsoft.eve_auth_manager.settings import (
    SETTINGS_KEY as AUTH_MANAGER_SETTINGS_KEY,
)
from pfmsoft.eve_auth_manager.settings import EveAuthManagerSettings
from rich.console import Console
from rich.progress import BarColumn, Progress, TextColumn, TimeElapsedColumn

from pfmsoft.eve_link import build_eve_link_user_agent
from pfmsoft.eve_link.api import EveLink
from pfmsoft.eve_link.auth import EveAuthManagerAdapter
from pfmsoft.eve_link.cli.helpers import (
    check_output_destination,
    get_eve_link_settings_from_context,
    output_stream,
)
from pfmsoft.eve_link.cli.request.input import (
    SizedAsyncStream,
    open_json_requests,
    regular_json_request_count,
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
from pfmsoft.eve_link.http import DiskCacheBackend, HttpTransportAdapter
from pfmsoft.eve_link.models import EsiAuthorization
from pfmsoft.eve_link.pagination import XPagesCollector
from pfmsoft.eve_link.progress import ProgressSnapshot
from pfmsoft.eve_link.protocols import IdentifiedAuthBackend
from pfmsoft.eve_link.rate_limit import (
    PersistentRateLimitState,
    RateLimitReconciliation,
)
from pfmsoft.eve_link.request_decoding import DecodedRequest, InvalidRequestRecord

app = typer.Typer(no_args_is_help=True)


def _format_eta(seconds: float) -> str:
    """Format a positive remaining duration for terminal progress."""
    if seconds < 60:
        return f"{max(1, round(seconds))}s"
    minutes, remainder = divmod(round(seconds), 60)
    if minutes < 60:
        return f"{minutes}m {remainder}s"
    hours, minutes = divmod(minutes, 60)
    return f"{hours}h {minutes}m"


def _progress_metrics(
    snapshot: ProgressSnapshot,
) -> tuple[float, int, str]:
    """Return network throughput, cache hits, and ETA for a job snapshot."""
    network_completed = max(0, snapshot.completed - snapshot.cache_hits)
    rate = (
        network_completed / snapshot.elapsed_seconds
        if snapshot.elapsed_seconds > 0
        else 0.0
    )
    eta = "--"
    if snapshot.total is not None and rate > 0:
        remaining = max(0, snapshot.total - snapshot.completed)
        eta = "0s" if remaining == 0 else _format_eta(remaining / rate)
    return rate, snapshot.cache_hits, eta


class _LazyCliAuth:
    """Initialize the authentication adapter only when a request requires it."""

    def __init__(self, ctx: typer.Context) -> None:
        self._ctx = ctx
        self._adapter: IdentifiedAuthBackend | None = None

    def prepare(self) -> None:
        if self._adapter is not None:
            return
        context_data = cast(dict[object, object], self._ctx.obj)
        nested_settings = context_data.get(AUTH_MANAGER_SETTINGS_KEY)
        if not isinstance(nested_settings, EveAuthManagerSettings):
            raise TypeError("Authentication manager settings are missing or invalid")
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

    async def lookup_credential_id(self, *, credential_name: str) -> str | None:
        self.prepare()
        if self._adapter is None:
            raise RuntimeError("Authentication backend was not initialized")
        return await self._adapter.lookup_credential_id(credential_name=credential_name)

    async def lookup_authorization(
        self, *, credential_name: str, character_id: int
    ) -> tuple[str, str] | None:
        self.prepare()
        if self._adapter is None:
            raise RuntimeError("Authentication backend was not initialized")
        return await self._adapter.lookup_authorization(
            credential_name=credential_name, character_id=character_id
        )

    async def authorization_valid(
        self, *, credential_id: str, character_id: int
    ) -> bool:
        self.prepare()
        if self._adapter is None:
            raise RuntimeError("Authentication backend was not initialized")
        return await self._adapter.authorization_valid(
            credential_id=credential_id, character_id=character_id
        )


class _LazyCliRateLimit:
    """Open rate state only when a request needs network admission."""

    def __init__(self, *, directory: Path) -> None:
        self._directory = directory
        self._state: PersistentRateLimitState | None = None

    def _get_state(self) -> PersistentRateLimitState:
        if self._state is None:
            self._state = PersistentRateLimitState(directory=self._directory)
        return self._state

    async def configure_bucket(
        self, *, bucket: str, max_tokens: int, window: object
    ) -> None:
        await self._get_state().configure_bucket(
            bucket=bucket, max_tokens=max_tokens, window=window
        )

    async def reserve(self, *, bucket: str, cost: int) -> object:
        return await self._get_state().reserve(bucket=bucket, cost=cost)

    async def reserve_many(
        self, *, buckets: tuple[str, ...], cost: int
    ) -> tuple[object, ...]:
        return await self._get_state().reserve_many(buckets=buckets, cost=cost)

    async def resolve_bucket(self, route_bucket: str) -> tuple[str, int, float] | None:
        return await self._get_state().resolve_bucket(route_bucket)

    async def confirm_bucket(
        self,
        *,
        route_bucket: str,
        target_bucket: str,
        max_tokens: int,
        window: object,
    ) -> None:
        await self._get_state().confirm_bucket(
            route_bucket=route_bucket,
            target_bucket=target_bucket,
            max_tokens=max_tokens,
            window=window,
        )

    async def release(
        self,
        reservation: object,
        *,
        used: int | None = None,
        remaining: object | None = None,
        target_bucket: str | None = None,
        max_tokens: object | None = None,
        window: object | None = None,
    ) -> bool:
        return await self._get_state().release(
            reservation,
            used=used,
            remaining=remaining,
            target_bucket=target_bucket,
            max_tokens=max_tokens,
            window=window,
        )

    async def release_many(
        self, reconciliations: tuple[RateLimitReconciliation, ...]
    ) -> bool:
        return await self._get_state().release_many(reconciliations)

    async def set_cooldown(self, *, bucket: str, deadline: object) -> None:
        await self._get_state().set_cooldown(bucket=bucket, deadline=deadline)

    async def remaining_cooldown(self, *, bucket: str) -> object | None:
        return await self._get_state().remaining_cooldown(bucket=bucket)

    async def close(self) -> None:
        if self._state is not None:
            await self._state.close()


@app.command(name="run")
def make_requests(
    ctx: typer.Context,
    compatibility_date: Annotated[
        str | None,
        typer.Option("--date", help="Compatibility date (YYYY-MM-DD)."),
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
    details: Annotated[
        bool,
        typer.Option("--details", help="Include response timing and header details."),
    ] = False,
    plain: Annotated[
        bool,
        typer.Option(
            "--plain",
            help="Accepted for compatibility; JSON output is already unstyled.",
        ),
    ] = False,
    indent: Annotated[
        int | None,
        typer.Option("--indent", help="Indent JSON output with this many spaces."),
    ] = None,
    overwrite: Annotated[
        bool,
        typer.Option("--overwrite", help="Replace an existing output file."),
    ] = False,
    quiet: Annotated[
        bool,
        typer.Option("--quiet", help="Suppress progress and informational messages."),
    ] = False,
    input_format: Annotated[
        Literal["json", "jsonl"] | None,
        typer.Option(
            "--input-format",
            case_sensitive=False,
            help="Input format: json or jsonl. Required for stdin or unknown extensions.",
        ),
    ] = None,
    output_format: Annotated[
        Literal["json", "jsonl"] | None,
        typer.Option(
            "--output-format",
            case_sensitive=False,
            help="Result format: json or jsonl. Otherwise inferred from the output path.",
        ),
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
    try:
        selected_input_format = select_input_format(
            source=file_in, input_format=input_format
        )
    except ValueError as error:
        typer.echo(f"Unable to prepare input: {error}", err=True)
        raise typer.Exit(code=1) from error

    async def execute(
        stream: TextIO,
        update_progress: Callable[[ProgressSnapshot], None] | None = None,
    ) -> ResultSummary:
        async with AsyncExitStack() as stack:
            if selected_input_format == "json":
                json_total = regular_json_request_count(file_in)
                batch, source = await stack.enter_async_context(
                    open_json_requests(stream_json_document(file_in))
                )
                if json_total is not None:
                    source = SizedAsyncStream(source, total=json_total)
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

            prepared_source = streamed_requests(source)
            job_source = (
                SizedAsyncStream(prepared_source, total=len(source))
                if isinstance(source, Sized)
                else prepared_source
            )
            await stack.enter_async_context(aclosing(job_source))

            transport = HttpTransportAdapter(user_agent=build_eve_link_user_agent())
            rate_limit = _LazyCliRateLimit(
                directory=settings.application_directory / "rate_limit"
            )
            cache: DiskCacheBackend | None = None
            try:
                cache = DiskCacheBackend(
                    directory=settings.application_directory / "http_cache"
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
                    cache=cache,
                    auth=auth,
                    rate_limit=rate_limit,
                    schema_selection=selection,
                    paginator=XPagesCollector(
                        transport=transport,
                        max_in_flight=settings.scheduler.max_in_flight,
                    ),
                ) as eve_link:
                    job = eve_link.run(job_source, details=details)
                    async with job:
                        summary = await consume_results(
                            job, writer=writer, update_progress=update_progress
                        )
            finally:
                try:
                    if cache is not None:
                        await cache.close()
                finally:
                    try:
                        await rate_limit.close()
                    finally:
                        await transport.close()
            if summary.cancelled and summary.error is not None:
                typer.echo(f"Unable to execute request: {summary.error}", err=True)
            if (
                summary.cancelled
                and not summary.count
                and not batch
                and selected_output_format == "json"
            ):
                raise KeyboardInterrupt
            writer.finish()
            return summary

    stderr_console = Console(stderr=True)
    try:
        with output_stream(
            source=file_in, destination=file_out, overwrite=overwrite
        ) as stream:
            if quiet or not stderr_console.is_terminal:
                summary = asyncio.run(execute(stream))
            else:
                with Progress(
                    TextColumn("{task.description}"),
                    BarColumn(),
                    TextColumn("{task.completed}/{task.total}"),
                    TextColumn("Elapsed"),
                    TimeElapsedColumn(),
                    TextColumn("{task.fields[rate]:.1f} network req/s"),
                    TextColumn("{task.fields[cache_hits]} cache hits"),
                    TextColumn("ETA {task.fields[eta]}"),
                    console=stderr_console,
                    redirect_stdout=False,
                    redirect_stderr=False,
                ) as progress:
                    task = progress.add_task(
                        "Executing",
                        total=None,
                        rate=0.0,
                        cache_hits=0,
                        eta="--",
                    )

                    def update_progress(snapshot: ProgressSnapshot) -> None:
                        rate, cache_hits, eta = _progress_metrics(snapshot)
                        progress.update(
                            task,
                            completed=snapshot.completed,
                            total=snapshot.total,
                            rate=rate,
                            cache_hits=cache_hits,
                            eta=eta,
                        )

                    summary = asyncio.run(
                        execute(
                            stream,
                            update_progress=update_progress,
                        )
                    )
                    if not summary.cancelled and summary.error is None:
                        progress.update(task, total=summary.count)
        if file_out != Path("-") and not quiet:
            typer.echo(f"EveLink result written to {file_out}", err=True)
    except KeyboardInterrupt:
        typer.echo("Request cancelled.", err=True)
        raise typer.Exit(code=130) from None
    except Exception as error:
        typer.echo(f"Unable to execute request: {error}", err=True)
        raise typer.Exit(code=1) from error

    if summary.cancelled:
        typer.echo("Request cancelled.", err=True)
        raise typer.Exit(code=130)
    if summary.error is not None:
        typer.echo(f"Unable to execute request: {summary.error}", err=True)
        raise typer.Exit(code=1)
    if summary.failed:
        noun = "request" if summary.failed == 1 else "requests"
        typer.echo(f"{summary.failed} {noun} failed.", err=True)
        raise typer.Exit(code=1)
