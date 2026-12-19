"""Rewrite run command adapted from legacy CLI options."""

import asyncio
import json
import sys
import tempfile
from pathlib import Path
from typing import Annotated, Literal

import msgspec
import typer
from rich.console import Console
from rich.progress import BarColumn, Progress, TextColumn

from pfmsoft.eve_link.api import EveLink
from pfmsoft.eve_link.configuration import (
    EveLinkSettings,
    LoggingSettings,
    SchedulerSettings,
)
from pfmsoft.eve_link.models import EsiFailure, EsiInvalid, EsiRequest, EsiResult
from pfmsoft.eve_link.protocols import HttpRequest, HttpResponse
from pfmsoft.eve_link.schema.operation_index import build_operation_index

app = typer.Typer(no_args_is_help=True)


class _RewriteTransport:
    async def send(self, request: HttpRequest) -> HttpResponse:
        return HttpResponse(
            status=200,
            data={"operation_id": request.url.rstrip("/").rsplit("/", 1)[-1]},
            headers={},
        )

    async def close(self) -> None:
        return None


def _schema_index() -> object:
    return build_operation_index(
        {
            "openapi": "3.1.0",
            "info": {"version": "2026-11-19"},
            "paths": {
                "/status/": {
                    "get": {
                        "operationId": "GetStatus",
                        "responses": {"200": {"description": "ok"}},
                    }
                },
                "/markets/status": {
                    "get": {
                        "operationId": "GetMarketsRegionIdHistory",
                        "responses": {"200": {"description": "ok"}},
                    }
                },
            },
        }
    )


def _read_input(file_in: Path) -> str:
    if file_in == Path("-"):
        return sys.stdin.read()
    return file_in.read_text(encoding="utf-8")


def _write_result(path: Path, content: str, *, overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise typer.Exit(code=1)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            temporary_file.write(content)
        temporary_path.replace(path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def _detect_input_format(file_in: Path, text: str) -> Literal["json", "jsonl"]:
    if file_in.suffix.lower() == ".jsonl":
        return "jsonl"
    if file_in.suffix.lower() == ".json":
        return "json"
    stripped = text.lstrip()
    if stripped.startswith("["):
        return "json"
    if "\n" in text:
        return "jsonl"
    return "json"


def _parse_requests(
    text: str,
    *,
    input_format: Literal["json", "jsonl"] | None,
    file_in: Path,
) -> list[EsiRequest]:
    selected = input_format or _detect_input_format(file_in, text)
    if selected == "jsonl":
        payloads = [json.loads(line) for line in text.splitlines() if line.strip()]
    else:
        payload = json.loads(text)
        payloads = payload if isinstance(payload, list) else [payload]
    return [msgspec.convert(payload, type=EsiRequest) for payload in payloads]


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
    del ctx
    if schema_file is not None and compatibility_date is not None:
        typer.echo(
            "Cannot specify both --schema and --date options.",
            err=True,
        )
        raise typer.Exit(code=1)
    try:
        payload_text = _read_input(file_in).strip()
        requests = _parse_requests(
            payload_text,
            input_format=input_format,
            file_in=file_in,
        )
    except Exception as error:
        typer.echo(f"Unable to read request input: {error}", err=True)
        raise typer.Exit(code=1) from error

    async def execute() -> list[EsiResult]:
        eve_link = EveLink(
            settings=EveLinkSettings(
                application_directory=Path.cwd(),
                scheduler=SchedulerSettings(),
                logging=LoggingSettings(),
            ),
            transport=_RewriteTransport(),
            schema_index=_schema_index(),
        )
        job = eve_link.run(requests)
        results = [result async for result in job.results()]
        await eve_link.close()
        return results

    stderr_console = Console(stderr=True)
    try:
        if quiet:
            results = asyncio.run(execute())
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
                results = asyncio.run(execute())
                progress.update(task, completed=len(results))
    except KeyboardInterrupt:
        typer.echo("Request cancelled.", err=True)
        raise typer.Exit(code=130) from None
    except Exception as error:
        typer.echo(f"Unable to execute request: {error}", err=True)
        raise typer.Exit(code=1) from error

    builtins = [msgspec.to_builtins(item) for item in results]
    if debug:
        builtins = [msgspec.to_builtins(item) for item in results]
    selected_output_format = output_format
    if selected_output_format is None:
        if file_out.suffix.lower() == ".jsonl":
            selected_output_format = "jsonl"
        elif file_out.suffix.lower() == ".json":
            selected_output_format = "json"
        else:
            selected_output_format = "json"
    if selected_output_format == "jsonl":
        content = "\n".join(
            json.dumps(record, ensure_ascii=False) for record in builtins
        )
    else:
        content = json.dumps(
            builtins[0] if len(builtins) == 1 else builtins,
            ensure_ascii=False,
            indent=indent,
        )
    if file_out == Path("-"):
        try:
            typer.echo(content)
        except BrokenPipeError:
            raise typer.Exit(code=1) from None
    else:
        try:
            _write_result(file_out, content, overwrite=overwrite)
        except typer.Exit:
            typer.echo(
                f"Refusing to overwrite existing output: {file_out}",
                err=True,
            )
            raise
        except Exception as error:
            typer.echo(f"Unable to write result: {error}", err=True)
            raise typer.Exit(code=1) from error
        if not quiet:
            typer.echo(f"EveLink result written to {file_out}", err=True)

    has_failure = any(
        isinstance(item.result, (EsiFailure, EsiInvalid)) for item in results
    )
    if has_failure:
        if not quiet:
            typer.echo("One or more rewrite requests failed.", err=True)
        raise typer.Exit(code=1)
