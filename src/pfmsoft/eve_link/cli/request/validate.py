"""Rewrite validate command adapter."""

import json
import sys
from pathlib import Path
from typing import Annotated, Literal

import msgspec
import typer

from pfmsoft.eve_link.models import EsiInvalid, EsiRequest, EsiValid
from pfmsoft.eve_link.schema.operation_index import build_operation_index
from pfmsoft.eve_link.schema.request_parameters import validate_request_parameters

app = typer.Typer(no_args_is_help=True)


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
    quiet: Annotated[
        bool,
        typer.Option("--quiet"),
    ] = False,
    output_format: Annotated[
        Literal["json", "jsonl"],
        typer.Option("--output-format", case_sensitive=False),
    ] = "json",
) -> None:
    """Validate one or more rewrite requests without executing them."""
    del ctx
    if schema_file is not None and compatibility_date is not None:
        typer.echo("--schema and --date are mutually exclusive.", err=True)
        raise typer.Exit(code=1)
    try:
        text = (
            sys.stdin.read()
            if file_in == Path("-")
            else file_in.read_text(encoding="utf-8")
        ).strip()
        if not text:
            raise ValueError("No input requests were provided")
        payloads = (
            [json.loads(line) for line in text.splitlines() if line.strip()]
            if "\n" in text
            else [json.loads(text)]
        )
        requests = [msgspec.convert(payload, type=EsiRequest) for payload in payloads]
    except Exception as error:
        typer.echo(f"Unable to read request input: {error}", err=True)
        raise typer.Exit(code=1) from error

    index = _schema_index()
    results = []
    for input_index, request in enumerate(requests):
        errors = validate_request_parameters(request, index=index)
        result = EsiInvalid(errors=errors) if errors else EsiValid()
        results.append(
            {
                "input_index": input_index,
                "request": msgspec.to_builtins(request),
                "result": msgspec.to_builtins(result),
            }
        )

    has_failure = any(record["result"]["status"] == "invalid" for record in results)
    if output_format == "jsonl":
        for record in results:
            typer.echo(json.dumps(record, ensure_ascii=False))
    else:
        typer.echo(
            json.dumps(
                results[0] if len(results) == 1 else results,
                ensure_ascii=False,
            )
        )
    if not quiet:
        valid_count = sum(record["result"]["status"] == "valid" for record in results)
        typer.echo(
            f"Validated {valid_count} request(s) successfully.",
            err=True,
        )
    if has_failure:
        raise typer.Exit(code=1)
