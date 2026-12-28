"""eve-link request execution command."""

import asyncio
from collections.abc import Callable, Sized
from contextlib import AsyncExitStack, aclosing
from pathlib import Path
from typing import Annotated, Literal, TextIO

import typer
from rich.console import Console
from rich.progress import BarColumn, Progress, TextColumn, TimeElapsedColumn

from pfmsoft.eve_link.cli.helpers import (
    check_output_destination,
    get_eve_link_settings_from_context,
    output_stream,
)
from pfmsoft.eve_link.cli.request.archive import ResultArchive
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
from pfmsoft.eve_link.factory import _create_eve_link
from pfmsoft.eve_link.progress import ProgressSnapshot
from pfmsoft.eve_link.protocols import HttpTransport
from pfmsoft.eve_link.schema_provider import SchemaProvider
from pfmsoft.eve_link.schema_selection import SchemaSelection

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
    """Return transport attempt rate, cache hits, and logical-request ETA."""
    rate = (
        snapshot.network_requests_completed / snapshot.elapsed_seconds
        if snapshot.elapsed_seconds > 0
        else 0.0
    )
    eta = "--"
    if snapshot.total is not None:
        remaining = max(0, snapshot.total - snapshot.completed)
        if remaining == 0:
            eta = "0s"
        elif snapshot.completed > 0 and snapshot.elapsed_seconds > 0:
            eta = _format_eta(remaining * snapshot.elapsed_seconds / snapshot.completed)
    return rate, snapshot.cache_hits, eta


@app.command(name="run")
def make_requests(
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
    archive: Annotated[
        Path | None,
        typer.Option(
            "--archive",
            help="Save a ZIP of result envelopes to this file (not stdout).",
        ),
    ] = None,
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
        typer.Option("--indent", help="JSON indentation; ignored for JSONL output."),
    ] = None,
    overwrite: Annotated[
        bool,
        typer.Option("--overwrite", help="Replace existing output and archive files."),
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
            help="Result format: json or jsonl. Defaults to JSON for stdout.",
        ),
    ] = None,
) -> None:
    """Execute a request object, JSON array, or JSONL request stream.

    Emit correlated result envelopes, not bare response bodies. Progress appears
    on terminal stderr unless `--quiet` is set. Exit with 1 on failures or 130 on
    cancellation; completed results may still be emitted.

    An archive may contain private data and is not encrypted. Interrupted jobs
    with results produce a partial archive.
    """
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
        if archive is not None:
            if archive == Path("-"):
                raise ValueError("--archive requires a file path, not '-'")
            if archive.is_dir():
                raise ValueError("--archive requires a file path, not a directory")
            check_output_destination(
                source=file_in, destination=archive, overwrite=overwrite
            )
            check_output_destination(
                source=file_out, destination=archive, overwrite=overwrite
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

    result_archive = (
        ResultArchive(
            source=file_in, output=file_out, destination=archive, overwrite=overwrite
        )
        if archive is not None
        else None
    )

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
            if isinstance(source, SizedAsyncStream):
                job_source = source
            elif isinstance(source, Sized):
                job_source = SizedAsyncStream(source, total=len(source))
            else:
                job_source = source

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
                job = eve_link.run(job_source, details=details)
                async with job:
                    summary = await consume_results(
                        job,
                        writer=writer,
                        update_progress=update_progress,
                        archive_result=(
                            result_archive.write if result_archive is not None else None
                        ),
                    )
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
                    TextColumn("{task.fields[metrics]}"),
                    console=stderr_console,
                    redirect_stdout=False,
                    redirect_stderr=False,
                ) as progress:
                    task = progress.add_task(
                        "Executing",
                        total=None,
                        metrics="0.0 network req/s 0 cache hits ETA --",
                    )
                    page_task = None

                    def update_progress(snapshot: ProgressSnapshot) -> None:
                        nonlocal page_task
                        rate, cache_hits, eta = _progress_metrics(snapshot)
                        progress.update(
                            task,
                            completed=snapshot.completed,
                            total=snapshot.total,
                            metrics=(
                                f"{rate:.1f} network req/s "
                                f"{cache_hits} cache hits ETA {eta}"
                            ),
                        )
                        if snapshot.paged_collections:
                            if page_task is None:
                                page_task = progress.add_task(
                                    "Pages", total=snapshot.pages_total, metrics=""
                                )
                            progress.update(
                                page_task,
                                completed=snapshot.pages_completed,
                                total=snapshot.pages_total,
                                metrics=(
                                    f"{snapshot.pages_verifying} verifying "
                                    f"{snapshot.page_retries} retries "
                                    f"{snapshot.page_restarts} restarts"
                                ),
                            )

                    summary = asyncio.run(
                        execute(
                            stream,
                            update_progress=update_progress,
                        )
                    )
                    if not summary.cancelled and summary.error is None:
                        progress.update(task, total=summary.count)
            if result_archive is not None:
                published = result_archive.publish(
                    partial=summary.cancelled or summary.error is not None
                )
                if published and not quiet:
                    typer.echo(f"EveLink archive written to {archive}", err=True)
                if file_out != Path("-"):
                    check_output_destination(
                        source=result_archive.destination,
                        destination=file_out,
                        overwrite=overwrite,
                    )
        if file_out != Path("-") and not quiet:
            typer.echo(f"EveLink result written to {file_out}", err=True)
    except KeyboardInterrupt:
        if result_archive is not None:
            result_archive.close()
        if result_archive is not None and result_archive.error is not None:
            typer.echo(f"Unable to save archive: {result_archive.error}", err=True)
            raise typer.Exit(code=1) from None
        typer.echo("Request cancelled.", err=True)
        raise typer.Exit(code=130) from None
    except Exception as error:
        if result_archive is not None:
            result_archive.close()
        if result_archive is not None and result_archive.error is not None:
            typer.echo(f"Unable to save archive: {result_archive.error}", err=True)
        typer.echo(f"Unable to execute request: {error}", err=True)
        raise typer.Exit(code=1) from error
    finally:
        if result_archive is not None:
            result_archive.close()

    if result_archive is not None and result_archive.error is not None:
        typer.echo(f"Unable to save archive: {result_archive.error}", err=True)
        raise typer.Exit(code=1)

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
