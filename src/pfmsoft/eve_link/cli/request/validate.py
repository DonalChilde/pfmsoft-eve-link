"""Rewrite validate command adapter."""

import json
import sys
import tempfile
from pathlib import Path
from typing import Annotated, Literal

import msgspec
import typer

from pfmsoft.eve_link.models import EsiInvalid, EsiRequest, EsiValid
from pfmsoft.eve_link.schema.operation_index import build_operation_index
from pfmsoft.eve_link.schema.request_parameters import validate_request_parameters

app = typer.Typer(no_args_is_help=True)


def _detect_input_format(file_in: Path, text: str) -> Literal["json", "jsonl"]:
    if file_in.suffix.lower() == ".jsonl":
        return "jsonl"
    if file_in.suffix.lower() == ".json":
        return "json"
    if text.lstrip().startswith("["):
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
    file_out: Annotated[
        Path,
        typer.Option("--to", allow_dash=True),
    ] = Path("-"),
    quiet: Annotated[
        bool,
        typer.Option("--quiet"),
    ] = False,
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
        requests = _parse_requests(
            text,
            input_format=input_format,
            file_in=file_in,
        )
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
            json.dumps(record, ensure_ascii=False) for record in results
        )
    else:
        content = json.dumps(
            results[0] if len(results) == 1 else results,
            ensure_ascii=False,
        )
    if file_out == Path("-"):
        try:
            typer.echo(content)
        except BrokenPipeError:
            raise typer.Exit(code=1) from None
    else:
        if file_out.exists() and not overwrite:
            typer.echo(
                f"Refusing to overwrite existing output: {file_out}",
                err=True,
            )
            raise typer.Exit(code=1)
        file_out.parent.mkdir(parents=True, exist_ok=True)
        temporary_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=file_out.parent,
                prefix=f".{file_out.name}.",
                suffix=".tmp",
                delete=False,
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)
                temporary_file.write(content)
            temporary_path.replace(file_out)
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)
    if not quiet:
        valid_count = sum(record["result"]["status"] == "valid" for record in results)
        typer.echo(
            f"Validated {valid_count} request(s) successfully.",
            err=True,
        )
    if has_failure:
        raise typer.Exit(code=1)
