"""Thin rewrite CLI adapter for run and future validate commands."""

import asyncio
import json
from pathlib import Path
from typing import Annotated, Literal

import msgspec
import typer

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


class _StdioTransport:
    async def send(self, request: HttpRequest) -> HttpResponse:
        operation_id = request.url.rstrip("/").rsplit("/", 1)[-1]
        return HttpResponse(
            status=200,
            data={"operation_id": operation_id},
            headers={},
        )

    async def close(self) -> None:
        return None


@app.command("run")
def run(
    quiet: Annotated[
        bool,
        typer.Option("--quiet", help="Suppress progress and informational messages."),
    ] = False,
    output_format: Annotated[
        Literal["json", "jsonl"],
        typer.Option("--output-format", case_sensitive=False),
    ] = "json",
) -> None:
    """Execute rewrite requests from JSON or JSONL stdin."""
    import sys

    if sys.stdin.isatty():
        typer.echo("Provide JSON or JSONL input via stdin.", err=True)
        raise typer.Exit(code=1)
    lines = sys.stdin.read().strip()
    if not lines:
        typer.echo("No input requests were provided.", err=True)
        raise typer.Exit(code=1)

    payloads: list[dict[str, object]]
    if output_format == "jsonl" or "\n" in lines:
        payloads = [json.loads(line) for line in lines.splitlines() if line.strip()]
    else:
        payloads = [json.loads(lines)]

    async def scenario() -> list[EsiResult]:
        schema_index = build_operation_index(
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
        eve_link = EveLink(
            settings=EveLinkSettings(
                application_directory=Path.cwd(),
                scheduler=SchedulerSettings(),
                logging=LoggingSettings(),
            ),
            transport=_StdioTransport(),
            schema_index=schema_index,
        )
        job = eve_link.run(
            (
                msgspec.convert(payload, type=EsiRequest)
                if "operation_id" in payload
                else payload
            )
            for payload in payloads
        )
        results = [result async for result in job.results()]
        await eve_link.close()
        return results

    try:
        results = asyncio.run(scenario())
    except Exception as error:
        typer.echo(f"Unable to execute rewrite run: {error}", err=True)
        raise typer.Exit(code=1) from error

    has_failure = any(
        isinstance(item.result, (EsiFailure, EsiInvalid)) for item in results
    )
    if output_format == "jsonl":
        for item in results:
            typer.echo(msgspec.json.encode(item).decode(), nl=True)
    else:
        output = (
            msgspec.to_builtins(results[0])
            if len(results) == 1
            else [msgspec.to_builtins(item) for item in results]
        )
        typer.echo(json.dumps(output, ensure_ascii=False))

    if not quiet:
        typer.echo(
            f"accepted={len(results)} completed={len(results)}",
            err=True,
        )
    if has_failure:
        typer.echo("One or more rewrite requests failed.", err=True)
        raise typer.Exit(code=1)
