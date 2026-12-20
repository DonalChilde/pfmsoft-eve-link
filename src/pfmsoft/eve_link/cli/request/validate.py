"""Rewrite validate command adapter."""

import asyncio
import json
import sys
from pathlib import Path
from typing import Annotated, Literal

import msgspec
import typer

from pfmsoft.eve_link import __version__
from pfmsoft.eve_link.api import EveLink
from pfmsoft.eve_link.cli.helpers import (
    check_output_destination,
    get_eve_link_settings_from_context,
    write_output_file,
)
from pfmsoft.eve_link.cli.request.services import select_cli_schemas
from pfmsoft.eve_link.http import HttpTransportAdapter
from pfmsoft.eve_link.models import EsiInvalid, EsiRequest, EsiResult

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
    if schema_file is not None and compatibility_date is not None:
        typer.echo("--schema and --date are mutually exclusive.", err=True)
        raise typer.Exit(code=1)
    try:
        check_output_destination(
            source=file_in, destination=file_out, overwrite=overwrite
        )
    except (OSError, ValueError) as error:
        typer.echo(f"Unable to prepare output: {error}", err=True)
        raise typer.Exit(code=1) from error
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

    async def execute() -> list[EsiResult]:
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
                job = eve_link.validate(requests)
                return [result async for result in job.results()]
        finally:
            await transport.close()

    try:
        validation_results = asyncio.run(execute())
    except Exception as error:
        typer.echo(f"Unable to validate requests: {error}", err=True)
        raise typer.Exit(code=1) from error

    results = [msgspec.to_builtins(result) for result in validation_results]
    has_failure = any(
        isinstance(item.result, EsiInvalid) for item in validation_results
    )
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
        try:
            write_output_file(
                source=file_in,
                destination=file_out,
                content=content,
                overwrite=overwrite,
            )
        except (OSError, ValueError) as error:
            typer.echo(f"Unable to write result: {error}", err=True)
            raise typer.Exit(code=1) from error
    if not quiet:
        valid_count = len(validation_results) - sum(
            isinstance(item.result, EsiInvalid) for item in validation_results
        )
        typer.echo(
            f"Validated {valid_count} request(s) successfully.",
            err=True,
        )
    if has_failure:
        raise typer.Exit(code=1)
